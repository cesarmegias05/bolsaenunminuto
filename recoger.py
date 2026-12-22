"""Paso 2a: recoge datos de mercado y titulares, y los guarda en datos/AAAA-MM-DD.json."""
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser
import yfinance as yf

from config import FEEDS, HORAS_NOTICIAS, MERCADOS, NOTICIAS_POR_FUENTE


def datos_mercado(mercados=MERCADOS):
    # threads=False: en paralelo, la caché de yfinance da a veces "database is locked" y se pierde un índice
    precios = yf.download(list(mercados), period="7d", progress=False, auto_adjust=False, threads=False)["Close"]
    resultado = []
    for simbolo, nombre in mercados.items():
        serie = precios[simbolo].dropna() if simbolo in precios else []
        if len(serie) < 2:
            print(f"Aviso: sin datos para {nombre}")
            continue
        ultimo, anterior = float(serie.iloc[-1]), float(serie.iloc[-2])
        dec = 4 if ultimo < 10 else 2   # las divisas necesitan más decimales
        resultado.append({
            "nombre": nombre,
            "simbolo": simbolo,
            "cierre": round(ultimo, dec),
            "variacion_pct": round((ultimo / anterior - 1) * 100, 2),
            "fecha": serie.index[-1].strftime("%Y-%m-%d"),
            "ultimos_7d": [round(float(v), dec) for v in serie.tolist()],
        })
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


def main():
    hoy = datetime.now().strftime("%Y-%m-%d")
    datos = {"fecha": hoy, "mercados": datos_mercado(), "noticias": noticias()}
    salida = Path("datos") / f"{hoy}.json"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado {salida}: {len(datos['mercados'])} mercados, {len(datos['noticias'])} noticias")


if __name__ == "__main__":
    main()
