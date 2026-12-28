"""Vídeos que explican un término de bolsa: salen los domingos y los lunes, en este orden (ver curiosidades.py).

`pregunta` se contesta con una palabra: sale en pantalla hacia el segundo 5, cierra el vídeo y es el primer comentario.
Los primeros 7 segundos deciden: se empieza por una historia o un dato que choque, y el término viene después
de un ejemplo. La segunda escena entra hacia el segundo 3 y cambia de fondo: con la misma imagen 6 segundos, la gente se va.
El toro que explica sale solo en las escenas sin fondo propio (las "velas"), nunca en dos seguidas: entre una y otra se
enseña una imagen de lo que se está contando (petición de César). Si una frase nombra varias cosas, se parte en varias.
La primera imagen es una figura que se reconozca al instante y cuente la historia (toro, ajedrez, reloj...), no un fondo genérico.
Textos escritos y revisados a mano. Los ejemplos con "Imagina" son inventados. Para añadir un vídeo, ponerlo al final de
TERMINOS. Cuando se acaban, vuelven a empezar.
"""


def imagen(fondo, titulo="", clave="", cifra="", signo=0):
    """Se ve la escena 3D entera; el texto, si lo hay, va arriba."""
    return {"tipo": "imagen", "fondo": fondo, "titulo": titulo, "clave": clave, "cifra": cifra.replace(" ", "\u00a0"), "signo": signo}


def curva(valores, texto="", pie="", fondo="velas"):
    """Gráfico de ejemplo. Verde si acaba más alto de lo que empieza."""
    return {"tipo": "curva", "fondo": fondo, "texto": texto, "pie": pie,
            "m": {"ultimos_7d": valores, "variacion_pct": 1 if valores[-1] >= valores[0] else -1}}


def lista(*filas, fondo="velas"):
    """Filas (texto, valor) que van entrando de una en una. Las que empiezan por '=' se resaltan."""
    return {"tipo": "lista", "fondo": fondo, "filas": filas}


def dato(cifra, pie="", fondo="velas"):
    return {"tipo": "cifra", "cifra": cifra.replace(" ", "\u00a0"), "pie": pie, "fondo": fondo}   # en una sola línea


def libre(fondo="velas"):
    return {"tipo": "libre", "fondo": fondo}


SUBE, BAJA = [10, 11, 10.6, 12.2, 12, 13.6, 13.2, 15], [15, 14.2, 14.6, 13, 13.3, 11.6, 12, 10]

def cierre(pregunta):
    """Final de todos los vídeos: la pregunta, dicha y en pantalla."""
    return [(pregunta, libre()), ("Te leo en comentarios.", {"tipo": "fin", "fondo": "velas", "titulo": pregunta, "clave": "-"})]


TERMINOS = [
    {
        "titulo": "¿Toros y osos en la bolsa?", "clave": "osos", "fondo": "toro",
        "pregunta": "¿Tú qué eres, toro u oso?",
        "partes": [
            ("¿Por qué en bolsa se habla de toros y osos?", imagen("toro", "¿Por qué hay toros y osos en la bolsa?", "toros")),
            ("Cuando el mercado sube, se dice que es alcista.", curva(SUBE, "Alcista", "El mercado sube")),
            ("Su símbolo es el toro, que embiste de abajo hacia arriba.", imagen("toro", signo=1)),
            ("Cuando baja, es bajista.", curva(BAJA, "Bajista", "El mercado baja", fondo="montana")),
            ("Y su símbolo es el oso, que da el zarpazo de arriba hacia abajo.", imagen("oso", signo=-1)),
            ("Es la explicación más popular, aunque su origen exacto no está claro.", imagen("oso")),
            ("¿Y cuándo se usa cada palabra? La regla más común es la del 20%.", dato("20%", "La regla más común")),
            ("Si un índice sube un 20% desde su último mínimo, es un mercado alcista.", curva([12, 10, 10.7, 10.5, 11.3, 11.1, 12.2], "+20%", "Desde el mínimo", fondo="cohete")),
            ("Si cae un 20% desde su último máximo, es un mercado bajista.", curva([14, 15, 14.1, 14.4, 13.1, 13.3, 12], "-20%", "Desde el máximo", fondo="montana")),
            ("Quédate con esto: toro, sube. Oso, baja.", lista(("Toro", "▲ Sube"), ("Oso", "▼ Baja"), fondo="calle"))],
        "resumen": "Alcista es que sube; bajista, que baja. Te contamos de dónde vienen el toro y el oso, y cuándo se usa cada palabra.",
        "historias": [
            ("Alcista o bajista", "Alcista: el mercado sube. Su símbolo es el toro. Bajista: el mercado baja. Su símbolo es el oso.", "toro"),
            ("La regla del 20%", "Se suele hablar de mercado bajista cuando un índice cae un 20% desde su último máximo.", "oso")],
    }, {
        "titulo": "¿Una acción cara o barata?", "clave": "barata", "fondo": "divisas",
        "pregunta": "¿Conocías el PER, sí o no?",
        "partes": [
            ("¿Una acción de 10 euros es más barata que una de 100?", imagen("divisas", "¿Qué acción es más barata?", "barata")),
            ("No tiene por qué. Depende de cuánto gana la empresa.", dato("Depende", "De lo que gana la empresa", "divisas")),
            ("Para compararlo se usa el PER,", dato("PER", "Precio entre beneficio")),
            ("que es el precio de la acción dividido entre el beneficio por acción.", lista(("Precio", ""), ("÷ Beneficio", ""), ("= PER", ""), fondo="balanza")),
            ("Imagina una acción que cuesta 100 euros y gana 10 al año. Su PER es 10.", lista(("Precio", "100 €"), ("Beneficio", "10 €"), ("= PER", "10"))),
            ("Otra cuesta 10 euros, pero gana 50 céntimos. Su PER es 20.", lista(("Precio", "10 €"), ("Beneficio", "0,50 €"), ("= PER", "20"), fondo="hucha")),
            ("Cuesta menos, pero pagas el doble por cada euro de beneficio.", dato("x2", "Por el mismo beneficio")),
            ("Ojo: un PER alto también puede significar que se espera que la empresa crezca mucho.", curva(SUBE, "PER alto", "¿Cara o con futuro?", fondo="cohete")),
            ("Por eso se compara entre empresas parecidas.", imagen("doce"))],
        "resumen": "El precio solo no dice si una acción es cara. Para compararlo se usa el PER: el precio entre el beneficio por acción.",
        "historias": [
            ("¿Qué es el PER?", "El precio de una acción dividido entre lo que gana la empresa por cada acción. Sirve para comparar empresas parecidas.", "divisas"),
            ("Un ejemplo", "Una acción de 100 € que gana 10 € tiene un PER de 10. Una de 10 € que gana 0,50 € tiene un PER de 20.", "velas")],
    }, {
        "titulo": "Un millón contra los expertos", "clave": "expertos", "fondo": "ajedrez",
        "pregunta": "¿Qué prefieres, acciones o ETF?",
        "partes": [
            # longnow.org/ideas/warren-buffett-wins-million-dollar-long-bet
            ("Warren Buffett se jugó un millón de dólares contra los expertos.", imagen("ajedrez", "Retó a los expertos", "expertos")),
            ("Dijo que comprar un poco de todo ganaría a sus fondos en 10 años.", dato("10 años", "Duró la apuesta")),
            ("Y ganó. Un 7,1% al año, contra un 2,2%.", lista(("= Un poco de todo", "7,1%"), ("Los expertos", "2,2%"), fondo="trofeo")),
            ("Hoy eso lo puede hacer cualquiera con un ETF,", dato("ETF", "Fondo cotizado")),
            ("un fondo que se compra y se vende en bolsa, como una acción.", dato("ETF", "Se compra y vende en bolsa", "cesta")),
            ("Muchos copian un índice. Por ejemplo, el S&P 500,", dato("500", "Empresas, aproximadamente", "calle")),
            ("que reúne a unas 500 grandes empresas de Estados Unidos.", imagen("doce")),
            ("Así, con una sola compra tienes un trocito de cada una.", imagen("cesta", cifra="1 compra")),
            ("Si el índice sube, el ETF sube más o menos lo mismo.", curva(SUBE, "Sube", "Índice y ETF")),
            ("Y si baja, también baja.", curva(BAJA, "Baja", "Índice y ETF", fondo="montana")),
            ("Además, cobra una comisión cada año, normalmente pequeña.", dato("Comisión", "Cada año", "maletin"))],
        "resumen": "Un ETF es un fondo que se compra y se vende en bolsa como una acción. Muchos copian un índice, como el S&P 500.",
        "historias": [
            ("¿Qué es un ETF?", "Un fondo que se compra y se vende en bolsa como una acción. Muchos copian un índice entero.", "doce"),
            ("Sube y baja con él", "Si el índice que copia sube, el ETF sube más o menos lo mismo. Y si baja, también.", "velas")],
    }, {
        "titulo": "Les pagaron con especias", "clave": "especias", "fondo": "barco",
        "pregunta": "¿Qué prefieres, dividendo o crecimiento?",
        "partes": [
            # euronews.com/2025/04/13/how-a-dutch-trading-company-started-the-worlds-first-stock-exchange
            ("La primera gran empresa de la bolsa pagó a sus dueños con especias.", imagen("barco", "Pagó a sus dueños con especias", "especias")),
            ("Fue en 1609. Le sobraba tanta que la repartió en lugar de dinero.", imagen("amsterdam", cifra="1609")),
            ("Aquel pago se llama dividendo, y hoy se cobra en dinero.", dato("Dividendo", "Parte del beneficio")),
            ("Cuando una empresa gana dinero, puede guardarlo para crecer o repartir una parte entre sus accionistas.", imagen("doce")),
            ("Imagina que tienes 100 acciones y cada una paga 50 céntimos. Cobras 50 euros.", lista(("Acciones", "100"), ("Cada una paga", "0,50 €"), ("= Cobras", "50 €"), fondo="hucha")),
            ("Si cada acción vale 10 euros, eso es un 5% al año.", dato("5%", "Rentabilidad por dividendo")),
            ("Pero no es dinero gratis. Al repartirlo, el precio de la acción suele bajar más o menos lo mismo.", curva([13, 13.4, 13.2, 13.6, 12.6, 12.7, 12.5], "- 0,50 €", "Al repartir el dividendo", fondo="montana")),
            ("Y la empresa puede reducirlo o quitarlo.", dato("Ojo", "Puede bajar o desaparecer", "maletin"))],
        "resumen": "El dividendo es la parte del beneficio que una empresa reparte entre sus accionistas. No es dinero gratis, y puede cambiar.",
        "historias": [
            ("¿Qué es un dividendo?", "La parte del beneficio que una empresa reparte entre quienes tienen sus acciones.", "divisas"),
            ("No es dinero gratis", "Al repartirlo, el precio de la acción suele bajar más o menos lo mismo.", "velas")],
    }, {
        "titulo": "El truco del IBEX", "clave": "truco", "fondo": "cabra",
        "pregunta": "¿Tú qué miras, el IBEX o Wall Street?",
        "partes": [
            ("El IBEX puede subir aunque la mayoría de sus empresas baje.", imagen("cabra", "El truco del IBEX", "truco")),
            ("Imagina una grande que sube, y dos pequeñas que bajan.", lista(("Grande", "▲ Sube"), ("Pequeña", "▼ Baja"), ("Pequeña", "▼ Baja"))),
            ("Como la grande pesa más, el grupo sube.", imagen("cabra", signo=1)),
            ("El IBEX 35 es un índice: un grupo de 35 grandes empresas de la bolsa española.", dato("35", "Empresas", "alcala")),
            ("En lugar de mirar una por una, miras cómo va el grupo.", curva(SUBE, "+1%", "El grupo entero")),
            ("Pero no todas cuentan igual: las más grandes mueven más el índice.", imagen("doce")),
            ("Cada país tiene los suyos: el DAX en Alemania,", imagen("brandeburgo", cifra="DAX")),
            ("el Nikkei en Japón,", imagen("fuji", cifra="Nikkei")),
            ("y el S&P 500 en Estados Unidos.", dato("S&P 500", "", "calle"))],
        "resumen": "Un índice resume en un número cómo va un grupo de empresas. El IBEX 35 reúne a 35 grandes de la bolsa española.",
        "historias": [
            ("¿Qué es un índice?", "Un número que resume cómo va un grupo de empresas. El IBEX 35 reúne a 35 de la bolsa española.", "alcala"),
            ("No todas pesan igual", "Las empresas más grandes mueven más el índice. Puede subir aunque la mayoría baje.", "velas")],
    }, {
        "titulo": "El día que más miedo hubo en bolsa", "clave": "miedo", "fondo": "oso",
        "pregunta": "¿Te da miedo la bolsa, sí o no?",
        "partes": [
            # cnbc.com/2020/03/16/wall-streets-fear-gauge-hits-highest-level-ever.html
            ("Wall Street tiene un termómetro del miedo, y este fue su peor día.", imagen("oso", "El día con más miedo en Wall Street", "miedo")),
            ("El 16 de marzo de 2020, por la pandemia, la bolsa cayó un 12%.", dato("-12%", "16 de marzo de 2020", "calle")),
            ("Y el índice del miedo cerró en su récord: casi 83.", dato("82,69", "Récord al cierre", "termometro")),
            ("Se llama VIX, y mide cuánta volatilidad se espera en Estados Unidos.", dato("VIX", "El índice del miedo")),
            ("Volatilidad es cuánto se mueve un precio, hacia arriba o hacia abajo.", curva([11, 14, 10, 15, 9.5, 14.5, 11.5], "Volátil", "Grandes saltos", fondo="montana")),
            ("Una acción tranquila se mueve poco.", curva([11, 11.6, 11.4, 12, 11.9, 12.4, 12.6], "Tranquila", "Se mueve poco a poco", fondo="barco")),
            ("Como referencia, con el VIX por debajo de 20 se suele hablar de calma,", dato("< 20", "Calma")),
            ("y por encima de 30, de mucha tensión.", dato("> 30", "Mucha tensión", "termometro")),
            ("Ojo: volátil no significa que vaya a bajar. Significa que se mueve mucho.", dato("Volátil", "No significa que baje", "montana"))],
        "resumen": "El VIX mide cuánta volatilidad se espera en la bolsa de Estados Unidos. Volátil no es que baje: es que se mueve mucho.",
        "historias": [
            ("¿Qué es el VIX?", "El llamado índice del miedo. Mide cuánta volatilidad se espera en la bolsa de Estados Unidos.", "oso"),
            ("¿Y la volatilidad?", "Es cuánto se mueve un precio, hacia arriba o hacia abajo. Volátil no significa que vaya a bajar.", "velas")],
    }, {
        "titulo": "El plan de 200 años de Franklin", "clave": "200", "fondo": "reloj",
        "pregunta": "¿Tú ahorras o inviertes?",
        "partes": [
            # mentalfloss.com/article/627475
            ("Benjamin Franklin dejó dinero a dos ciudades, con un plan a 200 años.", imagen("reloj", "El plan de 200 años de Franklin", "200")),
            ("Eran 2.000 libras. Al final, había más de 6 millones de dólares.", lista(("1790", "2.000 libras"), ("= 200 años después", "6,5 M $"), fondo="maletin")),
            ("El truco es el tiempo, y se calcula con la regla del 72.", dato("72", "La regla")),
            ("Divide 72 entre el porcentaje que ganas cada año.", lista(("72", ""), ("÷ % anual", ""), ("= Años", ""), fondo="reloj")),
            ("Con un 6% anual, son unos 12 años.", lista(("72 ÷ 6%", ""), ("= Unos 12 años", ""), fondo="hucha")),
            ("Con un 3%, unos 24.", lista(("72 ÷ 3%", ""), ("= Unos 24 años", ""))),
            ("Es gracias al interés compuesto: lo que ganas un año también genera ganancias al siguiente.", curva([10, 10.6, 11.3, 12.2, 13.4, 15, 17.2, 20], "x2", "Interés compuesto", fondo="cohete")),
            ("100 euros al 6% son 106 el primer año, y algo más de 112 el segundo.", lista(("Hoy", "100 €"), ("Año 1", "106 €"), ("Año 2", "112,36 €"), fondo="hucha")),
            ("Eso sí: en bolsa la rentabilidad no está garantizada, y hay años de pérdidas.", dato("Ojo", "No está garantizado", "montana"))],
        "resumen": "Divide 72 entre el porcentaje anual y sabrás, más o menos, en cuántos años se duplica el dinero. Es el interés compuesto.",
        "historias": [
            ("La regla del 72", "Divide 72 entre el porcentaje que ganas al año. El resultado son los años que tarda en duplicarse, más o menos.", "oro"),
            ("Interés compuesto", "Lo que ganas un año también genera ganancias al siguiente. En bolsa, la rentabilidad no está garantizada.", "velas")],
    }, {
        "titulo": "Apostaron contra Volkswagen", "clave": "Volkswagen", "fondo": "coche",
        "pregunta": "¿Te atreverías, sí o no?",
        "partes": [
            # corpgov.law.harvard.edu/2021/09/15 (Volkswagen short squeeze)
            ("En 2008, Volkswagen fue por un momento la empresa más valiosa del mundo.", imagen("coche", "Apostaron contra Volkswagen", "Volkswagen")),
            ("¿Vendía más coches? No. Muchos habían apostado a que bajaría, y les salió mal.", imagen("oso")),
            ("Eso es ponerse corto,", dato("Corto", "Apostar a la baja")),
            ("y funciona al revés: primero vendes y después compras.", lista(("1. Vendes", ""), ("2. Compras", ""), fondo="calle")),
            ("Imagina que te prestan una acción y la vendes por 100 euros.", dato("100 €", "La vendes prestada")),
            ("Si baja a 80, la compras, la devuelves y ganas 20.", lista(("Vendes", "100 €"), ("Compras", "80 €"), ("= Ganas", "20 €"), fondo="maletin")),
            ("Pero si sube a 150, pierdes 50.", lista(("Vendes", "100 €"), ("Compras", "150 €"), ("= Pierdes", "50 €"), fondo="ratonera")),
            ("Y como un precio puede subir sin límite, la pérdida tampoco lo tiene.", curva([10, 10.6, 11.3, 12.2, 13.4, 15, 17.2, 20], "¿Hasta dónde?", "Sin techo", fondo="cohete")),
            ("Con Volkswagen tuvieron que comprar todos a la vez, y el precio se disparó.", imagen("coche", signo=1))],
        "resumen": "Ponerse corto es vender una acción prestada para comprarla después. Se gana si baja, pero la pérdida no tiene límite.",
        "historias": [
            ("¿Qué es ponerse corto?", "Vender una acción prestada para comprarla después. Se gana si el precio baja.", "oso"),
            ("El riesgo", "Si el precio sube, se pierde. Y como puede subir sin límite, la pérdida tampoco lo tiene.", "velas")],
    }, {
        "titulo": "Una acción al precio de una casa", "clave": "casa", "fondo": "balanza",
        "pregunta": "¿Cuál vale más, Apple o Nvidia?",
        "partes": [
            # ebc.com/forex/most-expensive-stock-brka-2026 (743.510 dólares en junio de 2026)
            ("Una sola acción de esta empresa cuesta más que muchas casas.", imagen("balanza", "Cuesta más que una casa", "casa")),
            ("Es Berkshire Hathaway, la de Warren Buffett: unos 700.000 dólares.", dato("700.000 $", "Una sola acción", "calle")),
            ("Pero no es la empresa que más vale del mundo. Para saberlo, multiplicas", dato("¿Cuánto vale?", "La empresa entera")),
            ("el precio de la acción por el número de acciones.", lista(("Precio", ""), ("x Acciones", ""), ("= Valor en bolsa", ""), fondo="balanza")),
            ("Se llama capitalización.", imagen("calle")),
            ("Imagina una empresa con 1 millón de acciones a 50 euros. Vale 50 millones.", lista(("Acciones", "1 millón"), ("Precio", "50 €"), ("= Vale", "50 millones €"))),
            ("Por eso una acción de pocos euros puede ser de una empresa enorme.", imagen("doce")),
            ("Y cuidado con el inglés: su «billion» son mil millones.", lista(("Billion", "9 ceros"), fondo="maletin")),
            ("Nuestro billón es mil veces más: un millón de millones.", lista(("Billion", "9 ceros"), ("Billón", "12 ceros"), fondo="oro"))],
        "resumen": "La capitalización es lo que vale una empresa en bolsa: el precio de la acción por el número de acciones.",
        "historias": [
            ("¿Qué es la capitalización?", "Lo que vale una empresa en bolsa: el precio de la acción por el número de acciones.", "calle"),
            ("Billion no es billón", "En inglés, «billion» son mil millones. Un billón en español es un millón de millones.", "divisas")],
    }, {
        "titulo": "La trampa del 50%", "clave": "trampa", "fondo": "ratonera",
        "pregunta": "¿Vendes o aguantas?",
        "partes": [
            ("Si tu dinero cae un 50%, subir un 50% no lo recupera.", imagen("ratonera", "Cae un 50%, sube un 50% y pierdes", "pierdes")),
            ("Tenías 100 euros. Te quedan 50.", lista(("Tenías", "100 €"), ("Cae un 50%", "50 €"), fondo="hucha")),
            ("Y con la subida, 75.", lista(("Sube un 50%", "75 €"))),
            ("Para volver a 100, tiene que subir un 100%.", dato("+100%", "Para recuperarlo", "cohete")),
            ("Por eso en bolsa las caídas tienen nombre. Un 10% desde el máximo es una corrección.", curva([14.2, 15, 14.6, 14.8, 14, 14.2, 13.5], "-10%", "Corrección")),
            ("Si la caída llega al 20%, ya se habla de mercado bajista.", curva([14, 15, 14.1, 14.4, 13.1, 13.3, 12], "-20%", "Mercado bajista", fondo="oso")),
            ("Imagina un índice en 10.000 puntos. En 9.000 es una corrección. En 8.000, un mercado bajista.", lista(("Máximo", "10.000"), ("Corrección", "9.000"), ("Bajista", "8.000"), fondo="montana"))],
        "resumen": "Una corrección es una caída del 10% desde el último máximo. A partir del 20% se habla de mercado bajista.",
        "historias": [
            ("¿Qué es una corrección?", "Una caída del 10% desde el último máximo. Si llega al 20%, se habla de mercado bajista.", "oso"),
            ("La trampa del 50%", "Si algo cae un 50%, tiene que subir un 100% para volver a donde estaba.", "ratonera")],
    }, {
        "titulo": "Nvidia costaba 10 veces menos", "clave": "Nvidia", "fondo": "chip",
        "pregunta": "¿Conocías el split, sí o no?",
        "partes": [
            # uk.finance.yahoo.com: 1.208,88 dólares el viernes 7-jun-2024; abre a 120,38 el lunes 10
            ("Un lunes, las acciones de Nvidia aparecieron costando 10 veces menos.", imagen("chip", "Nvidia, 10 veces más barata", "Nvidia")),
            ("Pasaron de unos 1.200 dólares a unos 120. Y nadie perdió dinero.", lista(("Viernes", "1.200 $"), ("Lunes", "120 $"), fondo="calle")),
            ("Fue un split, que significa dividir.", dato("SPLIT", "Dividir")),
            ("La empresa parte cada acción en varias más pequeñas.", dato("1 → 10", "La misma acción, en trozos", "pizza")),
            ("Si tenías 1 de 1.000 euros, pasas a tener 10 de 100.", lista(("Antes", "1 de 1.000 €"), ("Después", "10 de 100 €"))),
            ("Tienes lo mismo, pero en más trozos, como una pizza cortada en más porciones.", lista(("Antes", "1.000 €"), ("Después", "1.000 €"), fondo="pizza")),
            ("Se hace para que comprar una acción entera cueste menos.", imagen("hucha")),
            ("Nvidia dio 10 por cada una, en junio de 2024.", dato("10 x 1", "Nvidia, junio de 2024", "chip"))],
        "resumen": "Un split divide cada acción en varias más pequeñas. Tienes el mismo dinero, pero en más trozos.",
        "historias": [
            ("¿Qué es un split?", "La empresa parte cada acción en varias más pequeñas. Tienes el mismo dinero, en más trozos.", "chip"),
            ("Un ejemplo", "Si tenías 1 acción de 1.000 €, pasas a tener 10 de 100 €.", "velas")],
    }, {
        "titulo": "La criada que invirtió en 1602", "clave": "criada", "fondo": "barco",
        "pregunta": "¿Comprarías el primer día, sí o no?",
        "partes": [
            # euronews.com/2025/04/13/how-a-dutch-trading-company-started-the-worlds-first-stock-exchange
            ("En 1602, una criada compró acciones de la primera gran empresa de la bolsa.", imagen("barco", "La criada que invirtió en 1602", "criada")),
            ("Se llamaba Neeltgen Cornelis, y puso 100 florines.", imagen("amsterdam", cifra="1602")),
            ("La empresa buscaba dinero para sus barcos, y vendió una parte a quien quisiera.", imagen("barco")),
            ("Hoy eso se llama salir a bolsa.", imagen("calle")),
            ("La empresa o sus dueños reciben dinero, y llegan nuevos accionistas.", dato("Dinero", "A cambio de acciones", "maletin")),
            ("Antes de empezar se fija un precio. Después lo decide el mercado.", lista(("Antes", "Precio fijado"), ("Después", "El mercado"))),
            ("Por eso el primer día puede haber grandes subidas o bajadas.", curva([10, 14, 11, 15, 12.5, 13.5, 12], "Primer día", "Puede moverse mucho", fondo="montana")),
            ("A cambio, tiene que publicar sus cuentas con regularidad.", dato("Cuentas", "Públicas, con regularidad")),
            ("En las noticias lo verás como OPV, o IPO en inglés.", lista(("Español", "OPV"), ("Inglés", "IPO"), fondo="calle"))],
        "resumen": "Salir a bolsa es vender una parte de la empresa al público por primera vez. En las noticias lo verás como OPV o IPO.",
        "historias": [
            ("¿Qué es salir a bolsa?", "Vender una parte de la empresa al público por primera vez. También se llama OPV, o IPO en inglés.", "calle"),
            ("El primer día", "El precio inicial se fija antes. Después lo decide el mercado, y puede moverse mucho.", "velas")],
    },
]
