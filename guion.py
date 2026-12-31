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

import dinero
import pildoras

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
  nunca con letras. No redondees los porcentajes.
- No satures de números: para cada mercado, su variación en %. Di niveles o precios solo una o dos veces en todo el guion
  y sin decimales, y que quede claro que es el precio y no lo que se mueve ("baja hasta casi 90 dólares", nunca
  "baja casi 90 dólares").
- El gancho y el titulo_reel tratan de la misma noticia y tienen que ser ciertos con los datos: no digas que algo hunde,
  sacude o arrastra a los mercados si otros suben o si los titulares no lo cuentan.
- Escribe para alguien que no sabe nada de bolsa. Ni el gancho ni el titulo_reel llevan jerga ni anglicismos ("rally",
  "bajista", "volatilidad", "semiconductores"): di "subida", "caída", "fabricantes de chips". Si en el resto del guion hace
  falta un término de bolsa, explícalo en pocas palabras la primera vez ("el rally de Navidad, la subida típica de estas fechas").
- No des una causa ("arrastrado por...", "impulsado por...") si no aparece en los titulares.
- Nunca recomiendes comprar o vender nada. Es información, no asesoramiento.
- El guion del reel debe leerse en voz alta en 50-55 segundos: entre 115 y 140 palabras, contando que las cifras se leen largas.
- Estructura que mejor funciona en cuentas de bolsa en español:
  1. GANCHO (campo "gancho", entre 4 y 8 palabras y máx. 45 letras; se dice en 2 segundos): una pregunta que despierte curiosidad sobre la
     noticia más llamativa del día, con palabras de la calle, sin cifras y sin dar la respuesta ("¿Quién frenó ayer a
     Wall Street?", "¿Por qué se hunde el petróleo?"). Nada de saludos. No prometas nada que el guion no conteste: usa "por qué"
     solo si los titulares dicen la causa; si no, pregunta otra cosa que los datos sí respondan ("¿Qué bolsa subió
     más ayer?"). Tiene que entenderse sola que va de la bolsa: nombra la bolsa, el petróleo, el oro... y evita frases con
     doble sentido ("las compras navideñas" suena a regalos). Tampoco preguntes por el futuro ("¿Subirá la bolsa?"): eso queda para el CIERRE.
     Nunca va del dólar, el euro u otras divisas: se mueven muy poco y la flecha del Euro/Dólar confunde.
  2. RESPUESTA (primera frase de "guion_reel", máx. 14 palabras): contesta al gancho con UN solo mercado, por su nombre, y su
     variación exacta ("El Nasdaq se deja un 1,14% por las tecnológicas."). La causa completa puede ir en la frase siguiente.
     No repitas el gancho dentro de "guion_reel".
  3. AYER: qué pasó en Wall Street, Europa y Asia, con cifras, y POR QUÉ (usa los titulares).
  4. HOY: si los titulares mencionan algo que ocurre hoy o esta semana (datos, resultados, bancos centrales),
     di a qué hay que estar atento. Si no hay nada, omítelo.
  5. CIERRE (campo "pregunta", máx. 40 letras; no la escribas en "guion_reel", se añade sola): una pregunta al espectador que se
     conteste con UNA palabra, porque da dos opciones o porque es de sí o no, sobre la noticia principal y distinta del gancho
     ("¿Mañana el Nasdaq sube o baja?", "¿Oro o bitcoin?", "¿Te lo esperabas, sí o no?"). Una sola frase, que se entienda
     sola. Nunca preguntes si comprar o vender.
- En la descripción, empieza con el gancho y su respuesta, y termina con la misma pregunta del campo "pregunta".

Devuelve JSON con esta forma exacta:
{
  "titulo_reel": "gancho para la portada en MAYÚSCULAS, máx. 6 palabras, mejor como pregunta o dato llamativo (ej. ¿SE ACABA LA SUBIDA?)",
  "palabra_clave": "UNA palabra del titulo_reel para resaltar en color, mejor si también está en el gancho",
  "gancho": "la pregunta inicial, entre 4 y 8 palabras, entre ¿ y ?",
  "guion_reel": "resto de la voz en off, desde la RESPUESTA hasta HOY, sin la pregunta final",
  "pregunta": "la pregunta del CIERRE, entre ¿ y ?",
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


JERGA = re.compile(r"\b(rall(y|ies)|bull|bear|alcistas?|bajistas?|volatilidad|semiconductor(es)?|futuros|commodit(y|ies)"
                   r"|yields?|spreads?|selloff|sell-off|hawkish|dovish|tapering|bps)\b", re.I)
DIVISAS = re.compile(r"\b(d[oó]lar|euro|yen|libra|divisas?)\b", re.I)
PREGUNTA_SEGURA = "¿Mañana la bolsa sube o baja?"
GANCHO_SEGURO = "¿Subieron o bajaron las bolsas?"   # el resumen siempre lo contesta


def revisar_gancho(guion):
    """El gancho tiene que ser una sola pregunta corta y sin jerga: es lo primero que se oye y ocupa toda la pantalla."""
    gancho = " ".join(str(guion.get("gancho") or "").split())
    if not re.fullmatch(r"¿[^?!.…]+\?", gancho) or len(gancho.split()) < 3 or len(gancho) > 55 \
            or JERGA.search(gancho) or DIVISAS.search(gancho):
        print(f"Aviso: gancho no válido ({gancho!r}), uso el de reserva")
        gancho = GANCHO_SEGURO
    guion["gancho"] = gancho
    guion["guion_reel"] = guion["guion_reel"].removeprefix(gancho).strip()   # por si lo repite
    return guion


def revisar_pregunta(guion, desenlace=""):
    """La pregunta final se contesta con una palabra: también sale en pantalla y es el primer comentario."""
    pregunta = " ".join(str(guion.get("pregunta") or "").split())
    if not re.fullmatch(r"¿[^¿?!.…]+\?", pregunta) or len(pregunta) > 48 or not re.search(r"\b[ou]\b", pregunta) \
            or re.search(r"\b(compr|vend)", pregunta, re.I):
        print(f"Aviso: pregunta no válida ({pregunta!r}), uso la de reserva")
        pregunta = PREGUNTA_SEGURA
    guion["pregunta"] = pregunta
    cuerpo = re.sub(r"\s*Te leo en (los )?comentarios\W*$", "", guion["guion_reel"])   # por si ha escrito el cierre
    cuerpo = re.sub(r"\s*¿[^¿?]*\?\s*$", "", cuerpo)
    guion["guion_reel"] = " ".join(filter(None, [cuerpo, desenlace, pregunta, "Te leo en comentarios."]))
    return guion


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
    historias = [{"titular": f"{m['nombre']}: {m['variacion_pct']:+.1f}%".replace(".", ","),
                  "texto": "Uno de los movimientos más destacados de la última sesión.",
                  "mercado": m["nombre"]} for m in ordenados[:3]]
    return {
        "titulo_reel": "¿CÓMO CERRARON LOS MERCADOS?",
        "palabra_clave": "MERCADOS",
        "gancho": GANCHO_SEGURO,
        "guion_reel": " ".join(guion),
        "pregunta": PREGUNTA_SEGURA,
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
    instrucciones = INSTRUCCIONES
    if pildoras.ACTIVA:   # deja sitio a la curiosidad, que añade reel.py
        instrucciones = instrucciones.replace("50-55 segundos: entre 115 y 140 palabras", "42-46 segundos: entre 95 y 115 palabras")
    if a := dinero.arranque(datos["mercados"], hoy):   # Gemini no ve el mercado del desenlace: es la sorpresa
        print("Arranque:", a["gancho"], a["reto"])
        instrucciones = dinero.instrucciones(instrucciones, a)
        datos = {**datos, "mercados": [m for m in datos["mercados"] if m["nombre"] != a["otro"]]}
    datos = {**datos, "mercados": [{k: v for k, v in m.items() if k != "anterior"} for m in datos["mercados"]]}
    guion = generar(cliente, json.dumps({"hoy_es": hoy_es, **datos}, ensure_ascii=False), instrucciones)
    if guion is None:
        print("Aviso: Gemini no disponible, uso el guion por plantilla")
        guion = guion_plantilla(datos)
    if a:
        guion = dinero.poner(guion, a)
    else:
        revisar_gancho(guion)
    revisar_pregunta(guion, a["desenlace"] if a else "")
    salida = Path("datos") / f"{hoy}-guion.json"
    salida.write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado {salida}")
    print("Portada:", guion["titulo_reel"])
    print(guion["gancho"], guion["guion_reel"])


if __name__ == "__main__":
    main()
