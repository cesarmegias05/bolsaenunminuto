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
INICIO_SERIE = datetime(2026, 12, 22)   # día 1 de la cuenta
NARANJA = (255, 140, 0)


def portada(hoy, titulo, clave, mercados):
    """Primer fotograma (y miniatura): DÍA N, titular enorme con una palabra resaltada, velas de fondo."""
    import random
    from PIL import Image, ImageDraw
    from diseno import FONDO, VERDE, ROJO
    img = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(img)
    rnd = random.Random(hoy)
    precio, x = 1000.0, 40
    while x < ANCHO - 40:   # velas japonesas decorativas al fondo
        mov = rnd.uniform(-1, 1.25) * 40
        color = tuple(int(c * 0.35 + f * 0.65) for c, f in zip(VERDE if mov >= 0 else ROJO, FONDO))
        y0, y1 = 1650 - (precio - 1000) * 1.2, 1650 - (precio + mov - 1000) * 1.2
        d.line([(x + 10, min(y0, y1) - 30), (x + 10, max(y0, y1) + 30)], fill=color, width=4)
        d.rectangle([x, min(y0, y1), x + 20, max(y0, y1) + 6], fill=color)
        precio += mov
        x += 38
    dia = (datetime.strptime(hoy, "%Y-%m-%d") - INICIO_SERIE).days + 1
    f_dia = fuente("bold", 64)
    etiqueta = f"DÍA {dia}" if dia > 0 else "BOLSA EN 1 MINUTO"
    w = d.textlength(etiqueta, font=f_dia)
    d.rounded_rectangle([(ANCHO - w) / 2 - 30, 300, (ANCHO + w) / 2 + 30, 390], radius=20, fill=ACENTO)
    d.text(((ANCHO - w) / 2, 310), etiqueta, font=f_dia, fill=(11, 22, 48))
    f = fuente("bold", 120)
    y = 470
    for linea in partir_lineas(d, titulo.upper(), f, ANCHO - 120):
        w = d.textlength(linea, font=f)
        xx = (ANCHO - w) / 2
        for palabra in linea.split():
            limpia = palabra.strip("¿?¡!.,:").upper()
            color = NARANJA if clave and limpia == clave.upper().strip("¿?¡!.,:") else BLANCO
            d.text((xx, y), palabra, font=f, fill=color)
            xx += d.textlength(palabra + " ", font=f)
        y += 140
    sp = next((m for m in mercados if m["nombre"] == "S&P 500"), mercados[0] if mercados else None)
    if sp:
        txt = f"{sp['nombre']} {texto_variacion(sp['variacion_pct'])}"
        f2 = fuente("bold", 64)
        w = d.textlength(txt, font=f2)
        d.text(((ANCHO - w) / 2, y + 40), txt, font=f2, fill=color_variacion(sp["variacion_pct"]))
    d.text((80, ALTO - 285), "@bolsaenunminuto", font=fuente("regular", 30), fill=GRIS)
    return img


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
    y = 1420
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
    img_portada = portada(hoy, guion["titulo_reel"], guion.get("palabra_clave", ""), datos["mercados"])
    img_portada.save(carpeta / "portada.jpg", quality=92)   # miniatura del reel en Instagram
    cubierta = tmp / "portada.png"                           # el vídeo usa PNG como el resto de fotogramas
    img_portada.save(cubierta)
    lista, m_actual, t = [(cubierta, 1.2)], None, 1.2
    trozos = [(txt, ini + 1.2, fin + 1.2) for txt, ini, fin in trozos]  # la voz empieza tras la portada
    escenas = trozos
    total = (escenas[-1][2] if escenas else 0) + 2.0

    def con_barra(img, t_ini):
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        d.rectangle([0, 200, ANCHO, 212], fill=(30, 45, 80))
        d.rectangle([0, 200, int(ANCHO * min(t_ini / total, 1)), 212], fill=ACENTO)
        return img

    for i, (txt, ini, fin) in enumerate(escenas):
        if i > 1:  # la portada se queda en los dos primeros subtítulos
            m_actual = mercado_mencionado(txt, datos["mercados"], m_actual)
        siguiente = escenas[i + 1][1] if i + 1 < len(escenas) else fin
        ruta = tmp / f"{i:03d}.png"
        con_barra(fotograma(fecha, guion["titulo_reel"], txt, datos["mercados"], m_actual), t).save(ruta)
        lista.append((ruta, max(siguiente - t, 0.04)))
        t = siguiente
    final = tmp / "fin.png"
    img, d = lienzo(fecha)
    f = fuente("bold", 84)
    d.text((80, 700), "¿Y tú qué opinas?\nTe leo en\ncomentarios", font=f, fill=BLANCO, spacing=14)
    d.text((80, 1100), "Mañana a las 8:00, más bolsa en un minuto", font=fuente("regular", 40), fill=GRIS)
    con_barra(img, total)
    img.save(final)
    lista.append((final, 2.0))

    concat = tmp / "lista.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\nduration {dur:.3f}\n" for p, dur in lista)
                      + f"file '{final.resolve()}'\n", encoding="utf-8")
    salida = carpeta / "reel.mp4"
    musica = Path(__file__).parent / "musica.mp3"
    if musica.exists():  # voz + música de fondo bajita (en bucle)
        audio = ["-i", str(mp3), "-stream_loop", "-1", "-i", str(musica), "-filter_complex",
                 "[1:a]adelay=1200|1200,apad[v];[2:a]volume=0.12[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]",
                 "-map", "0:v", "-map", "[a]"]
    else:
        audio = ["-i", str(mp3), "-af", "adelay=1200|1200,apad", "-map", "0:v", "-map", "1:a"]
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat),
        *audio,
        "-c:v", "libx264", "-preset", "veryfast", "-r", "30", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest",
        "-movflags", "+faststart", str(salida),
    ], check=True)
    print(f"Guardado {salida}")


if __name__ == "__main__":
    main()
