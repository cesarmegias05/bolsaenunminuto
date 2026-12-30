"""Arranque del reel de bolsa: qué habría pasado ayer con 10.000 euros. Lo escribe el código, no la IA: cifras siempre exactas."""
from datetime import date

EUROS = 10000
MINIMO = 0.3   # por debajo de este % la cifra no llama la atención
DIAS = ["el lunes", "el martes", "el miércoles", "el jueves", "el viernes", "el sábado", "el domingo"]
INDICES = ["S&P 500", "Nasdaq", "IBEX 35", "DAX", "Euro Stoxx 50"]   # ya cerrados cuando sale el reel
# donde estaba la otra cifra. Sin bitcoin (se mueve tanto que saldría casi siempre) ni divisas
SITIOS = {"S&P 500": "Estados Unidos", "Nasdaq": "Estados Unidos", "IBEX 35": "España", "DAX": "Alemania",
          "Nikkei 225": "Japón", "Hang Seng": "Hong Kong"}
COSAS = {"Oro": "el oro", "Petróleo Brent": "el petróleo"}


def euros(m):
    return round(abs(m["variacion_pct"]) * EUROS / 100)


def _num(n):
    return f"{n:,}".replace(",", ".")


def arranque(mercados, hoy):
    """Gancho, reto y desenlace, o None si ayer no se movió nada lo suficiente."""
    ayer = {m["nombre"]: m for m in mercados if m["nombre"] in INDICES}
    if not ayer:
        return None
    m = max(ayer.values(), key=lambda m: abs(m["variacion_pct"]))
    if abs(m["variacion_pct"]) < MINIMO:
        return None
    signo = 1 if m["variacion_pct"] > 0 else -1
    contrarios = [o for o in mercados if o["variacion_pct"] * signo < 0 and o["nombre"] in {**SITIOS, **COSAS}
                  and SITIOS.get(o["nombre"]) != SITIOS.get(m["nombre"], "")]
    otro = max(contrarios, key=lambda o: abs(o["variacion_pct"]), default=None)
    if not otro or abs(otro["variacion_pct"]) < MINIMO:
        return None
    fecha = date.fromisoformat(m["fecha"])
    dia = "ayer" if (date.fromisoformat(hoy) - fecha).days == 1 else DIAS[fecha.weekday()]
    gana, n = signo < 0, _num(euros(otro))
    pct = f"{'sube' if gana else 'baja'} un {str(abs(otro['variacion_pct'])).replace('.', ',')}%"
    pais = SITIOS.get(otro["nombre"])
    return {
        "gancho": f"Con {_num(EUROS)} euros en el {m['nombre']}, {dia} {'perdiste' if gana else 'ganaste'} {_num(euros(m))}.",
        "reto": f"{'En otro país' if pais else 'Con otra cosa'} habrías {'ganado' if gana else 'perdido'} {n}: al final te digo cuál.",
        "desenlace": f"¿Y dónde estaban esos {n} euros? " + (f"En {pais}: su bolsa {pct}." if pais else f"En {COSAS[otro['nombre']]}, que {pct}."),
        "mercado": m["nombre"], "otro": otro["nombre"], "sitio": pais or otro["nombre"], "dia": dia,
    }
