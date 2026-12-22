"""Historias de la tarde: resumen de la sesión europea en salida/AAAA-MM-DD-europa/."""
import json
import sys
from datetime import datetime
from pathlib import Path

from google import genai

from config import EUROPA
from guion import generar
from historias import pintar
from recoger import datos_mercado, noticias

MIN_INDICES = 3   # con menos índices abiertos hoy (festivo) no se publica
NUM_NOTICIAS = 3

INSTRUCCIONES = f"""Eres el redactor de @bolsaenunminuto, una cuenta de Instagram en español que explica
la bolsa en un minuto. Escribes las historias de la tarde: cómo ha ido HOY la sesión en las bolsas europeas, ya cerradas.
Tono cercano, claro y sin tecnicismos innecesarios.

Reglas:
- Usa SOLO los datos y titulares que te paso. No inventes cifras, noticias ni causas: di por qué se ha movido
  un mercado solo si un titular lo explica.
- Céntrate en Europa y España: índices, empresas, BCE, macro. De Wall Street o Asia, solo si explica algo de Europa.
  Wall Street sigue abierta: no digas cómo ha cerrado.
- Los titulares pueden ser de primera hora y haberse quedado viejos: si un titular contradice los datos de cierre, mandan los datos.
- Redacta con tus propias palabras; no copies frases de los artículos.
- Nunca recomiendes comprar o vender nada. Es información, no asesoramiento.
- No repitas la misma noticia ni el mismo mercado en dos historias.

Devuelve JSON con esta forma exacta:
{{"historias": [{{"titular": "máx. 8 palabras", "texto": "máx. 25 palabras",
  "mercado": "nombre exacto del índice de los datos si la historia trata de ese índice, o null"}}]}}
Incluye exactamente {NUM_NOTICIAS} historias, de más a menos importante. La primera, sobre el índice más destacado del día."""


def historias_plantilla(mercados):
    """Plan B sin IA: los índices que más se han movido."""
    orden = sorted(mercados, key=lambda m: abs(m["variacion_pct"]), reverse=True)
    return [{"titular": f"El {m['nombre']} {'sube' if m['variacion_pct'] >= 0 else 'baja'} "
                        f"un {abs(m['variacion_pct']):.2f}%".replace(".", ","),
             "texto": "Uno de los movimientos más destacados de hoy en las bolsas europeas.",
             "mercado": m["nombre"]} for m in orden[:NUM_NOTICIAS]]


def textos(datos):
    respuesta = generar(genai.Client(), json.dumps(datos, ensure_ascii=False), INSTRUCCIONES)
    try:
        hs = [{"titular": h["titular"], "texto": h["texto"], "mercado": h.get("mercado")} for h in respuesta["historias"]]
        if hs:
            return hs[:NUM_NOTICIAS]
    except (KeyError, TypeError):
        pass
    print("Aviso: Gemini no disponible, uso los textos por plantilla")
    return historias_plantilla(datos["mercados"])


def main():
    hoy = datetime.now().strftime("%Y-%m-%d")
    mercados = [m for m in datos_mercado(EUROPA) if m["fecha"] == hoy]
    if len(mercados) < MIN_INDICES:
        print(f"Solo {len(mercados)} índices europeos con datos de hoy: no hay historias")
        return
    datos = {"fecha": hoy, "mercados": mercados, "noticias": noticias()}
    datos["historias"] = textos(datos)
    ruta = Path("datos") / f"{hoy}-europa.json"
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    dibujar_historias(datos)


def dibujar_historias(datos):
    por_nombre = {m["nombre"].lower(): m for m in datos["mercados"]}
    escenas = [{"tipo": "h_tabla", "fondo": "europa", "titulo": "Así ha cerrado Europa", "clave": "Europa",
                "ms": datos["mercados"]}]
    escenas += [{"tipo": "h_noticia", "fondo": "europa", "titular": h["titular"], "texto": h["texto"],
                 "m": por_nombre.get(str(h["mercado"]).lower())} for h in datos["historias"]]
    # nombre distinto al de las historias de la mañana para que no se sirva una imagen en caché
    pintar(escenas, datos["fecha"], Path("salida") / f"{datos['fecha']}-europa", "historia_europa")


if __name__ == "__main__":
    if len(sys.argv) > 1:   # python europa.py datos/AAAA-MM-DD-europa.json: solo vuelve a dibujar
        dibujar_historias(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    else:
        main()
