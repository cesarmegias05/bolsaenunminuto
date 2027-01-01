"""Arranque del reel de bolsa: qué habría pasado ayer con 10.000 euros. Lo escribe el código, no la IA: cifras siempre exactas."""
import re
from datetime import date

EUROS = 10000
MINIMO = 0.3   # por debajo de este % la cifra no llama la atención
DIAS = ["el lunes", "el martes", "el miércoles", "el jueves", "el viernes", "el sábado", "el domingo"]
INDICES = ["S&P 500", "Nasdaq", "IBEX 35", "DAX"]   # ya cerrados cuando sale el reel
# donde estaba la otra cifra. Sin bitcoin (se mueve tanto que saldría casi siempre) ni divisas
SITIOS = {"S&P 500": "Estados Unidos", "Nasdaq": "Estados Unidos", "IBEX 35": "España", "DAX": "Alemania",
          "Nikkei 225": "Japón", "Hang Seng": "Hong Kong"}
QUE_ES = {"S&P 500": "las 500 grandes de EE. UU.", "Nasdaq": "las grandes tecnológicas", "IBEX 35": "las 35 grandes de España",
          "DAX": "las grandes de Alemania"}   # se lee en pantalla: la voz no se para a explicarlo
COSAS = {"Oro": "el oro", "Petróleo Brent": "el petróleo"}


def euros(m):
    return round(abs(m["variacion_pct"]) * EUROS / 100)


def _num(n):
    return f"{n:,}".replace(",", ".")


def _pct(m):
    return f"{abs(m['variacion_pct']):g}".replace(".", ",") + "%"


def _opciones(pais, otro, m, hoy):
    """Tres sitios para jugar a adivinar, con el bueno entre ellos; el orden cambia cada día."""
    bueno = pais or COSAS[otro].removeprefix("el ").capitalize()
    resto = [x for x in ("Japón", "Alemania", "Hong Kong", "España") + (() if pais else ("Oro", "Petróleo")) if x not in (bueno, SITIOS[m])]
    d = date.fromisoformat(hoy).toordinal()
    opciones = [resto[d % len(resto)], resto[(d + 1) % len(resto)]]
    opciones.insert(d % 3, bueno)
    return opciones


def arranque(mercados, hoy):
    """Gancho, reto y desenlace, o None si ayer no se movió nada lo suficiente."""
    ayer = {m["nombre"]: m for m in mercados if m["nombre"] in INDICES and m["fecha"] < hoy}   # sesión ya cerrada
    if not ayer:
        return None
    m = max(ayer.values(), key=lambda m: abs(m["variacion_pct"]))
    if abs(m["variacion_pct"]) < MINIMO:
        return None
    signo = 1 if m["variacion_pct"] > 0 else -1
    # solo de la misma sesión: a las 7:00 Asia, el oro y el petróleo llevan ya el movimiento de hoy, y «habrías ganado» sería falso
    misma = [o if o["fecha"] == m["fecha"] else {**o, **o["anterior"]} for o in mercados
             if m["fecha"] in (o["fecha"], o.get("anterior", {}).get("fecha"))]
    contrarios = [o for o in misma if o["variacion_pct"] * signo < 0 and o["nombre"] in {**SITIOS, **COSAS}
                  and SITIOS.get(o["nombre"]) != SITIOS.get(m["nombre"], "")]
    otro = max(contrarios, key=lambda o: abs(o["variacion_pct"]), default=None)
    if not otro or abs(otro["variacion_pct"]) < MINIMO:
        return None
    fecha = date.fromisoformat(m["fecha"])
    dia = "ayer" if (date.fromisoformat(hoy) - fecha).days == 1 else DIAS[fecha.weekday()]
    gana, n = signo < 0, _num(euros(otro))
    pct = f"{'subió' if gana else 'bajó'} un {_pct(otro)}"
    pais = SITIOS.get(otro["nombre"])
    return {
        "gancho": f"Con {_num(EUROS)} euros en el {m['nombre']}, {dia} {'perdiste' if gana else 'ganaste'} {_num(euros(m))}.",
        "reto": f"{'En otro país' if pais else 'En otro sitio'} habrías {'ganado' if gana else 'perdido'} {n}, ¿adivinas dónde?",
        "desenlace": f"¿Y dónde estaban esos {n} euros? " + (f"En {pais}: su bolsa {pct}." if pais else f"En {COSAS[otro['nombre']]}, que {pct}."),
        "mercado": m["nombre"], "otro": otro["nombre"], "otro_pct": otro["variacion_pct"], "sitio": pais or otro["nombre"].split()[0], "dia": dia,
        "opciones": _opciones(pais, otro["nombre"], m["nombre"], hoy), "que_es": QUE_ES[m["nombre"]],
        "pct": _pct(m), "verbo": "bajó" if gana else "subió",
    }


def instrucciones(base, a):
    """Lo que cambia para Gemini cuando el arranque ya está escrito: solo redacta el centro."""
    m = a["mercado"]
    return base.replace("50-55 segundos: entre 115 y 140 palabras", "30-38 segundos: entre 75 y 95 palabras") + f"""

IMPORTANTE, HOY EL ARRANQUE Y EL DESENLACE YA ESTÁN ESCRITOS (esto manda sobre lo anterior):
- El vídeo empieza diciendo: "{a['gancho']} {a['reto']}" Devuelve "gancho" vacío y no repitas esas frases ni hables de euros ganados o perdidos.
- La primera frase de "guion_reel" tiene 14 palabras como mucho: la variación exacta del {m} y, si sale en los titulares, la causa
  ("El Nasdaq cayó un 1,14% por las dudas con la inteligencia artificial."). No expliques qué es el {m}: ya se lee en pantalla.
  No nombres ahí ningún otro mercado.
- No digas en ningún campo qué hizo {a['otro']} ({a['sitio']}): es la sorpresa del final.
  Tampoco lo nombres en "pregunta", que sale en pantalla desde el principio.
- "titulo_reel" trata del {m}. La "descripcion" empieza por: "{a['gancho']}" """


def poner(guion, a):
    """Mete el arranque en el guion de Gemini y quita lo que destriparía el final. El desenlace lo añade guion.py."""
    cuerpo = guion["guion_reel"].strip()
    nombres = [a["otro"].split()[0]] + [a["sitio"]] * (a["sitio"] in ("Japón", "Hong Kong"))   # de EE. UU. o España se habla igual
    spoiler = re.compile(rf"(?<!\w)(?:{'|'.join(map(re.escape, nombres))})(?!\w)", re.I)
    frases = [f for f in re.split(r"(?<=[.!?…])\s+", cuerpo) if not spoiler.search(f)]
    if not frases or a["pct"] not in frases[0].replace(",0%", "%") or a["mercado"].lower() not in frases[0].lower():
        frases.insert(0, f"El {a['mercado']} {a['verbo']} un {a['pct']}.")
    if spoiler.search(str(guion.get("pregunta"))):
        guion = {**guion, "pregunta": ""}   # guion.py pone la de reserva
    return {**guion, "gancho": a["gancho"], "guion_reel": " ".join([a["reto"], *frases]), "dinero": a}
