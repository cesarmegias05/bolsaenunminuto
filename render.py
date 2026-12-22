"""Dibuja la plantilla (plantilla/plantilla.html) con Chrome y guarda los fotogramas."""
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent
FPS = 30


def extraer_fondos(nombres, carpeta):
    """Pasa los vídeos de fondo a fotogramas sueltos; devuelve cuántos tiene cada uno."""
    for n in nombres:
        (carpeta / n).mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAIZ / "fondos" / f"{n}.mp4"),
                        "-q:v", "4", str(carpeta / n / "%04d.jpg")], check=True)
    return min(len(list((carpeta / n).glob("*.jpg"))) for n in nombres)


def dibujar(spec, tiempos_rutas, calidad=92):
    with sync_playwright() as p:
        ruta = os.environ.get("CHROME")
        nav = p.chromium.launch(**({"executable_path": ruta} if ruta else {"channel": "chrome"}))
        pag = nav.new_page(viewport={"width": 1080, "height": 1920})
        pag.goto((RAIZ / "plantilla" / "plantilla.html").as_uri())
        pag.evaluate("d => preparar(d)", spec)
        for t, ruta in tiempos_rutas:
            pag.evaluate("t => cuadro(t)", t)
            pag.screenshot(path=str(ruta), type="jpeg", quality=calidad)
        nav.close()


def _trabajo(args):
    dibujar(*args)


def dibujar_video(spec, carpeta):
    """Todos los fotogramas del reel, repartidos entre los núcleos disponibles."""
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob("*.jpg"):
        viejo.unlink()
    n = round(spec["dur"] * FPS)
    todos = [(i / FPS, carpeta / f"{i:05d}.jpg") for i in range(n)]
    nucleos = os.cpu_count() or 2
    tam = -(-n // nucleos)
    spec = json.loads(json.dumps(spec))
    with ProcessPoolExecutor(nucleos) as ej:
        list(ej.map(_trabajo, [(spec, todos[i:i + tam], 90) for i in range(0, n, tam)]))
