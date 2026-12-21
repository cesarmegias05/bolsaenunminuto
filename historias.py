"""Paso 3a: genera las imágenes de las historias (1080x1920) en salida/AAAA-MM-DD/."""
import json
import sys
from datetime import datetime
from pathlib import Path

from diseno import (ANCHO, BLANCO, FONDO_TARJETA, GRIS, color_variacion, formato_numero,
                    fuente, lienzo, mini_grafico, partir_lineas, texto_variacion)

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_bonita(iso):
    f = datetime.strptime(iso, "%Y-%m-%d")
    return f"{f.day} de {MESES[f.month - 1]} de {f.year}"


def historia_resumen(datos, fecha):
    img, d = lienzo(fecha)
    d.text((80, 360), "Así cerraron\nlos mercados", font=fuente("bold", 80), fill=BLANCO, spacing=10)
    y = 590
    f_nombre, f_valor = fuente("bold", 42), fuente("bold", 42)
    for m in datos["mercados"][:12]:
        d.rounded_rectangle([60, y, ANCHO - 60, y + 74], radius=20, fill=FONDO_TARJETA)
        d.text((95, y + 12), m["nombre"], font=f_nombre, fill=BLANCO)
        txt = texto_variacion(m["variacion_pct"])
        w = d.textlength(txt, font=f_valor)
        d.text((ANCHO - 95 - w, y + 12), txt, font=f_valor, fill=color_variacion(m["variacion_pct"]))
        y += 84
    return img


def historia_noticia(h, mercados, fecha):
    img, d = lienzo(fecha)
    m = next((m for m in mercados if h.get("mercado") and m["nombre"].lower() == str(h["mercado"]).lower()), None)
    f_tit = fuente("bold", 92)
    y = 420 if m else 640
    for linea in partir_lineas(d, h["titular"], f_tit, ANCHO - 160):
        d.text((80, y), linea, font=f_tit, fill=BLANCO)
        y += 108
    y += 40
    f_txt = fuente("regular", 50)
    for linea in partir_lineas(d, h["texto"], f_txt, ANCHO - 160):
        d.text((80, y), linea, font=f_txt, fill=GRIS)
        y += 66

    if m:
        color = color_variacion(m["variacion_pct"])
        top = max(y + 60, 1000)
        d.rounded_rectangle([60, top, ANCHO - 60, top + 560], radius=36, fill=FONDO_TARJETA)
        d.text((110, top + 50), m["nombre"], font=fuente("bold", 52), fill=BLANCO)
        d.text((110, top + 120), formato_numero(m["cierre"]), font=fuente("bold", 80), fill=BLANCO)
        d.text((110, top + 220), texto_variacion(m["variacion_pct"]), font=fuente("bold", 56), fill=color)
        mini_grafico(d, m["ultimos_7d"], (110, top + 320, ANCHO - 110, top + 500), color)
    return img


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))
    guion = json.loads((Path("datos") / f"{hoy}-guion.json").read_text(encoding="utf-8"))
    carpeta = Path("salida") / hoy
    carpeta.mkdir(parents=True, exist_ok=True)
    fecha = fecha_bonita(hoy)

    imagenes = [historia_resumen(datos, fecha)]
    imagenes += [historia_noticia(h, datos["mercados"], fecha) for h in guion["historias"]]
    for i, img in enumerate(imagenes, 1):
        ruta = carpeta / f"historia_{i}.jpg"
        img.save(ruta, quality=92)
        print(f"Guardada {ruta}")


if __name__ == "__main__":
    main()
