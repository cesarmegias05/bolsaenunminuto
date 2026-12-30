"""Paso 3b: monta el reel diario (voz, subtítulos animados, gráficos y fondos 3D) en salida/AAAA-MM-DD/reel.mp4."""
import json
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

import pildoras
from escena import crear_escenas, crear_grupos, crear_portada, escenas_de
from historias import fecha_corta
from personaje import PERSONAJES, dibujar_personaje
from render import FPS, dibujar, dibujar_video, extraer_fondos
from voz import generar_voz

INICIO_SERIE = datetime(2026, 12, 22)   # día 1 de la cuenta
INICIO_VOZ = 0.1                        # la voz arranca casi desde el primer fotograma
COLA = 2.2                              # segundos de cierre tras la última palabra
MUSICA = Path(__file__).parent / "musica.mp3"


def voz_de_prueba(texto, ruta):
    """Sin conexión: silencio con tiempos estimados (2,6 palabras/s). Solo para probar."""
    t, palabras = 0.0, []
    for p in texto.split():
        d = (len(p) + 2) / 16
        palabras.append({"t": p, "ini": t, "fin": t + d})
        t += d + (0.3 if re.search(r"[.?!]$", p) else 0)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", f"{t:.2f}", str(ruta)], check=True)
    return palabras


def voz_y_tiempos(texto, carpeta):
    """Graba la voz (o la reutiliza con --misma-voz) y devuelve su ruta y las palabras con sus tiempos."""
    carpeta.mkdir(parents=True, exist_ok=True)
    voz, tiempos = carpeta / "voz.wav", carpeta / "voz.json"
    if "--misma-voz" in sys.argv and tiempos.exists():
        palabras = json.loads(tiempos.read_text(encoding="utf-8"))
    else:
        palabras = voz_de_prueba(texto, voz) if "--prueba" in sys.argv else generar_voz(texto, voz)
        tiempos.write_text(json.dumps(palabras, ensure_ascii=False), encoding="utf-8")
    return voz, [{"t": p["t"], "ini": p["ini"] + INICIO_VOZ, "fin": p["fin"] + INICIO_VOZ} for p in palabras]


def clave_gancho(guion):
    """Palabra del gancho que se resalta: la clave del título si aparece; si no, la más larga."""
    palabras = [p.strip("¿?¡!.,:;") for p in guion["gancho"].split()]
    clave = guion.get("palabra_clave", "").lower()
    return clave if clave in [p.lower() for p in palabras] else max(palabras, key=len)


def con_curiosidad(cuerpo, partes):
    """Mete la curiosidad antes de la pregunta final. Devuelve el texto y la posición de su primera palabra."""
    antes, inicio, pregunta = cuerpo.rpartition("¿")
    return " ".join([antes.strip(), *(f for f, _ in partes), inicio + pregunta]), len(antes.split())


def montar(spec, voz, carpeta):
    """Dibuja el vídeo y lo une con la voz y la música: portada.jpg y reel.mp4 en `carpeta`."""
    total = spec["dur"]
    portada = spec.pop("portada", spec["escenas"][0])
    for e in spec["escenas"]:
        print(f"{e['ini']:6.2f}-{e['fin']:6.2f} {e['tipo']:8} {e['fondo']:9} "
              f"{(e.get('m') or {}).get('nombre', '') or e.get('cifra', '')}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        spec["nfondo"] = extraer_fondos({e["fondo"] for e in [portada, *spec["escenas"]]} - set(PERSONAJES), tmp / "fondos")
        if any(e["fondo"] in PERSONAJES for e in spec["escenas"]):
            dibujar_personaje(spec["escenas"], voz, total, INICIO_VOZ, tmp / "fondos")
        spec["fondos"] = (tmp / "fondos").as_uri()
        dibujar({**spec, "dur": 0, "grupos": [], "escenas": [portada]}, [(0, carpeta / "portada.jpg")])   # miniatura en Instagram
        dibujar_video(spec, tmp / "cuadros")
        retraso = int(INICIO_VOZ * 1000)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "cuadros" / "%05d.jpg"),
            "-i", str(voz), "-stream_loop", "-1", "-i", str(MUSICA), "-filter_complex",
            f"[1:a]aresample=44100,adelay={retraso}:all=1,apad[v];[2:a]volume=0.12,afade=t=out:st={total - 1.5}:d=1.5[m];"
            "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
            "-map", "0:v", "-map", "[a]", "-t", str(total),
            "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "7M", "-bufsize", "14M",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
            "-movflags", "+faststart", str(carpeta / "reel.mp4")], check=True)
    print(f"Guardado {carpeta / 'reel.mp4'}")


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][0] != "-" else datetime.now().strftime("%Y-%m-%d")
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))
    guion = json.loads((Path("datos") / f"{hoy}-guion.json").read_text(encoding="utf-8"))
    carpeta = Path("salida") / hoy
    cuerpo, partes = guion["guion_reel"], []
    if (pildoras.ACTIVA or "--curiosidad" in sys.argv) and "¿" in cuerpo:
        partes = pildoras.pildora_de(date.fromisoformat(hoy))
        cuerpo, i = con_curiosidad(cuerpo, partes)
        i += len(guion["gancho"].split())
    voz, palabras = voz_y_tiempos(f"{guion['gancho']} {cuerpo}", carpeta)

    total = round(palabras[-1]["fin"] + COLA, 2)
    if partes:
        j = i + sum(len(f.split()) for f, _ in partes)
        escenas = crear_escenas(palabras[:i] + palabras[j:], datos["mercados"], clave_gancho(guion), total)
        ini = palabras[i]["ini"] - 0.1
        fin = palabras[j]["ini"] - 0.12   # empieza la pregunta final
        k = next(n for n, e in enumerate(escenas) if e["fin"] >= fin - 0.01)   # la última antes de la curiosidad
        escenas[k]["fin"] = ini
        escenas[k + 1:k + 1] = escenas_de(partes, palabras[i:j], fin, desde=True)
    else:
        escenas = crear_escenas(palabras, datos["mercados"], clave_gancho(guion), total, guion.get("dinero"))
    if pregunta := guion.get("pregunta"):
        escenas[-1].update(titulo=pregunta, clave="-")   # la última es siempre la de cierre
    dia = (datetime.strptime(hoy, "%Y-%m-%d") - INICIO_SERIE).days + 1
    montar({"dur": total, "fecha": fecha_corta(hoy), "etiqueta": f"DÍA {dia}" if dia > 0 else "HOY",
            "titulo": guion["titulo_reel"], "clave": guion.get("palabra_clave", ""),
            "pregunta": pregunta,
            "portada": crear_portada(guion["titulo_reel"], guion["guion_reel"], datos["mercados"]),
            "escenas": escenas, "grupos": crear_grupos(palabras[len(guion["gancho"].split()):], escenas)}, voz, carpeta)


if __name__ == "__main__":
    main()
