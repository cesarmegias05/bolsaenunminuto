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

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

INSTRUCCIONES = """Eres el guionista de @bolsaenunminuto, una cuenta de Instagram en español que explica
la bolsa mundial en un minuto. Tono cercano, claro y sin tecnicismos innecesarios.

Reglas:
- Usa SOLO los datos y titulares que te paso. No inventes cifras ni noticias.
- Redacta con tus propias palabras; no copies frases de los artículos.
- Los datos son de la última sesión cerrada antes de hoy. Fíjate en "hoy_es" y en la "fecha" de cada mercado: no hables
  de cierre o inicio de semana, mes o año si no toca, y no digas que algo pasa "hoy" si es de la sesión anterior.
  Si la "fecha" de un mercado no es la de ayer (fin de semana o festivo), di el día ("el viernes") en vez de "ayer".
  Si la "fecha" es la de hoy (Asia, petróleo, oro, bitcoin), la sesión puede seguir abierta: di "esta mañana" o
  "a esta hora", nunca "cierra" o "al cierre".
- Escribe las cifras con números y símbolos, tal como están en los datos ("0,42%", "S&P 500", "IBEX 35", "7.318 puntos"),
  nunca con letras. No redondees los porcentajes salvo en el gancho.
- No satures de números: para cada mercado, su variación en %. Di niveles o precios solo una o dos veces en todo el guion
  y sin decimales ("casi 90 dólares").
- El gancho y el titulo_reel tienen que ser ciertos con los datos: no digas que algo hunde, sacude o arrastra a los mercados
  si otros suben o si los titulares no lo cuentan.
- No des una causa ("arrastrado por...", "impulsado por...") si no aparece en los titulares.
- Nunca recomiendes comprar o vender nada. Es información, no asesoramiento.
- El guion del reel debe leerse en voz alta en 50-55 segundos: entre 115 y 140 palabras, contando que las cifras se leen largas.
- Estructura que mejor funciona en cuentas de bolsa en español:
  1. GANCHO (primera frase, máx. 12 palabras): el dato más llamativo con su cifra concreta y un verbo
     contundente ("El Nasdaq se desploma un 3%...", "El oro marca su peor semana en años..."). Nada de saludos.
  2. AYER: qué pasó en Wall Street, Europa y Asia, con cifras, y POR QUÉ (usa los titulares).
  3. HOY: si los titulares mencionan algo que ocurre hoy o esta semana (datos, resultados, bancos centrales),
     di a qué hay que estar atento. Si no hay nada, omítelo.
  4. CIERRE: una pregunta directa al espectador para que comente (ej. "¿Crees que es momento de comprar o de esperar? Te leo en comentarios").
- En la descripción, empieza con el gancho y termina con la misma pregunta.

Devuelve JSON con esta forma exacta:
{
  "titulo_reel": "gancho para la portada en MAYÚSCULAS, máx. 6 palabras, mejor como pregunta o dato llamativo (ej. ¿SE ACABA LA SUBIDA?)",
  "palabra_clave": "UNA palabra del titulo_reel para resaltar en color",
  "guion_reel": "texto completo para la voz en off",
  "descripcion": "texto del post con 3-5 hashtags al final y la frase 'Contenido informativo, no es asesoramiento financiero.'",
  "historias": [
    {"titular": "máx. 8 palabras", "texto": "máx. 25 palabras", "mercado": "nombre del índice relacionado o null"}
  ]
}
Incluye entre 3 y 5 historias con lo más destacado."""


def _orden(nombre):
    return [(1, int(x), "") if x.isdigit() else (0, 0, x) for x in re.split(r"[-.]", nombre)]


def modelos_candidatos(cliente):
    """GEMINI_MODEL si está puesto; si no, los 2 Flash y los 2 Flash-Lite más recientes (todos gratis)."""
    if MODELO:
        return [MODELO]
    flash, lite = [], []
    for m in cliente.models.list():
        nombre = m.name.removeprefix("models/")
        acciones = getattr(m, "supported_actions", None) or []
        if "flash" not in nombre or "generateContent" not in acciones:
            continue
        if any(x in nombre for x in ("image", "tts", "live", "audio", "exp", "preview")):
            continue
        (lite if "lite" in nombre else flash).append(nombre)
    flash.sort(key=_orden, reverse=True)
    lite.sort(key=_orden, reverse=True)
    return flash[:2] + lite[:2]


def generar(cliente, contenido, instrucciones=INSTRUCCIONES):
    """Prueba cada modelo 2 veces; si Gemini está saturado (429/5xx) espera y pasa al siguiente."""
    for modelo in modelos_candidatos(cliente):
        for intento in range(2):
            try:
                print(f"Modelo: {modelo} (intento {intento + 1})")
                respuesta = cliente.models.generate_content(
                    model=modelo,
                    contents=contenido,
                    config=types.GenerateContentConfig(
                        system_instruction=instrucciones,
                        response_mime_type="application/json",
                        temperature=0.7,
                    ),
                )
                return json.loads(respuesta.text)
            except errors.APIError as e:
                print(f"  Gemini: {e.code} {e.status}")
                if e.code not in (429, 500, 503):
                    break
                time.sleep(20 * (intento + 1))
            except json.JSONDecodeError:
                print("  Respuesta no válida, reintento")
    return None


def _cifra(m):
    signo = "sube" if m["variacion_pct"] >= 0 else "baja"
    return f"{m['nombre']} {signo} un {abs(m['variacion_pct']):.1f} por ciento".replace(".", ",")


def guion_plantilla(datos):
    """Plan B sin IA: guion y historias montados solo con los datos de mercado."""
    mercados = {m["nombre"]: m for m in datos["mercados"]}
    def grupo(nombres):
        return ", ".join(_cifra(mercados[n]) for n in nombres if n in mercados)
    ordenados = sorted(datos["mercados"], key=lambda m: abs(m["variacion_pct"]), reverse=True)
    estrella = ordenados[0] if ordenados else None
    guion = []
    if g := grupo(["S&P 500", "Nasdaq", "Dow Jones"]):
        guion.append(f"En Wall Street, {g}.")
    if g := grupo(["Euro Stoxx 50", "IBEX 35", "DAX"]):
        guion.append(f"En Europa, {g}.")
    if g := grupo(["Nikkei 225", "Hang Seng"]):
        guion.append(f"En Asia, {g}.")
    if g := grupo(["Oro", "Petróleo Brent", "Bitcoin"]):
        guion.append(f"En materias primas y cripto, {g}.")
    if estrella:
        guion.append(f"El movimiento más fuerte es el de {estrella['nombre']}.")
    guion.append("¿Crees que mañana seguirá la tendencia? Te leo en comentarios.")
    historias = [{"titular": f"{m['nombre']}: {m['variacion_pct']:+.1f}%".replace(".", ","),
                  "texto": "Uno de los movimientos más destacados de la última sesión.",
                  "mercado": m["nombre"]} for m in ordenados[:3]]
    return {
        "titulo_reel": "¿CÓMO CERRARON LOS MERCADOS?",
        "palabra_clave": "MERCADOS",
        "guion_reel": " ".join(guion),
        "descripcion": "Resumen de la última sesión en los mercados mundiales en un minuto. "
                       "Contenido informativo, no es asesoramiento financiero. "
                       "#bolsa #mercados #wallstreet #inversion #economia",
        "historias": historias,
        "plantilla": True,
    }


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
    datos = json.loads((Path("datos") / f"{hoy}.json").read_text(encoding="utf-8"))

    cliente = genai.Client()  # lee la clave de la variable GEMINI_API_KEY
    f = datetime.strptime(hoy, "%Y-%m-%d")
    hoy_es = f"{DIAS[f.weekday()]} {f:%d/%m/%Y}"
    guion = generar(cliente, json.dumps({"hoy_es": hoy_es, **datos}, ensure_ascii=False))
    if guion is None:
        print("Aviso: Gemini no disponible, uso el guion por plantilla")
        guion = guion_plantilla(datos)
    salida = Path("datos") / f"{hoy}-guion.json"
    salida.write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado {salida}")
    print(guion["guion_reel"])


if __name__ == "__main__":
    main()
