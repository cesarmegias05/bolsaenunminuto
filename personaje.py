"""El torito que explica los vídeos: dibuja sus fotogramas con la boca siguiendo la voz (personaje/personaje.html)."""
import base64
import json
import os
import shutil
import subprocess
import threading
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent
FPS = 30
PERSONAJES = ("profesor", "presentador")
TORO = "fuerte_"   # "fuerte_" = toro cachas; "" = torito de dibujos
PASO = 2        # se dibuja un fotograma de cada dos (15 por segundo, como en animación) para tardar la mitad
FUNDIDO = 0.5   # se dibuja un poco antes y después de cada escena, para los fundidos


def con_personaje(escenas, nombre):
    """El personaje sale en las escenas sin fondo propio ("velas"). En las demás se ve entera la imagen de lo que se cuenta,
    con el dato arriba ("alto")."""
    salida = []
    if escenas[-1]["tipo"] == "fin":   # la pregunta ya sale en la pizarra mientras la dice
        *escenas, dicha, final = escenas
        escenas.append({**final, "ini": dicha["ini"]})
    for e in escenas:
        if e["fondo"] != "velas":
            e = {**e, "alto": e["tipo"] != "imagen"}
        else:
            e = {**e, "fondo": nombre}
            if e["tipo"] == "libre":   # sin rótulo: subtítulos abajo, que no le tapen la cara
                e.update(tipo="imagen", titulo="", cifra="", signo=0)
        salida.append(e)
    return salida


def _suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def boca(voz, n, retraso):
    """Apertura de la boca (0-1) en cada fotograma, según el volumen de la voz."""
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(voz), "-ac", "1", "-ar", "24000", "-f", "s16le", "-"],
                           check=True, capture_output=True).stdout
    a = np.frombuffer(crudo, np.int16) / 32768
    vol = np.zeros(n)
    for i in range(n):
        ini = int((i / FPS - retraso) * 24000)
        trozo = a[max(0, ini - 400):max(0, ini + 800)]
        vol[i] = np.sqrt(np.mean(trozo ** 2)) if len(trozo) else 0
    abre = np.clip(vol / max(np.percentile(vol, 90), 1e-3), 0, 1) ** 0.75
    abre[vol < 0.012] = 0
    for i in range(1, n):   # se abre deprisa y se cierra poco a poco
        abre[i] = max(abre[i], abre[i - 1] * 0.55) if abre[i] < abre[i - 1] else 0.35 * abre[i - 1] + 0.65 * abre[i]
    return abre


def gestos(escenas, voz, total, retraso):
    """Postura en cada fotograma: al cambiar de escena señala la pizarra y levanta las cejas."""
    n = round(total * FPS)
    abre, postura, k = boca(voz, n, retraso), [], 0
    for i in range(n):
        t = i / FPS
        while k < len(escenas) - 1 and t >= escenas[k]["fin"]:
            k += 1
        e = escenas[k]
        q, dur = t - e["ini"], e["fin"] - e["ini"]
        rotulo = e["tipo"] not in ("imagen", "fin")
        senala = _suave(min(q / 0.35, (min(dur, 2.6) - q) / 0.4)) if rotulo else 0.0
        otro = _suave(min(q / 0.4, (min(dur, 1.8) - q) / 0.4)) * 0.5 if not rotulo else 0.0
        postura.append({"t": t, "o": round(float(abre[i]), 3), "a": round(float(np.sin(t * 5)) * 0.35, 3),
                        "brazo": [round(senala * 0.95, 3), round(otro, 3)],
                        "ceja": round(0.25 + 0.75 * _suave(min(q / 0.2, (1.4 - q) / 0.4)), 3),
                        "giro": round(0.1 * float(np.sin(t * 1.1)) - 0.14 * senala, 3),
                        "mira": [round(0.5 * senala, 3), round(0.3 * senala, 3)]})
    return postura


class _Silencio(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def _trabajo(args):
    url, tareas = args
    with sync_playwright() as p:
        ruta = os.environ.get("CHROME")
        nav = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
                                **({"executable_path": ruta} if ruta else {"channel": "chrome"}))
        pag = nav.new_page(viewport={"width": 1080, "height": 1920})
        pag.goto(url)
        pag.wait_for_function("window.listo", timeout=120000)
        for postura, archivo in tareas:
            Path(archivo).write_bytes(base64.b64decode(pag.evaluate("e => cuadro(e)", postura).split(",")[1]))
        nav.close()


def dibujar_personaje(escenas, voz, total, retraso, carpeta):
    """Guarda en carpeta/<personaje>/NNNN.jpg los fotogramas en los que sale, numerados por su sitio en el vídeo."""
    postura = gestos(escenas, voz, total, retraso)
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Silencio, directory=str(RAIZ)))
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    trabajos, nucleos = [], os.cpu_count() or 2
    for nombre in {e["fondo"] for e in escenas} & set(PERSONAJES):
        (carpeta / nombre).mkdir(parents=True, exist_ok=True)
        tramos = [(e["ini"] - FUNDIDO - PASO / FPS, e["fin"] + FUNDIDO) for e in escenas if e["fondo"] == nombre]
        tareas = [(p, str(carpeta / nombre / f"{i + 1:04d}.jpg")) for i, p in enumerate(postura)
                  if i % PASO == 0 and any(a <= p["t"] <= b for a, b in tramos)]
        url = f"http://127.0.0.1:{servidor.server_port}/personaje/personaje.html?e={TORO}{nombre}"
        tam = -(-len(tareas) // nucleos)
        trabajos += [(url, json.loads(json.dumps(tareas[i:i + tam]))) for i in range(0, len(tareas), tam)]
    with ProcessPoolExecutor(nucleos) as ej:
        list(ej.map(_trabajo, trabajos))
    servidor.shutdown()
    for _, tareas in trabajos:   # los saltados repiten el anterior
        for _, archivo in tareas:
            a = Path(archivo)
            for k in range(1, PASO):
                shutil.copy(a, a.with_name(f"{int(a.stem) + k:04d}.jpg"))
    print(f"Personaje: {sum(len(t) for _, t in trabajos)} fotogramas")
