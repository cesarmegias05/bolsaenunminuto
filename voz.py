"""Voz en off natural (Gemini TTS, gratis) y tiempo exacto de cada palabra para los subtítulos.

Orden: Gemini TTS con la voz elegida -> si no responde, edge-tts (la voz de siempre).
"""
import asyncio
import difflib
import os
import re
import subprocess
import time
import unicodedata
from pathlib import Path

VOZ_GEMINI = os.environ.get("VOZ_GEMINI") or "Charon"
MODELOS_TTS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-lite-tts"]
VOZ_EDGE = os.environ.get("VOZ_TTS") or "es-ES-AlvaroNeural"
MODELO_WHISPER = "small"

ESTILO = """Lee en voz alta la transcripción de abajo. No leas estas indicaciones.

# Personaje
Presentador de España de unos 30 años que cuenta la bolsa en Instagram, como quien se lo explica a un amigo.

# Indicaciones
- Español de España, acento peninsular neutro. "S&P 500" se dice "ese an pe quinientos".
- Ritmo ágil y conversado, sin pausas largas, entonación variada. Nada de locutor de anuncio ni de lectura plana.
- La primera frase engancha: con energía. Marca un poco las cifras importantes.
- La pregunta final, cercana y con curiosidad de verdad.

# Transcripción
"""


def _ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def _duracion(ruta):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(ruta)]))


def voz_gemini(texto, ruta, voz=VOZ_GEMINI):
    """Devuelve True si ha podido generar el audio con Gemini."""
    from google import genai
    from google.genai import types
    cliente = genai.Client()
    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voz))))
    for modelo in MODELOS_TTS:
        for intento in range(2):
            try:
                print(f"Voz: {modelo} / {voz} (intento {intento + 1})")
                r = cliente.models.generate_content(model=modelo, contents=ESTILO + texto, config=config)
                parte = r.candidates[0].content.parts[0].inline_data
                crudo = Path(ruta).with_suffix(".crudo")
                crudo.write_bytes(parte.data)
                hz = re.search(r"rate=(\d+)", parte.mime_type or "")
                entrada = [] if parte.data[:4] == b"RIFF" else ["-f", "s16le", "-ar", hz[1] if hz else "24000", "-ac", "1"]
                # recorta silencios largos y nivela el volumen
                _ffmpeg(*entrada, "-i", crudo, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:"
                        "stop_duration=0.45:stop_silence=0.3:stop_threshold=-45dB,loudnorm=I=-15:TP=-1.5:LRA=9",
                        "-ar", "44100", ruta)
                crudo.unlink()
                esperado = len(texto.split()) / 2.7
                if 0.5 * esperado < _duracion(ruta) < 1.9 * esperado:
                    return True
                print("  Duración rara, reintento")
            except Exception as e:  # cualquier fallo de la voz de Gemini se resuelve con el plan B
                print(f"  Gemini TTS: {str(e)[:300]}")
                if getattr(e, "code", None) in (400, 404, 429):
                    break
                time.sleep(15)
    return False


def voz_edge(texto, ruta):
    import edge_tts
    print(f"Voz: edge-tts / {VOZ_EDGE}")

    async def _generar():
        await edge_tts.Communicate(texto, VOZ_EDGE, rate="+8%").save(str(ruta))
    asyncio.run(_generar())


def _limpia(p):
    p = unicodedata.normalize("NFD", p.lower())
    return "".join(c for c in p if c.isalnum())


def alinear(palabras, oidas, total):
    """Casa las palabras del guion con las oídas [(texto, ini, fin)]; las que falten se reparten en el hueco."""
    tiempos = [None] * len(palabras)
    casa = difflib.SequenceMatcher(None, [_limpia(p) for p in palabras], [_limpia(o[0]) for o in oidas], autojunk=False)
    for a, b, n in casa.get_matching_blocks():
        for k in range(n):
            tiempos[a + k] = (oidas[b + k][1], oidas[b + k][2])
    i = 0
    while i < len(palabras):
        if tiempos[i]:
            i += 1
            continue
        j = i
        while j < len(palabras) and not tiempos[j]:
            j += 1
        ini = tiempos[i - 1][1] if i else 0.0
        fin = max(tiempos[j][0] if j < len(palabras) else total, ini + 0.05 * (j - i))
        pesos = [len(p) + 2 for p in palabras[i:j]]
        t = ini
        for k, peso in zip(range(i, j), pesos):
            paso = (fin - ini) * peso / sum(pesos)
            tiempos[k] = (t, t + paso)
            t += paso
        i = j
    return [{"t": p, "ini": round(a, 3), "fin": round(b, 3)} for p, (a, b) in zip(palabras, tiempos)]


def tiempos_palabras(texto, ruta):
    palabras, total = texto.split(), _duracion(ruta)
    oidas = []
    try:
        from faster_whisper import WhisperModel
        segmentos, _ = WhisperModel(MODELO_WHISPER, compute_type="int8").transcribe(
            str(ruta), language="es", word_timestamps=True, initial_prompt=texto[:200])
        oidas = [(w.word, w.start, w.end) for s in segmentos for w in s.words]
        print("Oído:", " ".join(o[0].strip() for o in oidas))
    except Exception as e:  # sin Whisper, reparto proporcional a la longitud de las palabras
        print(f"Aviso: subtítulos con tiempos aproximados ({str(e)[:150]})")
    return alinear(palabras, oidas, total)


def generar_voz(texto, ruta):
    """Crea el audio en `ruta` y devuelve [{t, ini, fin}] por palabra."""
    if not voz_gemini(texto, ruta):
        voz_edge(texto, ruta)
    return tiempos_palabras(texto, ruta)
