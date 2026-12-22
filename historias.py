"""Paso 3a: genera las imágenes de las historias (1080x1920) en salida/AAAA-MM-DD/."""
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from escena import FONDO, fondo_de
from render import dibujar, extraer_fondos

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fecha_corta(iso):
    f = datetime.strptime(iso, "%Y-%m-%d")
    return f"{f.day} {MESES[f.month - 1]} {f.year}"


def pintar(escenas, hoy, carpeta, prefijo="historia"):
    carpeta.mkdir(parents=True, exist_ok=True)
    for i, e in enumerate(escenas):   # cada historia es un segundo de la plantilla
        e["ini"], e["fin"] = i, i + 1
    with tempfile.TemporaryDirectory() as tmp:
        spec = {"dur": 0, "fecha": fecha_corta(hoy), "escenas": escenas,
                "nfondo": extraer_fondos({e["fondo"] for e in escenas}, Path(tmp)), "fondos": Path(tmp).as_uri()}
        dibujar(spec, [(i + 0.9, carpeta / f"{prefijo}_{i + 1}.jpg") for i in range(len(escenas))])
    print(f"Guardadas {len(escenas)} historias en {carpeta}")


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))
    guion = json.loads((Path("datos") / f"{hoy}-guion.json").read_text(encoding="utf-8"))
    por_nombre = {m["nombre"].lower(): m for m in datos["mercados"]}

    escenas = [{"tipo": "h_tabla", "fondo": "velas", "ms": datos["mercados"][:12]}]
    for h in guion["historias"]:
        m = por_nombre.get(str(h.get("mercado")).lower())
        escenas.append({"tipo": "h_noticia", "titular": h["titular"], "texto": h["texto"], "m": m,
                        "fondo": FONDO.get(m["nombre"], "velas") if m else fondo_de(h["titular"] + " " + h["texto"])})
    pintar(escenas, hoy, Path("salida") / hoy)


if __name__ == "__main__":
    main()
