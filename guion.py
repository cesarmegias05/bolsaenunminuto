"""Paso 2b: convierte los datos del día en guion de reel y textos de historias con Gemini (gratis)."""
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from google import genai
from google.genai import errors, types

MODELO = os.environ.get("GEMINI_MODEL", "")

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


def modelos_candidatos(cliente):
    """GEMINI_MODEL si está puesto; si no, los Flash de texto disponibles, del más reciente al más antiguo."""
    if MODELO:
        return [MODELO]
    candidatos = []
    for m in cliente.models.list():
        nombre = m.name.removeprefix("models/")
        acciones = getattr(m, "supported_actions", None) or []
        if ("flash" in nombre and "generateContent" in acciones
                and not any(x in nombre for x in ("lite", "image", "tts", "live", "audio", "exp", "preview"))):
            candidatos.append(nombre)
    if not candidatos:
        raise RuntimeError("No encuentro ningún modelo Gemini Flash disponible; pon uno en GEMINI_MODEL")
    candidatos.sort(key=lambda n: [(1, int(x), "") if x.isdigit() else (0, 0, x) for x in re.split(r"[-.]", n)], reverse=True)
    return candidatos[:3]


def generar(cliente, contenido):
    """Prueba cada modelo hasta 3 veces; si Gemini está saturado (429/503) espera y reintenta."""
    ultimo_error = None
    for modelo in modelos_candidatos(cliente):
        for intento in range(3):
            try:
                print(f"Modelo: {modelo} (intento {intento + 1})")
                return cliente.models.generate_content(
                    model=modelo,
                    contents=contenido,
                    config=types.GenerateContentConfig(
                        system_instruction=INSTRUCCIONES,
                        response_mime_type="application/json",
                        temperature=0.7,
                    ),
                )
            except errors.APIError as e:
                ultimo_error = e
                if e.code not in (429, 500, 503):
                    break  # error que no se arregla esperando: probar el siguiente modelo
                time.sleep(30 * (intento + 1))
    raise RuntimeError(f"Gemini no respondió: {ultimo_error}")


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))

    cliente = genai.Client()  # lee la clave de la variable GEMINI_API_KEY
    respuesta = generar(cliente, json.dumps(datos, ensure_ascii=False))
    guion = json.loads(respuesta.text)
    salida = Path("datos") / f"{hoy}-guion.json"
    salida.write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado {salida}")
    print(guion["guion_reel"])


if __name__ == "__main__":
    main()
