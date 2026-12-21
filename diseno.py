"""Plantilla visual común de @bolsaenunminuto (colores, fuentes, utilidades de dibujo)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 1080, 1920
FONDO = (11, 22, 48)          # azul marino oscuro
FONDO_TARJETA = (20, 36, 72)
BLANCO = (245, 247, 250)
GRIS = (150, 162, 185)
VERDE = (34, 197, 94)
ROJO = (239, 68, 68)
ACENTO = (250, 204, 21)       # amarillo para el logo
# Instagram tapa ~250 px arriba y abajo en historias: el contenido va entre ZONA_SUP y ZONA_INF
ZONA_SUP, ZONA_INF = 230, ALTO - 300
CUENTA = "@bolsaenunminuto"

_FUENTES = {
    "bold": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}


def fuente(peso, tam):
    for ruta in _FUENTES[peso]:
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, tam)
    return ImageFont.load_default(tam)


def color_variacion(pct):
    return VERDE if pct >= 0 else ROJO


def texto_variacion(pct):
    return f"{'▲' if pct >= 0 else '▼'} {pct:+.2f}%".replace(".", ",")


def formato_numero(valor):
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def partir_lineas(draw, texto, font, ancho_max):
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        prueba = f"{actual} {p}".strip()
        if draw.textlength(prueba, font=font) <= ancho_max:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    return lineas


def lienzo(fecha_texto):
    img = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(img)
    d.text((80, 230), "BOLSA EN 1 MINUTO", font=fuente("bold", 40), fill=ACENTO)
    d.text((80, 282), fecha_texto, font=fuente("regular", 34), fill=GRIS)
    pie = fuente("regular", 30)
    d.text((80, ALTO - 285), CUENTA, font=pie, fill=GRIS)
    d.text((80, ALTO - 242), "Contenido informativo, no es asesoramiento financiero",
           font=fuente("regular", 24), fill=GRIS)
    return img, d


def mini_grafico(d, valores, caja, color):
    x0, y0, x1, y1 = caja
    if len(valores) < 2:
        return
    lo, hi = min(valores), max(valores)
    rango = (hi - lo) or 1
    puntos = [(x0 + i * (x1 - x0) / (len(valores) - 1),
               y1 - (v - lo) / rango * (y1 - y0)) for i, v in enumerate(valores)]
    d.line(puntos, fill=color, width=8, joint="curve")
    d.ellipse([puntos[-1][0] - 12, puntos[-1][1] - 12, puntos[-1][0] + 12, puntos[-1][1] + 12], fill=color)
