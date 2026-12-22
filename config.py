"""Configuración de @bolsaenunminuto: qué mercados y qué fuentes seguimos."""

# Símbolo de Yahoo Finance -> nombre que se muestra
MERCADOS = {
    "^GSPC": "S&P 500",
    "^IXIC": "Nasdaq",
    "^DJI": "Dow Jones",
    "^STOXX50E": "Euro Stoxx 50",
    "^IBEX": "IBEX 35",
    "^GDAXI": "DAX",
    "^N225": "Nikkei 225",
    "^HSI": "Hang Seng",
    "GC=F": "Oro",
    "BZ=F": "Petróleo Brent",
    "BTC-USD": "Bitcoin",
    "EURUSD=X": "Euro/Dólar",
}

# Índices de las historias de la tarde (sesión europea)
EUROPA = {
    "^IBEX": "IBEX 35",
    "^STOXX50E": "Euro Stoxx 50",
    "^GDAXI": "DAX",
    "^FCHI": "CAC 40",
    "^FTSE": "FTSE 100",
    "FTSEMIB.MI": "FTSE MIB",
}

# Fuentes RSS de noticias (se pueden añadir o quitar)
FEEDS = {
    "Expansión Mercados": "https://e00-expansion.uecdn.es/rss/mercados.xml",
    "Cinco Días Mercados": "https://feeds.elpais.com/mrss-s/pages/ep/site/cincodias.elpais.com/section/mercados/portada",
    "Investing.com España": "https://es.investing.com/rss/news.rss",
    "CNBC Markets": "https://www.cnbc.com/id/15839069/device/rss/rss.html",
    "Yahoo Finance": "https://finance.yahoo.com/news/rssindex",
}

NOTICIAS_POR_FUENTE = 8   # titulares que cogemos de cada fuente
HORAS_NOTICIAS = 24       # solo noticias de las últimas N horas
