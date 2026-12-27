"""Vídeos que explican un término de bolsa: salen los domingos y los lunes, en este orden (ver curiosidades.py).

`pregunta` se contesta con una palabra: sale en pantalla hacia el segundo 8, cierra el vídeo y es el primer comentario.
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
            ("Cuando baja, es bajista.", curva(BAJA, "Bajista", "El mercado baja")),
            ("Y su símbolo es el oso, que da el zarpazo de arriba hacia abajo.", imagen("oso", signo=-1)),
            ("Es la explicación más popular, aunque su origen exacto no está claro.", imagen("oso")),
            ("¿Y cuándo se usa cada palabra? La regla más común es la del 20%.", dato("20%", "La regla más común")),
            ("Si un índice sube un 20% desde su último mínimo, es un mercado alcista.", curva([12, 10, 10.7, 10.5, 11.3, 11.1, 12.2], "+20%", "Desde el mínimo")),
            ("Si cae un 20% desde su último máximo, es un mercado bajista.", curva([14, 15, 14.1, 14.4, 13.1, 13.3, 12], "-20%", "Desde el máximo")),
            ("Quédate con esto: toro, sube. Oso, baja.", lista(("Toro", "▲ Sube"), ("Oso", "▼ Baja")))],
        "resumen": "Alcista es que sube; bajista, que baja. Te contamos de dónde vienen el toro y el oso, y cuándo se usa cada palabra.",
        "historias": [
            ("Alcista o bajista", "Alcista: el mercado sube. Su símbolo es el toro. Bajista: el mercado baja. Su símbolo es el oso.", "toro"),
            ("La regla del 20%", "Se suele hablar de mercado bajista cuando un índice cae un 20% desde su último máximo.", "oso")],
    }, {
        "titulo": "¿Una acción cara o barata?", "clave": "barata", "fondo": "divisas",
        "pregunta": "¿Conocías el PER, sí o no?",
        "partes": [
            ("¿Una acción de 10 euros es más barata que una de 100?", imagen("divisas", "¿Qué acción es más barata?", "barata")),
            ("No tiene por qué. Depende de cuánto gana la empresa.", libre("divisas")),
            ("Para compararlo se usa el PER,", dato("PER", "Precio entre beneficio")),
            ("que es el precio de la acción dividido entre el beneficio por acción.", lista(("Precio", ""), ("÷ Beneficio", ""), ("= PER", ""))),
            ("Imagina una acción que cuesta 100 euros y gana 10 al año. Su PER es 10.", lista(("Precio", "100 €"), ("Beneficio", "10 €"), ("= PER", "10"))),
            ("Otra cuesta 10 euros, pero gana 50 céntimos. Su PER es 20.", lista(("Precio", "10 €"), ("Beneficio", "0,50 €"), ("= PER", "20"))),
            ("Cuesta menos, pero pagas el doble por cada euro de beneficio.", dato("x2", "Por el mismo beneficio")),
            ("Ojo: un PER alto también puede significar que se espera que la empresa crezca mucho.", curva(SUBE, "PER alto", "¿Cara o con futuro?")),
            ("Por eso se compara entre empresas parecidas.", imagen("doce"))],
        "resumen": "El precio solo no dice si una acción es cara. Para compararlo se usa el PER: el precio entre el beneficio por acción.",
        "historias": [
            ("¿Qué es el PER?", "El precio de una acción dividido entre lo que gana la empresa por cada acción. Sirve para comparar empresas parecidas.", "divisas"),
            ("Un ejemplo", "Una acción de 100 € que gana 10 € tiene un PER de 10. Una de 10 € que gana 0,50 € tiene un PER de 20.", "velas")],
    }, {
        "titulo": "¿Comprar toda la bolsa?", "clave": "toda", "fondo": "doce",
        "pregunta": "¿Qué prefieres, acciones o ETF?",
        "partes": [
            ("¿Se pueden comprar cientos de empresas de una sola vez?", imagen("doce", "¿Cientos de empresas de una vez?", "cientos")),
            ("Sí, con un ETF.", dato("ETF", "Fondo cotizado")),
            ("Es un fondo que se compra y se vende en bolsa, como una acción.", libre("eeuu")),
            ("Muchos copian un índice. Por ejemplo, el S&P 500,", dato("500", "Empresas, aproximadamente", "eeuu")),
            ("que reúne a unas 500 grandes empresas de Estados Unidos.", imagen("doce")),
            ("Así, con una sola compra tienes un trocito de cada una.", imagen("doce", cifra="1 compra")),
            ("Si el índice sube, el ETF sube más o menos lo mismo.", curva(SUBE, "Sube", "Índice y ETF")),
            ("Y si baja, también baja.", curva(BAJA, "Baja", "Índice y ETF")),
            ("Además, cobra una comisión cada año, normalmente pequeña.", libre("divisas"))],
        "resumen": "Un ETF es un fondo que se compra y se vende en bolsa como una acción. Muchos copian un índice, como el S&P 500.",
        "historias": [
            ("¿Qué es un ETF?", "Un fondo que se compra y se vende en bolsa como una acción. Muchos copian un índice entero.", "doce"),
            ("Sube y baja con él", "Si el índice que copia sube, el ETF sube más o menos lo mismo. Y si baja, también.", "velas")],
    }, {
        "titulo": "¿Cobrar por tener acciones?", "clave": "cobrar", "fondo": "divisas",
        "pregunta": "¿Qué prefieres, dividendo o crecimiento?",
        "partes": [
            ("¿Te pueden pagar solo por tener una acción?", imagen("divisas", "¿Te pagan por tener una acción?", "pagan")),
            ("Sí. Se llama dividendo.", dato("Dividendo", "Parte del beneficio", "divisas")),
            ("Cuando una empresa gana dinero, puede guardarlo para crecer o repartir una parte entre sus accionistas.", imagen("doce")),
            ("Imagina que tienes 100 acciones y cada una paga 50 céntimos. Cobras 50 euros.", lista(("Acciones", "100"), ("Cada una paga", "0,50 €"), ("= Cobras", "50 €"))),
            ("Si cada acción vale 10 euros, eso es un 5% al año.", dato("5%", "Rentabilidad por dividendo")),
            ("Pero no es dinero gratis. Al repartirlo, el precio de la acción suele bajar más o menos lo mismo.", curva([13, 13.4, 13.2, 13.6, 12.6, 12.7, 12.5], "- 0,50 €", "Al repartir el dividendo")),
            ("Y la empresa puede reducirlo o quitarlo.", libre("velas"))],
        "resumen": "El dividendo es la parte del beneficio que una empresa reparte entre sus accionistas. No es dinero gratis, y puede cambiar.",
        "historias": [
            ("¿Qué es un dividendo?", "La parte del beneficio que una empresa reparte entre quienes tienen sus acciones.", "divisas"),
            ("No es dinero gratis", "Al repartirlo, el precio de la acción suele bajar más o menos lo mismo.", "velas")],
    }, {
        "titulo": "¿Qué es el IBEX 35?", "clave": "IBEX", "fondo": "europa",
        "pregunta": "¿Tú qué miras, el IBEX o Wall Street?",
        "partes": [
            ("¿Qué significa que el IBEX suba un 1%?", imagen("europa", "¿Qué es que el IBEX suba un 1%?", "IBEX")),
            ("El IBEX 35 es un índice:", dato("35", "Empresas", "europa")),
            ("un grupo con 35 grandes empresas de la bolsa española.", imagen("doce")),
            ("En lugar de mirar una por una, miras cómo va el grupo.", curva(SUBE, "+1%", "El grupo entero")),
            ("Pero no todas cuentan igual: las más grandes mueven más el índice.", lista(("Grande", "Pesa más"), ("Pequeña", "Pesa menos"))),
            ("Por eso el IBEX puede subir aunque la mayoría de sus empresas baje.", libre("europa")),
            ("Cada país tiene los suyos: el DAX en Alemania, el Nikkei en Japón, y el S&P 500 en Estados Unidos.", lista(("Alemania", "DAX"), ("Japón", "Nikkei"), ("EE. UU.", "S&P 500"), fondo="asia"))],
        "resumen": "Un índice resume en un número cómo va un grupo de empresas. El IBEX 35 reúne a 35 grandes de la bolsa española.",
        "historias": [
            ("¿Qué es un índice?", "Un número que resume cómo va un grupo de empresas. El IBEX 35 reúne a 35 de la bolsa española.", "europa"),
            ("No todas pesan igual", "Las empresas más grandes mueven más el índice. Puede subir aunque la mayoría baje.", "velas")],
    }, {
        "titulo": "El índice del miedo", "clave": "miedo", "fondo": "oso",
        "pregunta": "¿Te da miedo la bolsa, sí o no?",
        "partes": [
            ("La bolsa tiene un índice del miedo.", imagen("oso", "La bolsa tiene un índice del miedo", "miedo")),
            ("Se llama VIX,", dato("VIX", "El índice del miedo", "eeuu")),
            ("y mide cuánta volatilidad se espera en la bolsa de Estados Unidos.", libre("eeuu")),
            ("Volatilidad es cuánto se mueve un precio, hacia arriba o hacia abajo.", curva([11, 14, 10, 15, 9.5, 14.5, 11.5], "Volátil", "Grandes saltos")),
            ("Una acción tranquila se mueve poco.", curva([11, 11.6, 11.4, 12, 11.9, 12.4, 12.6], "Tranquila", "Se mueve poco a poco")),
            ("Como referencia, con el VIX por debajo de 20 se suele hablar de calma,", dato("< 20", "Calma")),
            ("y por encima de 30, de mucha tensión.", dato("> 30", "Mucha tensión")),
            ("Ojo: volátil no significa que vaya a bajar. Significa que se mueve mucho.", libre("velas"))],
        "resumen": "El VIX mide cuánta volatilidad se espera en la bolsa de Estados Unidos. Volátil no es que baje: es que se mueve mucho.",
        "historias": [
            ("¿Qué es el VIX?", "El llamado índice del miedo. Mide cuánta volatilidad se espera en la bolsa de Estados Unidos.", "oso"),
            ("¿Y la volatilidad?", "Es cuánto se mueve un precio, hacia arriba o hacia abajo. Volátil no significa que vaya a bajar.", "velas")],
    }, {
        "titulo": "La regla del 72", "clave": "72", "fondo": "oro",
        "pregunta": "¿Tú ahorras o inviertes?",
        "partes": [
            ("¿Cuánto tarda en duplicarse el dinero?", imagen("oro", "¿Cuánto tarda en duplicarse el dinero?", "duplicarse")),
            ("Hay un truco para calcularlo: la regla del 72.", dato("72", "La regla", "oro")),
            ("Divide 72 entre el porcentaje que ganas cada año.", lista(("72", ""), ("÷ % anual", ""), ("= Años", ""), fondo="oro")),
            ("Con un 6% anual, son unos 12 años.", lista(("72 ÷ 6%", ""), ("= Unos 12 años", ""), fondo="oro")),
            ("Con un 3%, unos 24.", lista(("72 ÷ 3%", ""), ("= Unos 24 años", ""), fondo="oro")),
            ("Es gracias al interés compuesto: lo que ganas un año también genera ganancias al siguiente.", curva([10, 10.6, 11.3, 12.2, 13.4, 15, 17.2, 20], "x2", "Interés compuesto")),
            ("100 euros al 6% son 106 el primer año, y algo más de 112 el segundo.", lista(("Hoy", "100 €"), ("Año 1", "106 €"), ("Año 2", "112,36 €"))),
            ("Eso sí: en bolsa la rentabilidad no está garantizada, y hay años de pérdidas.", libre("velas"))],
        "resumen": "Divide 72 entre el porcentaje anual y sabrás, más o menos, en cuántos años se duplica el dinero. Es el interés compuesto.",
        "historias": [
            ("La regla del 72", "Divide 72 entre el porcentaje que ganas al año. El resultado son los años que tarda en duplicarse, más o menos.", "oro"),
            ("Interés compuesto", "Lo que ganas un año también genera ganancias al siguiente. En bolsa, la rentabilidad no está garantizada.", "velas")],
    }, {
        "titulo": "¿Ganar cuando la bolsa cae?", "clave": "cae", "fondo": "oso",
        "pregunta": "¿Te atreverías, sí o no?",
        "partes": [
            ("¿Se puede ganar dinero cuando una acción baja?", imagen("oso", "¿Ganar dinero cuando una acción baja?", "baja")),
            ("Sí. Se llama ponerse corto,", dato("Corto", "Apostar a la baja")),
            ("y funciona al revés: primero vendes y después compras.", lista(("1. Vendes", ""), ("2. Compras", ""))),
            ("Imagina que te prestan una acción y la vendes por 100 euros.", dato("100 €", "La vendes prestada")),
            ("Si baja a 80, la compras, la devuelves y ganas 20.", lista(("Vendes", "100 €"), ("Compras", "80 €"), ("= Ganas", "20 €"))),
            ("Pero si sube a 150, pierdes 50.", lista(("Vendes", "100 €"), ("Compras", "150 €"), ("= Pierdes", "50 €"))),
            ("Y como un precio puede subir sin límite, la pérdida tampoco lo tiene.", curva([10, 10.6, 11.3, 12.2, 13.4, 15, 17.2, 20], "¿Hasta dónde?", "Sin techo")),
            ("Por eso es una de las operaciones con más riesgo.", imagen("oso"))],
        "resumen": "Ponerse corto es vender una acción prestada para comprarla después. Se gana si baja, pero la pérdida no tiene límite.",
        "historias": [
            ("¿Qué es ponerse corto?", "Vender una acción prestada para comprarla después. Se gana si el precio baja.", "oso"),
            ("El riesgo", "Si el precio sube, se pierde. Y como puede subir sin límite, la pérdida tampoco lo tiene.", "velas")],
    }, {
        "titulo": "¿Cuánto vale una empresa?", "clave": "vale", "fondo": "calle",
        "pregunta": "¿Cuál vale más, Apple o Nvidia?",
        "partes": [
            ("¿Cómo se sabe cuánto vale una empresa en bolsa?", imagen("oro", "¿Cuánto vale una empresa?", "vale")),
            ("Con una multiplicación:", libre("eeuu")),
            ("el precio de la acción por el número de acciones.", lista(("Precio", ""), ("x Acciones", ""), ("= Valor en bolsa", ""))),
            ("Se llama capitalización.", imagen("calle")),
            ("Imagina una empresa con 1 millón de acciones a 50 euros. Vale 50 millones.", lista(("Acciones", "1 millón"), ("Precio", "50 €"), ("= Vale", "50 millones €"))),
            ("Por eso una acción de pocos euros puede ser de una empresa enorme.", imagen("doce")),
            ("Y cuidado con el inglés: su «billion» son mil millones.", lista(("Billion", "9 ceros"), fondo="divisas")),
            ("Nuestro billón es mil veces más: un millón de millones.", lista(("Billion", "9 ceros"), ("Billón", "12 ceros"), fondo="divisas"))],
        "resumen": "La capitalización es lo que vale una empresa en bolsa: el precio de la acción por el número de acciones.",
        "historias": [
            ("¿Qué es la capitalización?", "Lo que vale una empresa en bolsa: el precio de la acción por el número de acciones.", "calle"),
            ("Billion no es billón", "En inglés, «billion» son mil millones. Un billón en español es un millón de millones.", "divisas")],
    }, {
        "titulo": "¿Bajada o corrección?", "clave": "corrección", "fondo": "oso",
        "pregunta": "¿Vendes o aguantas?",
        "partes": [
            ("¿Cuándo una bajada de la bolsa es una corrección?", imagen("oso", "¿Bajada o corrección?", "corrección")),
            ("Cuando cae un 10% desde su último máximo.", curva([14.2, 15, 14.6, 14.8, 14, 14.2, 13.5], "-10%", "Corrección")),
            ("Si la caída llega al 20%, ya se habla de mercado bajista.", curva([14, 15, 14.1, 14.4, 13.1, 13.3, 12], "-20%", "Mercado bajista")),
            ("Imagina un índice en 10.000 puntos. En 9.000 es una corrección. En 8.000, un mercado bajista.", lista(("Máximo", "10.000"), ("Corrección", "9.000"), ("Bajista", "8.000"))),
            ("Y una trampa con los porcentajes: si algo cae un 50%,", lista(("Tenías", "100 €"), ("Cae un 50%", "50 €"))),
            ("tiene que subir un 100% para volver a donde estaba.", lista(("Tenías", "100 €"), ("Cae un 50%", "50 €"), ("= Sube un 100%", "100 €")))],
        "resumen": "Una corrección es una caída del 10% desde el último máximo. A partir del 20% se habla de mercado bajista.",
        "historias": [
            ("¿Qué es una corrección?", "Una caída del 10% desde el último máximo. Si llega al 20%, se habla de mercado bajista.", "oso"),
            ("La trampa del 50%", "Si algo cae un 50%, tiene que subir un 100% para volver a donde estaba.", "velas")],
    }, {
        "titulo": "Vale 10 veces menos y nadie pierde", "clave": "nadie", "fondo": "oro",
        "pregunta": "¿Conocías el split, sí o no?",
        "partes": [
            ("¿Puede una acción valer 10 veces menos sin que nadie pierda?", imagen("oro", "¿10 veces menos y nadie pierde?", "nadie")),
            ("Sí. Se llama split, que significa dividir.", dato("SPLIT", "Dividir")),
            ("La empresa parte cada acción en varias más pequeñas.", libre("eeuu")),
            ("Si tenías 1 de 1.000 euros, pasas a tener 10 de 100.", lista(("Antes", "1 de 1.000 €"), ("Después", "10 de 100 €"))),
            ("Tienes lo mismo, pero en más trozos, como una pizza cortada en más porciones.", lista(("Antes", "1.000 €"), ("Después", "1.000 €"))),
            ("Se hace para que comprar una acción entera cueste menos.", imagen("calle")),
            # Nvidia: split 10 por 1, efectivo el 10-jun-2024
            ("Nvidia lo hizo en junio de 2024: 10 acciones por cada una.", dato("10 x 1", "Nvidia, junio de 2024", "eeuu"))],
        "resumen": "Un split divide cada acción en varias más pequeñas. Tienes el mismo dinero, pero en más trozos.",
        "historias": [
            ("¿Qué es un split?", "La empresa parte cada acción en varias más pequeñas. Tienes el mismo dinero, en más trozos.", "oro"),
            ("Un ejemplo", "Si tenías 1 acción de 1.000 €, pasas a tener 10 de 100 €.", "velas")],
    }, {
        "titulo": "¿Qué es salir a bolsa?", "clave": "salir", "fondo": "calle",
        "pregunta": "¿Comprarías el primer día, sí o no?",
        "partes": [
            ("¿Qué pasa cuando una empresa sale a bolsa?", imagen("doce", "¿Qué pasa al salir a bolsa?", "salir")),
            ("Que vende una parte de sí misma al público por primera vez.", imagen("doce")),
            ("La empresa o sus dueños reciben dinero, y llegan nuevos accionistas.", libre("divisas")),
            ("Antes de empezar se fija un precio. Después lo decide el mercado.", lista(("Antes", "Precio fijado"), ("Después", "Compra y venta"))),
            ("Por eso el primer día puede haber grandes subidas o bajadas.", curva([10, 14, 11, 15, 12.5, 13.5, 12], "Primer día", "Puede moverse mucho")),
            ("A cambio, tiene que publicar sus cuentas con regularidad.", libre("eeuu")),
            ("En las noticias lo verás como OPV, o IPO en inglés.", lista(("Español", "OPV"), ("Inglés", "IPO"))),
            # guinnessworldrecords.com/world-records/oldest-stock-exchange
            ("Ya se hacía en 1602, con la Compañía Holandesa de las Indias Orientales.", imagen("barco", cifra="1602"))],
        "resumen": "Salir a bolsa es vender una parte de la empresa al público por primera vez. En las noticias lo verás como OPV o IPO.",
        "historias": [
            ("¿Qué es salir a bolsa?", "Vender una parte de la empresa al público por primera vez. También se llama OPV, o IPO en inglés.", "calle"),
            ("El primer día", "El precio inicial se fija antes. Después lo decide el mercado, y puede moverse mucho.", "velas")],
    },
]
