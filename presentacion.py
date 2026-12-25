"""Reel de presentación de la cuenta, para fijar en el perfil: salida/presentacion/reel.mp4.

Usa como ejemplo las historias de un día ya generado: python presentacion.py 2026-12-22
"""
import sys
from pathlib import Path

from escena import crear_grupos
from reel import COLA, montar, voz_y_tiempos

# (frase que se dice, escena que se ve mientras tanto)
PARTES = [
    ("¿Quieres enterarte de la bolsa, pero no tienes tiempo?", {"tipo": "portada", "fondo": "velas"}),
    ("Esto es Bolsa en un minuto.", {"tipo": "libre", "fondo": "velas"}),
    ("De martes a sábado, a las ocho de la mañana,", {"tipo": "cifra", "cifra": "8:00", "pie": "De martes a sábado", "fondo": "europa"}),
    ("te resumimos lo que ha pasado en los mercados.", {"tipo": "libre", "fondo": "europa"}),
    ("Wall Street,", {"tipo": "libre", "fondo": "eeuu"}),
    ("Europa", {"tipo": "libre", "fondo": "europa"}),
    ("y Asia.", {"tipo": "libre", "fondo": "asia"}),
    ("El oro,", {"tipo": "libre", "fondo": "oro"}),
    ("el petróleo", {"tipo": "libre", "fondo": "petroleo"}),
    ("y Bitcoin.", {"tipo": "libre", "fondo": "bitcoin"}),
    ("Qué ha subido,", {"tipo": "signo", "signo": 1, "fondo": "velas"}),
    ("qué ha bajado,", {"tipo": "signo", "signo": -1, "fondo": "velas"}),
    ("y, sobre todo, por qué. Sin tecnicismos y sin humo.", {"tipo": "libre", "fondo": "velas"}),
    ("Y en historias, lo más destacado del día.", {"tipo": "muestras", "fondo": "eeuu"}),
    ("Un minuto con el café, y ya estás al día.", {"tipo": "cifra", "cifra": "1 MIN", "fondo": "asia"}),
    ("Síguenos, y te lo contamos.", {"tipo": "fin", "fondo": "velas", "titulo": "Síguenos", "clave": "-",
                                    "texto": "Y entiende la bolsa en un minuto", "cta": "@bolsaenunminuto"}),
]
TEXTO = " ".join(frase for frase, _ in PARTES)


def escenas_de(partes, palabras, total):
    """Pone a cada escena el inicio y el fin de la frase que la acompaña."""
    escenas, n = [], 0
    for frase, escena in partes:
        escenas.append({**escena, "ini": max(palabras[n]["ini"] - 0.1, 0) if n else 0.0})
        n += len(frase.split())
    for a, b in zip(escenas, escenas[1:] + [{"ini": total}]):
        a["fin"] = b["ini"]
    return escenas


def main():
    dia = sys.argv[1]
    carpeta = Path("salida") / "presentacion"
    voz, palabras = voz_y_tiempos(TEXTO, carpeta)
    total = round(palabras[-1]["fin"] + COLA, 2)
    escenas = escenas_de(PARTES, palabras, total)
    for a in escenas:
        if a["tipo"] == "muestras":
            a["imgs"] = [(Path("salida") / dia / f"historia_{i}.jpg").resolve().as_uri() for i in (2, 5, 1)]
    montar({"dur": total, "fecha": "@bolsaenunminuto", "etiqueta": "EMPIEZA AQUÍ",
            "titulo": "La bolsa en 1 minuto", "clave": "minuto",
            "escenas": escenas, "grupos": crear_grupos(palabras, escenas)}, voz, carpeta)


if __name__ == "__main__":
    main()
