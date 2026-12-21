"""Paso 2b: convierte los datos del día en guion de reel y textos de historias con Gemini (gratis)."""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from google import genai
from google.genai import types

MODELO = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")

INSTRUCCIONES = """Eres el guionista de @bolsaenunminuto, una cuenta de Instagram en español que explica
la bolsa mundial en un minuto. Tono cercano, claro y sin tecnicismos innecesarios.

Reglas:
- Usa SOLO los datos y titulares que te paso. No inventes cifras ni noticias.
- Redacta con tus propias palabras; no copies frases de los artículos.
- Nunca recomiendes comprar o vender nada. Es información, no asesoramiento.
- El guion del reel debe leerse en voz alta en 50-60 segundos (unas 140-160 palabras).

Devuelve JSON con esta forma exacta:
{
  "titulo_reel": "gancho corto para la portada, máx. 6 palabras",
  "guion_reel": "texto completo para la voz en off",
  "descripcion": "texto del post con 3-5 hashtags al final y la frase 'Contenido informativo, no es asesoramiento financiero.'",
  "historias": [
    {"titular": "máx. 8 palabras", "texto": "máx. 25 palabras", "mercado": "nombre del índice relacionado o null"}
  ]
}
Incluye entre 3 y 5 historias con lo más destacado."""


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))

    cliente = genai.Client()  # lee la clave de la variable GEMINI_API_KEY
    respuesta = cliente.models.generate_content(
        model=MODELO,
        contents=json.dumps(datos, ensure_ascii=False),
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCCIONES,
            response_mime_type="application/json",
            temperature=0.7,
        ),
    )
    guion = json.loads(respuesta.text)
    salida = Path("datos") / f"{hoy}-guion.json"
    salida.write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado {salida}")
    print(guion["guion_reel"])


if __name__ == "__main__":
    main()
