"""Curiosidad breve para los reels de los días de bolsa: va justo antes de la pregunta final.

Textos escritos a mano y con los datos comprobados (fuentes al lado). Una por reel, en este orden; al acabarse, vuelven a
empezar. Para quitarla o ponerla en el reel diario: ACTIVA.
"""
from datetime import date

from terminos import dato, imagen, libre, lista

ACTIVA = False
INICIO = date(2026, 12, 29)   # martes del primer reel con curiosidad

PILDORAS = [
    [   # marketplace.org/story/2013/08/22/nasdaq-trading-glitches-and-squirrels
        ("Una curiosidad: el Nasdaq se ha apagado dos veces", dato("2", "Apagones del Nasdaq", "eeuu")),
        ("por culpa de una ardilla. En 1987 y en 1994, mordieron o tocaron los cables.", lista(("1987", "Una ardilla"), ("1994", "Otra ardilla"), fondo="eeuu")),
    ], [   # eia.gov/todayinenergy/detail.php?id=43495
        ("Una curiosidad: el petróleo llegó a valer menos que cero.", dato("< 0 $", "20 de abril de 2020", "petroleo")),
        ("En abril de 2020 no había dónde guardarlo, y en Estados Unidos hubo quien pagó por quitárselo de encima.", imagen("petroleo")),
    ], [   # benzinga.com/general/education/21/10/23258001
        ("Una curiosidad: en las bolsas de China y Japón, los colores van al revés.", imagen("asia")),
        ("El rojo es que sube, y el verde, que baja.", lista(("Rojo", "Sube"), ("Verde", "Baja"), fondo="asia")),
    ], [   # gold.org/goldhub/data/how-much-gold
        ("Una curiosidad: todo el oro extraído en la historia", imagen("oro")),
        ("cabría en un cubo de menos de 23 metros de lado.", dato("23 m", "Por cada lado", "oro")),
    ], [   # guinnessworldrecords.com/world-records/696240
        ("Una curiosidad: en 2010, alguien pagó 10.000 bitcoins", dato("10.000", "Bitcoins, en 2010", "bitcoin")),
        ("por dos pizzas. Entonces valían unos 41 dólares.", dato("41 $", "Por dos pizzas", "bitcoin")),
    ], [   # nyse.com/bell/history
        ("Una curiosidad: la campana de Wall Street no siempre fue una campana.", imagen("calle")),
        ("Hasta 1903, la bolsa de Nueva York usaba un gong chino.", dato("1903", "Adiós al gong", "eeuu")),
    ], [   # tradinghours.com/exchanges/jpx/trading-hours
        ("Una curiosidad: la bolsa de Tokio para una hora para comer.", dato("1 hora", "Para comer", "asia")),
        ("Cierra a las 11:30 y vuelve a las 12:30.", lista(("Cierra", "11:30"), ("Vuelve", "12:30"), fondo="asia")),
    ], [   # en.wikipedia.org/wiki/Tulip_mania
        ("Una curiosidad: en 1637, en Holanda, algunos bulbos de tulipán", imagen("amsterdam", cifra="1637")),
        ("costaban 10 veces lo que un artesano ganaba en un año. En febrero, el precio se hundió.", dato("x10", "Un año de sueldo", "velas")),
    ], [   # history.com/articles/where-did-the-dollar-sign-come-from
        ("Una curiosidad: el símbolo del dólar vendría de una moneda española.", imagen("divisas")),
        ("La teoría más aceptada es que nació al escribir juntas la P y la S de pesos.", lista(("P + S", "Pesos"), ("= $", "Dólar"), fondo="divisas")),
    ], [   # history.com/articles/new-york-stock-exchange-origin-buttonwood-agreement-tree
        ("Una curiosidad: la bolsa de Nueva York nació, según la tradición, debajo de un árbol.", imagen("calle")),
        ("Fue en 1792, con un acuerdo entre 24 corredores.", dato("24", "Corredores, en 1792", "eeuu")),
    ],
]


def pildora_de(hoy: date):
    """La que toca: una por cada reel de martes a sábado."""
    dias = (hoy - INICIO).days
    return PILDORAS[(dias // 7 * 5 + min(dias % 7, 4)) % len(PILDORAS)]
