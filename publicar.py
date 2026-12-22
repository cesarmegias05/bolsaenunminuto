"""Paso 4: publica en Instagram el reel y las historias del día.

Necesita estas variables de entorno (en GitHub van como secretos):
  IG_USER_ID   id de la cuenta de Instagram
  IG_TOKEN     token de usuario del sistema de Meta (no caduca)
  MEDIA_BASE   URL pública donde están los archivos del día (GitHub Pages)
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://" + os.environ.get("IG_API_HOST", "graph.facebook.com") + "/" + os.environ.get("IG_API_VERSION", "v25.0")
USUARIO = os.environ["IG_USER_ID"]
TOKEN = os.environ["IG_TOKEN"]
BASE = os.environ["MEDIA_BASE"].rstrip("/")


def llamar(metodo, ruta, **params):
    params["access_token"] = TOKEN
    url = f"{API}/{ruta}"
    if metodo == "GET":
        req = Request(f"{url}?{urlencode(params)}")
    else:
        req = Request(url, data=urlencode(params).encode(), method="POST")
    try:
        with urlopen(req, timeout=60) as r:
            return json.load(r)
    except HTTPError as e:
        raise RuntimeError(f"Error de Instagram en {ruta}: {e.read().decode()}") from None


def esperar_listo(contenedor, minutos=8):
    for _ in range(minutos * 4):
        estado = llamar("GET", contenedor, fields="status_code")["status_code"]
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram no pudo procesar {contenedor}: {estado}")
        time.sleep(15)
    raise RuntimeError(f"Tiempo agotado esperando a {contenedor}")


def publicar(**campos):
    contenedor = llamar("POST", f"{USUARIO}/media", **campos)["id"]
    esperar_listo(contenedor)
    return llamar("POST", f"{USUARIO}/media_publish", creation_id=contenedor)["id"]


def publicar_historias(carpeta):
    publicadas = 0
    for img in sorted(carpeta.glob("historia_*.jpg")):
        try:
            hid = publicar(media_type="STORIES", image_url=f"{BASE}/{img.name}")
            print(f"Historia {img.name} publicada: {hid}")
            publicadas += 1
        except RuntimeError as e:  # una historia fallida no tumba el resto
            print(f"Aviso: {e}")
    return publicadas


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    if "--solo-historias" in sys.argv:
        if not publicar_historias(Path("salida") / hoy):
            sys.exit("No se ha publicado ninguna historia")
        return
    guion = json.loads((Path("datos") / f"{hoy}-guion.json").read_text(encoding="utf-8"))
    carpeta = Path("salida") / hoy

    rid = publicar(media_type="REELS", video_url=f"{BASE}/reel.mp4",
                   caption=guion["descripcion"], share_to_feed="true",
                   **({"cover_url": f"{BASE}/portada.jpg"} if (carpeta / "portada.jpg").exists() else {}))
    print(f"Reel publicado: {rid}")

    publicar_historias(carpeta)


if __name__ == "__main__":
    main()
