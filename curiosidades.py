"""Reel e historias de curiosidades para las mañanas en que no hay cierres nuevos que contar.

Uno por cada festivo en el que no abren ni Wall Street ni Europa. Los textos están escritos a mano y con los datos
comprobados (fuentes al lado): aquí no interviene la IA. Uso: python curiosidades.py [AAAA-MM-DD] [--prueba]
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

from escena import crear_grupos
from historias import fecha_corta, pintar
from presentacion import escenas_de
from recoger import cierran_todos, ultima_sesion
from reel import COLA, montar, proximo, voz_y_tiempos

PIE = "\n\nContenido informativo, no es asesoramiento financiero.\n\n#bolsa #curiosidades #wallstreet #inversion #finanzas"


def dato(cifra, pie, fondo):
    return {"tipo": "cifra", "cifra": cifra.replace(" ", "\u00a0"),   # en una sola línea
             "pie": pie, "fondo": fondo}


def libre(fondo):
    return {"tipo": "libre", "fondo": fondo}


NAVIDAD = {
    "titulo": "El toro ilegal de Wall Street", "clave": "ilegal",
    "partes": [
        ("El toro de Wall Street llegó sin permiso.", {"tipo": "portada", "fondo": "eeuu"}),
        ("Ayer no abrieron ni Wall Street ni Europa, así que hoy van", libre("velas")),
        ("tres curiosidades de la bolsa.", dato("3", "Curiosidades", "velas")),
        # en.wikipedia.org/wiki/Charging_Bull
        ("Una. En diciembre de 1989,", dato("1989", "Diciembre", "eeuu")),
        ("un escultor dejó de noche, frente a la bolsa de Nueva York,", libre("eeuu")),
        ("un toro de bronce de más de 3 toneladas.", dato("3.200 kg", "De bronce", "eeuu")),
        ("La policía se lo llevó. Pero la gente protestó, y el toro acabó a dos calles de allí, donde sigue hoy.", libre("eeuu")),
        # en.wikipedia.org/wiki/Santa_Claus_rally (Stock Trader's Almanac)
        ("Dos. En Navidad, la bolsa suele subir.", {"tipo": "signo", "signo": 1, "fondo": "velas"}),
        ("Lo llaman el rally de Navidad, porque un rally es una racha de subidas.", libre("velas")),
        ("Son los 5 últimos días de bolsa del año y los 2 primeros del siguiente.", dato("5 + 2", "Días de bolsa", "velas")),
        ("En esos días, Wall Street gana de media un 1,3%.", dato("+1,3%", "De media", "velas")),
        ("Aunque no se cumple todos los años.", libre("velas")),
        # nippon.com/en/japan-data/h01927
        ("Y tres. La bolsa de Japón marcó un récord el último día de bolsa de 1989,", libre("asia")),
        ("y tardó 34 años en superarlo.", dato("34 años", "Para volver al récord", "asia")),
        ("¿Cuál no conocías?", libre("velas")),
        ("Te leo en comentarios.", {"tipo": "fin", "fondo": "velas", "titulo": "¿Cuál no conocías?", "clave": "conocías"}),
    ],
    "descripcion": "El toro de Wall Street llegó sin permiso.\n\nHoy no hay cierres nuevos que contar, así que van tres "
                   "curiosidades: el toro que apareció de noche, por qué se habla del rally de Navidad (una racha de subidas) y el récord que Japón tardó 34 años "
                   "en superar.\n\n¿Cuál no conocías? Te leo en comentarios." + PIE,
    "historias": [
        ("El toro llegó sin permiso", "Un escultor lo dejó de noche frente a la bolsa de Nueva York en diciembre de 1989. Pesa más de 3 toneladas.", "eeuu"),
        ("El rally de Navidad", "Un rally es una racha de subidas. Wall Street gana de media un 1,3% entre los 5 últimos días de bolsa del año y los 2 primeros del siguiente.", "velas"),
        ("34 años para un récord", "La bolsa de Japón marcó un récord el último día de bolsa de 1989. No lo superó hasta febrero de 2024.", "asia"),
    ],
}

ANO_NUEVO = {
    "titulo": "Wall Street era un muro", "clave": "muro",
    "partes": [
        ("Wall Street se llama así por un muro.", {"tipo": "portada", "fondo": "eeuu"}),
        ("Ayer no abrieron ni Wall Street ni Europa, así que hoy van", libre("velas")),
        ("tres curiosidades de la bolsa.", dato("3", "Curiosidades", "velas")),
        # baruch.cuny.edu/nycdata/infrastructure/wall_street.html
        ("Una. En 1653,", dato("1653", "Nueva Ámsterdam", "eeuu")),
        ("los holandeses levantaron una empalizada al norte de su colonia, la actual Nueva York.", libre("eeuu")),
        ("Los ingleses la derribaron en 1699, pero la calle se quedó con el nombre: la calle del muro.", libre("eeuu")),
        # guinnessworldrecords.com/world-records/oldest-stock-exchange
        ("Dos. La bolsa más antigua del mundo es la de Ámsterdam.", libre("europa")),
        ("Nació en 1602,", dato("1602", "Ámsterdam", "europa")),
        ("para negociar acciones de la Compañía de las Indias Orientales.", libre("europa")),
        # cityam.com (nacimiento del Dow), npr.org 19-jun-2018 (salida de GE)
        ("Y tres. El Dow Jones empezó en 1896", dato("1896", "Primer Dow Jones", "velas")),
        ("con solo 12 empresas.", dato("12", "Empresas", "velas")),
        ("La última de aquellas que quedaba, General Electric, salió en 2018.", libre("velas")),
        ("¿Cuál no conocías?", libre("velas")),
        ("Te leo en comentarios.", {"tipo": "fin", "fondo": "velas", "titulo": "¿Cuál no conocías?", "clave": "conocías"}),
    ],
    "descripcion": "Wall Street se llama así por un muro.\n\nHoy no hay cierres nuevos que contar, así que van tres "
                   "curiosidades: el muro de Nueva York, la bolsa más antigua del mundo y las 12 empresas con las que "
                   "empezó el Dow Jones.\n\n¿Cuál no conocías? Te leo en comentarios." + PIE,
    "historias": [
        ("Wall Street era un muro", "En 1653, los holandeses levantaron una empalizada al norte de su colonia. La derribaron en 1699, pero quedó el nombre.", "eeuu"),
        ("La bolsa más antigua", "Es la de Ámsterdam. Nació en 1602 para negociar acciones de la Compañía de las Indias Orientales.", "europa"),
        ("El Dow empezó con 12", "En 1896 lo formaban 12 empresas. La última que quedaba, General Electric, salió en 2018.", "velas"),
    ],
}

VIERNES_SANTO = {
    "titulo": "La peor caída de la historia", "clave": "caída",
    "partes": [
        ("El Dow Jones llegó a caer un 22,6% en un solo día.", {"tipo": "portada", "fondo": "eeuu"}),
        ("Ayer no abrieron ni Wall Street ni Europa, así que hoy van", libre("velas")),
        ("tres curiosidades de la bolsa.", dato("3", "Curiosidades", "velas")),
        # federalreservehistory.org/essays/stock-market-crash-of-1987
        ("Una. Fue el 19 de octubre de 1987, el lunes negro,", dato("1987", "19 de octubre", "eeuu")),
        ("y sigue siendo su mayor caída diaria en porcentaje.", dato("-22,6%", "En un día", "eeuu")),
        ("Después se crearon los cortafuegos: si la bolsa cae demasiado, se para un rato.", libre("eeuu")),
        # fool.com, 7-sep-2013
        ("Dos. Warren Buffett compró sus primeras acciones", libre("divisas")),
        ("con 11 años.", dato("11 años", "Warren Buffett", "divisas")),
        ("Pagó 38 dólares por cada una y las vendió a 40. Después pasaron de 200.", dato("38 → 40 $", "Y luego, más de 200", "divisas")),
        # en.wikipedia.org/wiki/Buttonwood_Agreement
        ("Y tres. La bolsa de Nueva York nació en 1792,", dato("1792", "Nueva York", "eeuu")),
        ("con un acuerdo entre 24 corredores.", dato("24", "Corredores", "eeuu")),
        ("¿Cuál no conocías?", libre("velas")),
        ("Te leo en comentarios.", {"tipo": "fin", "fondo": "velas", "titulo": "¿Cuál no conocías?", "clave": "conocías"}),
    ],
    "descripcion": "El Dow Jones llegó a caer un 22,6% en un solo día.\n\nHoy no hay cierres nuevos que contar, así que van "
                   "tres curiosidades: el lunes negro, las primeras acciones de Warren Buffett y los 24 corredores que "
                   "fundaron la bolsa de Nueva York.\n\n¿Cuál no conocías? Te leo en comentarios." + PIE,
    "historias": [
        ("Un 22,6% en un día", "El 19 de octubre de 1987, el Dow Jones sufrió su mayor caída diaria en porcentaje. Se conoce como el lunes negro.", "eeuu"),
        ("Buffett empezó con 11 años", "Compró sus primeras acciones a 38 dólares y las vendió a 40. Después pasaron de 200.", "velas"),
        ("24 corredores", "Con un acuerdo entre 24 corredores nació, en 1792, la bolsa de Nueva York.", "eeuu"),
    ],
}


def video_de(festivo: date):
    return {12: NAVIDAD, 1: ANO_NUEVO}.get(festivo.month, VIERNES_SANTO)


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][0] != "-" else datetime.now().strftime("%Y-%m-%d")
    festivo = ultima_sesion(date.fromisoformat(hoy))
    if not cierran_todos(festivo):
        sys.exit(f"El {festivo} sí hubo bolsa: toca el reel normal")
    v, carpeta = video_de(festivo), Path("salida") / hoy
    Path("datos").mkdir(exist_ok=True)
    (Path("datos") / f"{hoy}-guion.json").write_text(   # lo leen publicar.py y la release de TikTok
        json.dumps({"titulo_reel": v["titulo"], "descripcion": v["descripcion"]}, ensure_ascii=False), encoding="utf-8")
    pintar([{"tipo": "h_noticia", "titular": t, "texto": x, "fondo": f} for t, x, f in v["historias"]], hoy, carpeta)

    voz, palabras = voz_y_tiempos(" ".join(frase for frase, _ in v["partes"]), carpeta)
    total = round(palabras[-1]["fin"] + COLA, 2)
    escenas = escenas_de(v["partes"], palabras, total)
    escenas[-1]["cta"] = proximo(hoy)
    montar({"dur": total, "fecha": fecha_corta(hoy), "etiqueta": "CURIOSIDADES", "titulo": v["titulo"], "clave": v["clave"],
            "escenas": escenas, "grupos": crear_grupos(palabras, escenas)}, voz, carpeta)


if __name__ == "__main__":
    main()
