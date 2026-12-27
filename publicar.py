"""Paso 4: publica en Instagram el reel y las historias del día.

Necesita estas variables de entorno (en GitHub van como secretos):
  IG_USER_ID   id de la cuenta de Instagram
  IG_TOKEN     token de usuario del sistema de Meta (no caduca)
  MEDIA_BASE   URL pública donde están los archivos del día (GitHub Pages)

Lo ya publicado se apunta en publicado.json: si se vuelve a ejecutar, solo publica lo que falta.
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://" + os.environ.get("IG_API_HOST", "graph.facebook.com") + "/" + os.environ.get("IG_API_VERSION", "v25.0")
USUARIO = os.environ["IG_USER_ID"]
TOKEN = os.environ["IG_TOKEN"]
BASE = os.environ["MEDIA_BASE"].rstrip("/")
ESTADO = Path("publicado.json")   # nombre -> {"contenedor": id, "listo": bool, "id": publicación, "comentado": bool}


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
    except (URLError, TimeoutError, ConnectionError, ValueError) as e:
        raise RuntimeError(f"Sin respuesta válida de Instagram en {ruta}: {e}") from None


def esperar_listo(contenedor, minutos=8):
    for _ in range(minutos * 4):
        estado = llamar("GET", contenedor, fields="status_code")["status_code"]
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram no pudo procesar {contenedor}: {estado}")
        time.sleep(15)
    raise RuntimeError(f"Tiempo agotado esperando a {contenedor}")


def publicar(nombre, **campos):
    estado = json.loads(ESTADO.read_text()) if ESTADO.exists() else {}

    def apuntar(contenedor, listo, **mas):
        estado[nombre] = {"contenedor": contenedor, "listo": listo, **mas}
        ESTADO.write_text(json.dumps(estado))

    previo = estado.get(nombre)
    if previo and previo["listo"]:
        print(f"{nombre}: ya estaba publicado")
        return
    contenedor = None
    if previo:  # se pidió publicarlo y no se supo el resultado: se pregunta antes de repetir
        situacion = llamar("GET", previo["contenedor"], fields="status_code")["status_code"]
        if situacion == "PUBLISHED":
            apuntar(previo["contenedor"], True)
            print(f"{nombre}: ya estaba publicado")
            return
        if situacion == "FINISHED":
            contenedor = previo["contenedor"]
    if not contenedor:
        contenedor = llamar("POST", f"{USUARIO}/media", **campos)["id"]
        esperar_listo(contenedor)
    apuntar(contenedor, False)
    pid = llamar("POST", f"{USUARIO}/media_publish", creation_id=contenedor)["id"]
    apuntar(contenedor, True, id=pid)
    print(f"{nombre} publicado: {pid}")


def comentar(nombre, texto):
    """Primer comentario del reel: la pregunta del vídeo. Si falla solo avisa, porque el reel ya está publicado."""
    estado = json.loads(ESTADO.read_text()) if ESTADO.exists() else {}
    pieza = estado.get(nombre, {})
    if not pieza.get("id") or pieza.get("comentado"):
        return
    for intento in range(3):
        try:
            puestos = llamar("GET", f"{pieza['id']}/comments", fields="text")["data"]   # quizá lo puso un intento anterior
            if not any(c.get("text") == texto for c in puestos):
                llamar("POST", f"{pieza['id']}/comments", message=texto)
            pieza["comentado"] = True
            ESTADO.write_text(json.dumps(estado))
            print(f"Primer comentario: {texto}")
            return
        except RuntimeError as e:
            print(f"Aviso, comentario: {e}")
            time.sleep(20)


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    carpeta = Path("salida") / hoy
    piezas = []
    if "--solo-historias" not in sys.argv:
        guion = json.loads((Path("datos") / f"{hoy}-guion.json").read_text(encoding="utf-8"))
        reel = dict(media_type="REELS", video_url=f"{BASE}/reel.mp4",
                    caption=guion["descripcion"], share_to_feed="true")
        if (carpeta / "portada.jpg").exists():
            reel["cover_url"] = f"{BASE}/portada.jpg"
        piezas.append(("reel", reel))
    piezas += [(img.stem, dict(media_type="STORIES", image_url=f"{BASE}/{img.name}"))
               for img in sorted(carpeta.glob("historia_*.jpg"))]
    if not piezas:
        sys.exit("No hay nada que publicar")

    fallos = []
    for nombre, campos in piezas:  # un fallo no impide publicar el resto
        try:
            publicar(nombre, **campos)
        except RuntimeError as e:
            print(f"Aviso, {nombre}: {e}")
            fallos.append(nombre)
    if "--solo-historias" not in sys.argv and guion.get("pregunta"):
        comentar("reel", guion["pregunta"])
    if fallos:  # la ejecución queda en rojo y reintentar.yml la repite
        sys.exit("Sin publicar: " + ", ".join(fallos))


if __name__ == "__main__":
    main()
