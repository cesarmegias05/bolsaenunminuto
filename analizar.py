"""Analiza los reels de cuentas de referencia con Business Discovery (API de Instagram).
No publica nada. Uso: python analizar.py cuenta1 cuenta2 ...
"""
import json
import os
import re
import statistics
import sys
from collections import Counter
from datetime import datetime
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

API = "https://" + os.environ.get("IG_API_HOST", "graph.facebook.com") + "/v25.0"
USUARIO, TOKEN = os.environ["IG_USER_ID"], os.environ["IG_TOKEN"]
CAMPOS = ("business_discovery.username({u}){{username,followers_count,media_count,"
          "media.limit(50){{caption,like_count,comments_count,media_product_type,timestamp,permalink}}}}")


def cuenta(nombre):
    url = f"{API}/{USUARIO}?" + urlencode({"fields": CAMPOS.format(u=nombre), "access_token": TOKEN})
    try:
        with urlopen(url, timeout=60) as r:
            return json.load(r)["business_discovery"]
    except HTTPError as e:
        print(f"- {nombre}: no disponible ({json.loads(e.read()).get('error', {}).get('message', '')[:80]})")
        return None


def main():
    reels = []
    for nombre in sys.argv[1:]:
        c = cuenta(nombre)
        if not c:
            continue
        seg = c.get("followers_count") or 1
        medias = c.get("media", {}).get("data", [])
        propios = [m for m in medias if m.get("media_product_type") == "REELS"]
        print(f"- {c['username']}: {seg} seguidores, {len(propios)} reels de sus últimas {len(medias)} publicaciones")
        for m in propios:
            inter = (m.get("like_count") or 0) + (m.get("comments_count") or 0)
            texto = m.get("caption") or ""
            reels.append({
                "cuenta": c["username"], "seguidores": seg, "interaccion": inter,
                "ratio": inter / seg * 100, "gancho": texto.split("\n")[0][:110],
                "largo_texto": len(texto), "hashtags": re.findall(r"#\w+", texto.lower()),
                "hora": datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z"), "enlace": m["permalink"],
            })
    if not reels:
        return
    reels.sort(key=lambda r: r["ratio"], reverse=True)
    top = reels[: max(10, len(reels) // 5)]
    print(f"\n== TOP {len(top)} reels por interacción / seguidores ==")
    for r in top:
        print(f"{r['ratio']:.2f}% | {r['cuenta']} | {r['hora']:%a %H:%M} UTC | {r['enlace']} | {r['gancho']}")
    for nombre, grupo in (("TOP", top), ("RESTO", reels[len(top):])):
        if grupo:
            print(f"\n== {nombre}: texto medio {statistics.mean(r['largo_texto'] for r in grupo):.0f} caracteres, "
                  f"hashtags medios {statistics.mean(len(r['hashtags']) for r in grupo):.1f}, "
                  f"con pregunta en el gancho {sum('?' in r['gancho'] for r in grupo) / len(grupo):.0%}, "
                  f"con emoji al inicio {sum(bool(r['gancho']) and not r['gancho'][0].isalnum() for r in grupo) / len(grupo):.0%}")
    print("\n== Horas de publicación (UTC) del TOP:", Counter(r["hora"].hour for r in top).most_common(5))
    print("== Días del TOP:", Counter(r["hora"].strftime("%a") for r in top).most_common(7))
    print("== Hashtags más usados en el TOP:", Counter(h for r in top for h in r["hashtags"]).most_common(15))


if __name__ == "__main__":
    main()
