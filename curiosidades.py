"""Reel e historias para las mañanas en que no hay cierres nuevos que contar.

Tras un festivo en el que no abren ni Wall Street ni Europa, tres curiosidades (aquí abajo). Los domingos y los lunes, un
término de bolsa explicado (terminos.py). Los textos están escritos a mano y con los datos comprobados (fuentes al lado):
aquí no interviene la IA. Uso: python curiosidades.py [AAAA-MM-DD] [--prueba]
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

from escena import crear_grupos
from historias import fecha_corta, pintar
from presentacion import escenas_de
from recoger import sin_cierres_nuevos, ultima_sesion
from reel import COLA, montar, voz_y_tiempos
from terminos import TERMINOS, dato, imagen, libre

INICIO_TERMINOS = date(2026, 12, 27)   # domingo del primer vídeo de terminos.py
PIE = "\n\nContenido informativo, no es asesoramiento financiero.\n\n#bolsa #curiosidades #wallstreet #inversion #finanzas"
PIE_TERMINO = ("\n\n¿Qué término te explicamos otro día? Te leo en comentarios.\n\nContenido informativo, no es asesoramiento "
               "financiero.\n\n#bolsa #aprendebolsa #educacionfinanciera #inversion #finanzas")

NAVIDAD = {
    "titulo": "El toro ilegal de Wall Street", "clave": "ilegal",
    "partes": [
        ("El toro de Wall Street llegó sin permiso.", imagen("toro", "El toro ilegal de Wall Street", "ilegal")),
        ("Ayer no abrieron ni Wall Street ni Europa, así que hoy van", libre("velas")),
        ("tres curiosidades de la bolsa.", dato("3", "Curiosidades", "velas")),
        # en.wikipedia.org/wiki/Charging_Bull
        ("Una. En diciembre de 1989,", dato("1989", "Diciembre", "eeuu")),
        ("un escultor dejó de noche, frente a la bolsa de Nueva York,", imagen("calle")),
        ("un toro de bronce de más de 3 toneladas.", imagen("toro", cifra="3.200 kg")),
        ("La policía se lo llevó. Pero la gente protestó, y el toro acabó a dos calles de allí, donde sigue hoy.", imagen("toro")),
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
        ("El toro llegó sin permiso", "Un escultor lo dejó de noche frente a la bolsa de Nueva York en diciembre de 1989. Pesa más de 3 toneladas.", "toro"),
        ("El rally de Navidad", "Un rally es una racha de subidas. Wall Street gana de media un 1,3% entre los 5 últimos días de bolsa del año y los 2 primeros del siguiente.", "velas"),
        ("34 años para un récord", "La bolsa de Japón marcó un récord el último día de bolsa de 1989. No lo superó hasta febrero de 2024.", "asia"),
    ],
}

ANO_NUEVO = {
    "titulo": "Wall Street era un muro", "clave": "muro",
    "partes": [
        ("Wall Street se llama así por un muro.", imagen("muro", "Wall Street era un muro", "muro")),
        ("Ayer no abrieron ni Wall Street ni Europa, así que hoy van", libre("velas")),
        ("tres curiosidades de la bolsa.", dato("3", "Curiosidades", "velas")),
        # baruch.cuny.edu/nycdata/infrastructure/wall_street.html
        ("Una. En 1653,", imagen("muro", cifra="1653")),
        ("los holandeses levantaron una empalizada al norte de su colonia, la actual Nueva York.", imagen("muro")),
        ("Los ingleses la derribaron en 1699, pero la calle se quedó con el nombre: la calle del muro.", imagen("calle")),
        # guinnessworldrecords.com/world-records/oldest-stock-exchange
        ("Dos. La bolsa más antigua del mundo es la de Ámsterdam.", imagen("amsterdam")),
        ("Nació en 1602,", imagen("amsterdam", cifra="1602")),
        ("para negociar acciones de la Compañía de las Indias Orientales.", imagen("barco")),
        # cityam.com (nacimiento del Dow), npr.org 19-jun-2018 (salida de GE)
        ("Y tres. El Dow Jones empezó en 1896", dato("1896", "Primer Dow Jones", "velas")),
        ("con solo 12 empresas.", imagen("doce", cifra="12")),
        ("La última de aquellas que quedaba, General Electric, salió en 2018.", imagen("bombilla")),
        ("¿Cuál no conocías?", libre("velas")),
        ("Te leo en comentarios.", {"tipo": "fin", "fondo": "velas", "titulo": "¿Cuál no conocías?", "clave": "conocías"}),
    ],
    "descripcion": "Wall Street se llama así por un muro.\n\nHoy no hay cierres nuevos que contar, así que van tres "
                   "curiosidades: el muro de Nueva York, la bolsa más antigua del mundo y las 12 empresas con las que "
                   "empezó el Dow Jones.\n\n¿Cuál no conocías? Te leo en comentarios." + PIE,
    "historias": [
        ("Wall Street era un muro", "En 1653, los holandeses levantaron una empalizada al norte de su colonia. La derribaron en 1699, pero quedó el nombre.", "muro"),
        ("La bolsa más antigua", "Es la de Ámsterdam. Nació en 1602 para negociar acciones de la Compañía de las Indias Orientales.", "amsterdam"),
        ("El Dow empezó con 12", "En 1896 lo formaban 12 empresas. La última que quedaba, General Electric, salió en 2018.", "doce"),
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


def video_de(hoy: date):
    """El vídeo que toca esa mañana."""
    if hoy.weekday() in (6, 0):
        n = (hoy - INICIO_TERMINOS).days // 7 * 2 + (hoy.weekday() == 0)   # dos por semana
        t = TERMINOS[n % len(TERMINOS)]
        return {**t, "etiqueta": "APRENDE BOLSA", "descripcion": f"{t['titulo']}\n\n{t['resumen']}{PIE_TERMINO}"}
    return {"etiqueta": "CURIOSIDADES", **{12: NAVIDAD, 1: ANO_NUEVO}.get(ultima_sesion(hoy).month, VIERNES_SANTO)}


def main():
    hoy = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][0] != "-" else datetime.now().strftime("%Y-%m-%d")
    if not sin_cierres_nuevos(date.fromisoformat(hoy)):
        sys.exit(f"El {hoy} hay cierres nuevos: toca el reel normal")
    v, carpeta = video_de(date.fromisoformat(hoy)), Path("salida") / hoy
    Path("datos").mkdir(exist_ok=True)
    (Path("datos") / f"{hoy}-guion.json").write_text(   # lo leen publicar.py y la release de TikTok
        json.dumps({"titulo_reel": v["titulo"], "descripcion": v["descripcion"]}, ensure_ascii=False), encoding="utf-8")
    pintar([{"tipo": "h_noticia", "titular": t, "texto": x, "fondo": f} for t, x, f in v["historias"]], hoy, carpeta)

    voz, palabras = voz_y_tiempos(" ".join(frase for frase, _ in v["partes"]), carpeta)
    total = round(palabras[-1]["fin"] + COLA, 2)
    escenas = escenas_de(v["partes"], palabras, total)
    montar({"dur": total, "fecha": fecha_corta(hoy), "etiqueta": v["etiqueta"], "titulo": v["titulo"], "clave": v["clave"],
            "escenas": escenas, "grupos": crear_grupos(palabras, escenas)}, voz, carpeta)


if __name__ == "__main__":
    main()
