"""Decide qué se ve en cada momento del reel: escenas, fondos y grupos de subtítulos."""
import re
import unicodedata

from dinero import euros

# palabra que se dice -> índice que se enseña
ALIAS = {r"bitcoin": "Bitcoin", r"oro": "Oro", r"brent|petroleo|crudo": "Petróleo Brent", r"ibex": "IBEX 35",
         r"dax": "DAX", r"nikkei": "Nikkei 225", r"hang seng": "Hang Seng", r"nasdaq": "Nasdaq",
         r"dow jones|dow": "Dow Jones", r"s&p": "S&P 500", r"euro stoxx|eurostoxx": "Euro Stoxx 50",
         r"euro/dolar|eurodolar|dolar": "Euro/Dólar"}
REGIONES = {r"wall street|estados unidos|eeuu": "eeuu", r"europ\w*": "europa",
            r"asia\w*|japon\w*|tokio": "asia", r"chin[ao]s?|hong kong": "china",
            r"espan\w*": "espana", r"aleman\w*": "alemania"}
INDICES = {"eeuu": ["S&P 500", "Nasdaq", "Dow Jones"], "europa": ["Euro Stoxx 50", "IBEX 35", "DAX"],
           "asia": ["Nikkei 225", "Hang Seng"]}
INDICES |= {"china": INDICES["asia"], "espana": INDICES["europa"], "alemania": INDICES["europa"]}
# región o mercado -> fondo: sitios que se reconocen de un vistazo
PAISAJE = {"eeuu": "calle", "europa": "torre", "asia": "fuji", "china": "asia", "espana": "alcala", "alemania": "brandeburgo"}
FONDO = {"S&P 500": "calle", "Dow Jones": "calle", "Nasdaq": "chip", "Euro Stoxx 50": "torre", "IBEX 35": "alcala",
         "DAX": "brandeburgo", "Nikkei 225": "fuji", "Hang Seng": "asia",
         "Oro": "oro", "Petróleo Brent": "petroleo", "Bitcoin": "bitcoin", "Euro/Dólar": "divisas"}
GRAVE = r"\b(guerra|ataqu|atac|bombarde|invasi|invad|muert|mata|victima|atentad|terremot|huracan|incendi|accident|pandemi|tragedi)"
MIN_ESCENA = 0.9


def _normal(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


def _buscar(tokens, tabla):
    """[(posición de la palabra, valor)] de lo que se menciona en la frase, en orden."""
    texto, inicios = "", []
    for w in tokens:
        inicios.append(len(texto))
        texto += _normal(w["t"]) + " "
    hallados = []
    for patron, valor in tabla.items():
        for m in re.finditer(rf"(?<!\w)(?:{patron})(?!\w)", texto):
            hallados.append((max(i for i, p in enumerate(inicios) if p <= m.start()), valor))
    return sorted(hallados)


def frases(palabras):
    grupo, salida = [], []
    for w in palabras:
        grupo.append(w)
        if re.search(r"[.!?…]$", w["t"]):
            salida.append(grupo)
            grupo = []
    return salida + ([grupo] if grupo else [])


def fondo_de(texto, defecto="velas"):
    tokens = [{"t": p} for p in texto.split()]
    if h := _buscar(tokens, ALIAS):
        return FONDO[h[0][1]]
    h = _buscar(tokens, REGIONES)
    return PAISAJE[h[0][1]] if h else defecto


def _porcentaje(palabra):
    m = re.search(r"(\d+(?:,\d+)?)\s?%", palabra)
    return float(m[1].replace(",", ".")) if m else None


def _golpes(frase, marcas, por_nombre, ini):
    """Respuesta al gancho: nombre y flecha y, al decir el porcentaje, la cifra enorme. None si la frase no encaja."""
    if len({n for _, _, n in marcas}) != 1:
        return None
    m = por_nombre[marcas[0][2]]
    pct = next((w for w in frase if _porcentaje(w["t"]) is not None), None)
    if not pct or abs(_porcentaje(pct["t"]) - abs(m["variacion_pct"])) > 0.06:
        return None
    base = {"tipo": "golpe", "fondo": FONDO[m["nombre"]], "m": m}
    cambio = pct["ini"] - 0.1
    if cambio - ini < MIN_ESCENA:
        return [{**base, "ini": ini, "cifra": True}]
    return [{**base, "ini": ini}, {**base, "ini": cambio, "cifra": True}]


def escenas_de(partes, palabras, total, desde=False):
    """Pone a cada escena el inicio y el fin de la frase que la acompaña. Con `desde`, no empieza en el segundo 0."""
    escenas, n = [], 0
    for frase, escena in partes:
        escenas.append({**escena, "ini": max(palabras[n]["ini"] - 0.1, 0) if n or desde else 0.0})
        n += len(frase.split())
    for a, b in zip(escenas, escenas[1:] + [{"ini": total}]):
        a["fin"] = b["ini"]
    return escenas


def crear_portada(titulo, texto, mercados):
    """Miniatura del perfil: título y el primer mercado del que habla el guion."""
    por_nombre = {m["nombre"]: m for m in mercados}
    tokens = [{"t": p} for p in texto.split()]
    citados = [n for _, n in _buscar(tokens, ALIAS) if n in por_nombre]
    destacado = citados[0] if citados else "S&P 500"
    return {"tipo": "portada", "ini": 0.0, "fin": 1.0, "fondo": fondo_de(titulo, FONDO[destacado]),
            "m": por_nombre.get(destacado)}


def fondo_gancho(gancho, respuesta, alias, por_nombre):
    """Oro, petróleo, bitcoin o monedas si se pregunta por ellos; si no, el toro si la respuesta sube y el oso si baja."""
    if (f := fondo_de(gancho)) in ("oro", "petroleo", "bitcoin", "divisas"):
        return f
    citados = [n for r in respuesta for _, n in _buscar(r, alias)]
    if not citados:
        return f if f != "velas" else "calle"
    if re.search(GRAVE, _normal(gancho)):   # con una desgracia de por medio, nada de estatuas doradas
        return FONDO[citados[0]]
    return "toro" if por_nombre[citados[0]]["variacion_pct"] >= 0 else "oso"


def _otro(dinero, por_nombre):
    """El mercado del desenlace, con su variación de la sesión que se cuenta (la de por_nombre puede ser ya la de hoy)."""
    m = por_nombre[dinero["otro"]]
    return {**m, "variacion_pct": dinero.get("otro_pct", m["variacion_pct"])}


def _adivina(frase, dinero):
    """Nada más decir la cifra, justo antes de «¿adivinas dónde?», cambia el plano y salen tres opciones."""
    p = next((i for i, w in enumerate(frase) if w["t"].startswith("¿")), None)
    if not p or not dinero.get("opciones"):   # guiones de antes del 5-ene-2027
        return []
    return [{"tipo": "opciones", "ini": min(frase[p - 1]["ini"] + 0.6, frase[p]["ini"] - 0.1), "fondo": "bombilla", "opciones": dinero["opciones"]}]


def _de_dinero(fs, dinero, por_nombre):
    """Arranque con los 10.000 euros: el contador que baja o sube y, en la segunda frase, la otra cifra sin decir dónde."""
    m, otro = por_nombre[dinero["mercado"]], _otro(dinero, por_nombre)
    return [{"tipo": "dinero", "ini": 0.0, "fondo": "maletin", "m": m, "dia": dinero["dia"], "euros": euros(m),
             "golpe": fs[0][-1]["ini"]},
            {"tipo": "reto", "ini": fs[1][0]["ini"] - 0.12, "fondo": "cohete" if otro["variacion_pct"] > 0 else "termometro",
             "m": otro, "euros": euros(otro)}] + _adivina(fs[1], dinero)


def crear_escenas(palabras, mercados, clave, total, dinero=None):
    """La primera frase es siempre el gancho; la segunda, su respuesta. Con `dinero`, las dos primeras son de dinero.py."""
    por_nombre = {m["nombre"]: m for m in mercados}
    alias = {k: v for k, v in ALIAS.items() if v in por_nombre}
    fs = frases(palabras)
    gancho = " ".join(w["t"] for w in fs[0])
    esc = [{"tipo": "gancho", "ini": 0.0, "fondo": fondo_gancho(gancho, fs[1:2], alias, por_nombre), "titulo": gancho, "clave": clave,
            "tiempos": [w["ini"] for w in fs[0]]}]
    if dinero:
        esc = _de_dinero(fs, dinero, por_nombre)
    primera = 2 if dinero else 1                              # frases que ya tienen su escena
    fondo = "velas"
    for i, f in enumerate(fs[primera:], primera):
        ini = f[0]["ini"] - 0.12
        ultima = i == len(fs) - 1
        texto = " ".join(w["t"] for w in f)
        if ultima and len(f) <= 8 and "?" not in texto:     # "Te leo en comentarios"
            esc.append({"tipo": "fin", "ini": ini, "fondo": "velas"})
            continue
        if dinero and i == len(fs) - 3:                       # el desenlace: dónde estaba la otra cifra
            m = _otro(dinero, por_nombre)
            esc.append({"tipo": "golpe", "ini": ini, "fondo": FONDO[m["nombre"]], "m": {**m, "nombre": dinero["sitio"]}, "cifra": True, "euros": euros(m)})
            continue
        if "¿" in texto:
            fondo = "velas"
            esc.append({"tipo": "libre", "ini": ini, "fondo": fondo})
            continue
        marcas = [(p, "m", n) for p, n in _buscar(f, alias)]
        regiones = _buscar(f, REGIONES)
        if regiones:
            region = regiones[0][1]
            fondo = PAISAJE[region]
        elif marcas:
            fondo = FONDO[marcas[0][2]]
        else:
            fondo = "velas"
        if not marcas:
            pct = next(((p, m[0]) for p, w in enumerate(f) if (m := re.search(r"\d[\d.,]*\s?%", w["t"]))), None)
            esc.append({"tipo": "libre", "ini": ini, "fondo": fondo})
            if pct:
                esc.append({"tipo": "cifra", "ini": f[pct[0]]["ini"] - 0.1, "fondo": fondo, "cifra": pct[1]})
            continue
        if i == primera and (golpes := _golpes(f, marcas, por_nombre, ini)):
            if dinero:
                # la pausa de antes se cuenta a veces dentro de la primera palabra: que no se coma las opciones
                golpes = [{**golpes[0], "ini": max(ini, f[0]["fin"] - 0.35), "cifra": True, "pie": dinero.get("que_es", "")}]   # la cifra, desde el principio
            esc += golpes
            fondo = esc[-1]["fondo"]
            continue
        if regiones and regiones[0][0] < marcas[0][0]:
            ms = [por_nombre[n] for n in INDICES[region] if n in por_nombre
                  and not (dinero and n == dinero["otro"])]           # el desenlace no se adelanta
            esc.append({"tipo": "tablero" if ms else "libre", "ini": ini, "fondo": fondo, "ms": ms})
        elif marcas[0][0] > 0:                               # frase que empieza sin mercado: se adelanta el primero
            marcas[0] = (0, *marcas[0][1:])
        for p, _, n in marcas:
            if esc[-1]["tipo"] == "mercado" and esc[-1]["m"]["nombre"] == n:
                continue
            esc.append({"tipo": "mercado", "ini": f[p]["ini"] - 0.12, "fondo": FONDO[n], "m": por_nombre[n]})
        fondo = esc[-1]["fondo"]
    if esc[-1]["tipo"] != "fin":
        esc.append({"tipo": "fin", "ini": palabras[-1]["fin"] + 0.1, "fondo": "velas"})
    limpias = []                                             # quita escenas que apenas se verían
    for a, b in zip(esc, esc[1:] + [None]):
        a["fin"] = b["ini"] if b else total
        if a["fin"] - a["ini"] >= MIN_ESCENA or a["tipo"] in ("gancho", "dinero", "opciones", "fin"):
            limpias.append(a)
        elif limpias:
            limpias[-1]["fin"] = a["fin"]
    return limpias


JUNTAS = {"wall street", "hang seng", "s&p 500", "ibex 35", "dow jones", "estados unidos", "euro stoxx", "stoxx 50",
          "nikkei 225", "por ciento", "bancos centrales", "reserva federal"}

COLGANTES = set("un una el la los las lo de del a al en y e o u que se su sus con por es si más pero hasta como".split())


def crear_grupos(palabras, escenas):
    """Subtítulos de 1 a 4 palabras; corta en la puntuación y al cambiar entre centrado y abajo."""
    def escena(t):
        return next((e for e in escenas if t < e["fin"]), escenas[-1])
    grupos, actual = [], []
    for i, w in enumerate(palabras):
        e = escena((w["ini"] + w["fin"]) / 2)
        libre = e["tipo"] == "libre"
        color = None
        if "%" in w["t"] and e["tipo"] == "mercado":
            color = "sube" if e["m"]["variacion_pct"] >= 0 else "baja"
        if actual and (actual[0]["libre"] != libre or (libre and actual[0]["esc"] != e["ini"])):
            grupos.append(actual)
            actual = []
        actual.append({"t": w["t"].rstrip(",.;:"), "ini": w["ini"], "fin": w["fin"], "c": color, "libre": libre, "esc": e["ini"]})
        largo = sum(len(p["t"]) + 1 for p in actual)
        sig = palabras[i + 1]["t"] if i + 1 < len(palabras) else ""
        if re.search(r"[,.;:!?…]$", w["t"]):
            grupos.append(actual)
            actual = []
        elif _normal(f"{w['t']} {sig}").rstrip(",.;:!?") in JUNTAS:
            continue
        elif len(actual) >= 4 or largo >= 13 or largo + len(sig) > 22:
            sobra = []                                       # no dejar "un", "de", "y el" colgando
            while len(actual) > 1 and actual[-1]["t"] in COLGANTES:
                sobra.insert(0, actual.pop())
            grupos.append(actual)
            actual = sobra
    if actual:
        grupos.append(actual)
    salida = []
    for g, s in zip(grupos, grupos[1:] + [None]):
        fin = g[-1]["fin"] + 0.35
        salida.append({"ini": g[0]["ini"] - 0.05, "fin": min(fin, s[0]["ini"] - 0.05) if s else fin,
                       "libre": g[0]["libre"], "palabras": g})
    return salida
