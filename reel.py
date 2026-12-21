"""Paso 3b: monta el reel diario (voz en off, subtítulos y gráficos) en salida/AAAA-MM-DD/reel.mp4."""
import asyncio
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import edge_tts

from diseno import (ACENTO, ANCHO, ALTO, BLANCO, FONDO_TARJETA, GRIS, color_variacion,
                    formato_numero, fuente, lienzo, mini_grafico, partir_lineas, texto_variacion)
from historias import fecha_bonita

VOZ = os.environ.get("VOZ_TTS", "es-ES-AlvaroNeural")
VELOCIDAD = os.environ.get("VELOCIDAD_TTS", "+8%")
PALABRAS_POR_SUBTITULO = 7
MERCADOS_PORTADA = ["S&P 500", "Nasdaq", "Euro Stoxx 50", "Nikkei 225"]


async def voz_con_tiempos(texto, ruta_mp3):
    """Genera el audio y devuelve [(frase, inicio_s, fin_s)]."""
    frases = []
    com = edge_tts.Communicate(texto, VOZ, rate=VELOCIDAD, boundary="SentenceBoundary")
    with open(ruta_mp3, "wb") as f:
        async for trozo in com.stream():
            if trozo["type"] == "audio":
                f.write(trozo["data"])
            elif trozo["type"] == "SentenceBoundary":
                ini = trozo["offset"] / 1e7
                frases.append((trozo["text"], ini, ini + trozo["duration"] / 1e7))
    return frases


def voz_de_prueba(texto, ruta_mp3):
    """Sin conexión: audio en silencio con tiempos estimados (2,6 palabras/s). Solo para probar."""
    frases, t = [], 0.3
    for frase in re.split(r"(?<=[.!?])\s+", texto.strip()):
        dur = max(1.0, len(frase.split()) / 2.6)
        frases.append((frase, t, t + dur))
        t += dur + 0.2
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=24000:cl=mono", "-t", f"{t:.2f}", "-q:a", "9", ruta_mp3], check=True)
    return frases


def trocear(frases):
    """Parte cada frase en subtítulos cortos, repartiendo el tiempo por palabras."""
    trozos = []
    for texto, ini, fin in frases:
        palabras = texto.split()
        paso = (fin - ini) / max(len(palabras), 1)
        for i in range(0, len(palabras), PALABRAS_POR_SUBTITULO):
            grupo = palabras[i:i + PALABRAS_POR_SUBTITULO]
            trozos.append((" ".join(grupo), ini + i * paso, ini + (i + len(grupo)) * paso))
    return trozos


def panel_tarjeta(d, m, top):
    color = color_variacion(m["variacion_pct"])
    d.rounded_rectangle([60, top, ANCHO - 60, top + 620], radius=40, fill=FONDO_TARJETA)
    d.text((110, top + 50), m["nombre"], font=fuente("bold", 60), fill=BLANCO)
    d.text((110, top + 130), formato_numero(m["cierre"]), font=fuente("bold", 96), fill=BLANCO)
    d.text((110, top + 250), texto_variacion(m["variacion_pct"]), font=fuente("bold", 64), fill=color)
    mini_grafico(d, m["ultimos_7d"], (110, top + 370, ANCHO - 110, top + 560), color)


def panel_resumen(d, mercados, top):
    elegidos = [m for m in mercados if m["nombre"] in MERCADOS_PORTADA] or mercados[:4]
    f = fuente("bold", 52)
    for i, m in enumerate(elegidos[:4]):
        y = top + i * 150
        d.rounded_rectangle([60, y, ANCHO - 60, y + 125], radius=30, fill=FONDO_TARJETA)
        d.text((100, y + 32), m["nombre"], font=f, fill=BLANCO)
        txt = texto_variacion(m["variacion_pct"])
        d.text((ANCHO - 100 - d.textlength(txt, font=f), y + 32), txt, font=f,
               fill=color_variacion(m["variacion_pct"]))


def subtitulo(d, texto):
    f = fuente("bold", 66)
    lineas = partir_lineas(d, texto, f, ANCHO - 200)
    y = 1330
    for linea in lineas:
        w = d.textlength(linea, font=f)
        d.rounded_rectangle([(ANCHO - w) / 2 - 24, y - 8, (ANCHO + w) / 2 + 24, y + 84], radius=16, fill=(0, 0, 0))
        d.text(((ANCHO - w) / 2, y), linea, font=f, fill=BLANCO)
        y += 98


def mercado_mencionado(texto, mercados, anterior):
    t = texto.lower()
    alias = {"bitcoin": "Bitcoin", "oro": "Oro", "brent": "Petróleo Brent", "petróleo": "Petróleo Brent",
             "ibex": "IBEX 35", "dax": "DAX", "nikkei": "Nikkei 225", "hang seng": "Hang Seng",
             "nasdaq": "Nasdaq", "dow": "Dow Jones", "s&p": "S&P 500", "euro stoxx": "Euro Stoxx 50",
             "dólar": "Euro/Dólar"}
    for clave, nombre in alias.items():
        if clave in t:
            return next((m for m in mercados if m["nombre"] == nombre), anterior)
    return anterior


def fotograma(fecha, titulo, texto_sub, mercados, m_actual):
    img, d = lienzo(fecha)
    if m_actual is None:
        f = fuente("bold", 88)
        y = 420
        for linea in partir_lineas(d, titulo, f, ANCHO - 160):
            d.text((80, y), linea, font=f, fill=ACENTO)
            y += 104
        panel_resumen(d, mercados, max(y + 40, 680))
    else:
        panel_tarjeta(d, m_actual, 420)
    if texto_sub:
        subtitulo(d, texto_sub)
    return img


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    prueba = "--prueba" in sys.argv
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))
    guion = json.loads((Path("datos") / f"{hoy}-guion.json").read_text(encoding="utf-8"))
    carpeta = Path("salida") / hoy
    tmp = carpeta / "fotogramas"
    tmp.mkdir(parents=True, exist_ok=True)
    mp3 = carpeta / "voz.mp3"

    texto = guion["guion_reel"]
    frases = voz_de_prueba(texto, mp3) if prueba else asyncio.run(voz_con_tiempos(texto, mp3))
    trozos = trocear(frases)
    fecha = fecha_bonita(hoy)

    # Lista de (imagen, duración): portada hasta el primer subtítulo, un fotograma por subtítulo, cierre.
    lista, m_actual, t = [], None, 0.0
    escenas = [("", 0.0, trozos[0][1])] + trozos if trozos and trozos[0][1] > 0.05 else trozos
    for i, (txt, ini, fin) in enumerate(escenas):
        if i > 1:  # la portada se queda en los dos primeros subtítulos
            m_actual = mercado_mencionado(txt, datos["mercados"], m_actual)
        siguiente = escenas[i + 1][1] if i + 1 < len(escenas) else fin
        ruta = tmp / f"{i:03d}.png"
        fotograma(fecha, guion["titulo_reel"], txt, datos["mercados"], m_actual).save(ruta)
        lista.append((ruta, max(siguiente - t, 0.04)))
        t = siguiente
    final = tmp / "fin.png"
    img, d = lienzo(fecha)
    f = fuente("bold", 84)
    d.text((80, 760), "Mañana a las 8:00,\nmás bolsa\nen un minuto", font=f, fill=BLANCO, spacing=14)
    img.save(final)
    lista.append((final, 2.0))

    concat = tmp / "lista.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\nduration {dur:.3f}\n" for p, dur in lista)
                      + f"file '{final.resolve()}'\n", encoding="utf-8")
    salida = carpeta / "reel.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat),
        "-i", str(mp3), "-af", "apad",
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-r", "30", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest",
        "-movflags", "+faststart", str(salida),
    ], check=True)
    print(f"Guardado {salida}")


if __name__ == "__main__":
    main()
