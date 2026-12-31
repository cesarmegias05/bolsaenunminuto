"""Paso 2a: recoge datos de mercado y titulares, y los guarda en datos/AAAA-MM-DD.json."""
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser
import yfinance as yf
from dateutil.easter import easter

from config import FEEDS, HORAS_NOTICIAS, MERCADOS, NOTICIAS_POR_FUENTE

OCCIDENTE = {"^GSPC", "^IXIC", "^DJI", "^STOXX50E", "^IBEX", "^GDAXI"}


def cierres_por_horas(ticker):
    """Divisas y futuros {AAAA-MM-DD: precio}: aquí el cierre diario de Yahoo engaña. En las divisas casi repite la
    apertura, y en los futuros puede ser de otro contrato (29-dic-2026: euro -0,28% y Brent -1,75%, los dos falsos)."""
    horas = ticker.history(period="7d", interval="1h", auto_adjust=False)["Close"].dropna()
    futuro = ticker.ticker.endswith("=F")
    hoy = max(horas.index).date()
    # el domingo no es sesión, y lo que se negocia desde las 18:00 de Nueva York ya es de la sesión siguiente
    return {f.strftime("%Y-%m-%d"): float(v) for f, v in horas.items()
            if f.weekday() < 5 and (f.date() == hoy or not futuro or f.hour < 17)}


def cierres(simbolo):
    """Cierres por día {AAAA-MM-DD: precio}. Yahoo deja a veces una sesión vacía durante horas: esos huecos se rellenan."""
    ticker = yf.Ticker(simbolo)
    if simbolo.endswith(("=X", "=F")):
        return cierres_por_horas(ticker)
    diario = ticker.history(period="7d", auto_adjust=False)["Close"].dropna()
    ultimo = ticker.history_metadata   # último precio oficial y su hora
    por_dia = {f.strftime("%Y-%m-%d"): float(v) for f, v in diario.items()}
    por_dia.setdefault(ultimo["regularMarketTime"].strftime("%Y-%m-%d"), float(ultimo["regularMarketPrice"]))
    # huecos intermedios: último precio por horas de ese día (casi igual al cierre). En festivos no hay datos,
    # y en fin de semana solo la apertura de los futuros el domingo, que no es una sesión.
    por_horas = set()
    horas = ticker.history(period="7d", interval="1h", auto_adjust=False)["Close"].dropna()
    for dia, v in {f.strftime("%Y-%m-%d"): float(v) for f, v in horas.items()}.items():
        if dia > min(por_dia) and dia not in por_dia and datetime.fromisoformat(dia).weekday() < 5:
            print(f"Aviso: {simbolo} sin cierre del {dia}, uso el último precio por horas")
            por_dia[dia] = v
            por_horas.add(dia)
    fechas = sorted(por_dia)
    if len(fechas) > 1 and fechas[-2] in por_horas:   # el % del día sale de este cierre: mejor el oficial
        ticker.history(period="1d", auto_adjust=False)
        oficial = ticker.history_metadata.get("chartPreviousClose")
        # a veces Yahoo da ahí el cierre de otro día (visto en el Hang Seng): solo vale si casi coincide
        if oficial and abs(oficial / por_dia[fechas[-2]] - 1) < 0.003:
            print(f"  {simbolo}: cierre oficial del {fechas[-2]}: {oficial} (por horas: {por_dia[fechas[-2]]:.2f})")
            por_dia[fechas[-2]] = float(oficial)
    return {f: por_dia[f] for f in fechas}


def datos_mercado(mercados=MERCADOS):
    resultado = []
    for simbolo, nombre in mercados.items():
        try:
            serie = cierres(simbolo)
        except Exception as e:  # un índice caído no debe parar el resto
            print(f"Aviso: error con {nombre}: {e!r}")
            continue
        if len(serie) < 2:
            print(f"Aviso: sin datos para {nombre}")
            continue
        fechas, valores = list(serie), list(serie.values())
        ultimo, anterior = valores[-1], valores[-2]
        dec = 4 if ultimo < 10 else 2   # las divisas necesitan más decimales
        resultado.append({
            "nombre": nombre,
            "simbolo": simbolo,
            "cierre": round(ultimo, dec),
            "variacion_pct": round((ultimo / anterior - 1) * 100, 2),
            "fecha": fechas[-1],
            "ultimos_7d": [round(v, dec) for v in valores],
        })
        if len(valores) > 2:   # la sesión de antes: dinero.py compara mercados del mismo día
            resultado[-1]["anterior"] = {"fecha": fechas[-2], "variacion_pct": round((anterior / valores[-3] - 1) * 100, 2)}
        print(f"{nombre}: {fechas[-1]} {ultimo:.2f} ({resultado[-1]['variacion_pct']:+.2f}% desde {fechas[-2]})")
    return resultado


def noticias():
    limite = datetime.now(timezone.utc) - timedelta(hours=HORAS_NOTICIAS)
    resultado, vistos = [], set()
    for fuente, url in FEEDS.items():
        try:
            feed = feedparser.parse(url)
        except Exception as e:  # una fuente caída no debe parar el resto
            print(f"Aviso: no se pudo leer {fuente}: {e}")
            continue
        for entrada in feed.entries[:NOTICIAS_POR_FUENTE]:
            fecha = entrada.get("published_parsed") or entrada.get("updated_parsed")
            if fecha and datetime.fromtimestamp(time.mktime(fecha), timezone.utc) < limite:
                continue
            titulo = entrada.get("title", "").strip()
            if not titulo or titulo.lower() in vistos:
                continue
            vistos.add(titulo.lower())
            resultado.append({
                "fuente": fuente,
                "titulo": titulo,
                "resumen": entrada.get("summary", "")[:400],
                "enlace": entrada.get("link", ""),
            })
    return resultado


def ultima_sesion(hoy):
    """Día laborable anterior a hoy."""
    dia = hoy - timedelta(days=1)
    while dia.weekday() > 4:
        dia -= timedelta(days=1)
    return dia


def cierran_todos(dia):
    """Festivos en los que no abren ni Wall Street ni las bolsas europeas."""
    return (dia.month, dia.day) in ((12, 25), (1, 1)) or dia == easter(dia.year) - timedelta(days=2)


def sin_cierres_nuevos(hoy):
    """Domingos, lunes y mañanas tras un festivo: en vez del resumen toca curiosidades.py."""
    return hoy.weekday() in (6, 0) or cierran_todos(ultima_sesion(hoy))


def solo_recientes(mercados, sesion):
    """Quita los mercados que no abrieron en la última sesión: su cifra es de un día anterior."""
    recientes = [m for m in mercados if m["fecha"] >= f"{sesion}"]
    for m in mercados:
        if m not in recientes:
            print(f"{m['nombre']}: fuera, su último cierre es del {m['fecha']}")
    return recientes


def main():
    ahora = datetime.now()
    hoy, sesion = ahora.strftime("%Y-%m-%d"), ultima_sesion(ahora.date())
    if sin_cierres_nuevos(ahora.date()):   # sin archivo de datos, diario.yml llama a curiosidades.py
        print("No hay cierres nuevos que contar: hoy toca curiosidades.py")
        return
    mercados = solo_recientes(datos_mercado(), sesion)
    if not any(m["simbolo"] in OCCIDENTE for m in mercados):   # fallo de Yahoo: en rojo, y reintentar.yml lo repite
        sys.exit(f"Ni Wall Street ni Europa tienen datos del {sesion}")
    datos = {"fecha": hoy, "mercados": mercados, "noticias": noticias()}
    salida = Path("datos") / f"{hoy}.json"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado {salida}: {len(datos['mercados'])} mercados, {len(datos['noticias'])} noticias")


if __name__ == "__main__":
    main()
