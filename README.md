# @bolsaenunminuto: motor de contenido

Cada mañana (en la nube, con GitHub Actions):
1. `python recoger.py` → datos de mercado (yfinance) y titulares (RSS) en `datos/AAAA-MM-DD.json`
2. `python guion.py` → guion del reel, descripción e historias con Gemini en `datos/AAAA-MM-DD-guion.json`
3. `python historias.py` → imágenes de historias y `python reel.py` → reel en `salida/AAAA-MM-DD/`
4. `python publicar.py` → publica en Instagram

## Cómo se hace el reel
- `voz.py`: voz de España de Gemini TTS (gratis; límite diario pequeño). Si falla, usa edge-tts. Whisper mide cuándo suena cada palabra.
  Para cambiar de voz: variable `VOZ_GEMINI` (por defecto `es-es-training-11`, hombre; `es-es-commercial-7`, mujer).
- `escena.py`: decide qué se enseña según lo que dice la voz (índice, región, cifra…) y agrupa los subtítulos.
- Arranque con dinero (`dinero.py`): si un índice se movió al menos un 0,3 %, el reel empieza con «Con 10.000 euros en el Nasdaq, ayer perdiste 61», plantea otra cifra con tres opciones para adivinar dónde y lo desvela antes de la pregunta final (mientras tanto, la cifra se queda arriba). Las cifras las calcula el código. Si no hay dos movimientos contrarios suficientes, se usa el arranque con pregunta:
- Arranque: el campo `gancho` del guion es una pregunta de 2 segundos que ocupa la pantalla desde el primer fotograma; la frase siguiente la contesta con un mercado y su cifra. La portada del perfil (`portada.jpg`) va aparte.
- `plantilla/plantilla.html`: todo el diseño y las animaciones (reel, portada e historias). `render.py` la dibuja con Chrome.
- `fondos/*.mp4`: fondos 3D en bucle. Se crean con `fondos/generar/` (solo si se quieren cambiar).
- `personaje.py` y `personaje/personaje.html`: el toro que explica los vídeos de términos (profesor) y, sin estrenar, el de los reels de bolsa (presentador). Se dibuja en cada vídeo con la boca siguiendo la voz; `TORO` elige entre el fuerte y el torito.
- Pruebas: `python reel.py --prueba` (sin voz) y `--misma-voz` (rehace la imagen con la voz ya grabada).
- **Probar en la nube sin publicar**: Actions → "Probar reel (sin publicar)".

## Historias de la sesión europea
`.github/workflows/europa.yml` publica de lunes a viernes, sobre las 18:10 (Madrid), una tabla con los índices europeos y 3 noticias.
- `python europa.py` recoge datos, escribe los textos con Gemini y dibuja las imágenes en `salida/AAAA-MM-DD-europa/`.
- Si hay menos de 3 índices con datos de hoy (festivo), no publica nada.
- Lanzado a mano solo genera las imágenes; para publicar hay que marcar la casilla "publicar".

## Probar en tu ordenador
```
pip install -r requirements.txt
python recoger.py
set GEMINI_API_KEY=tu_clave     (Windows)   |   export GEMINI_API_KEY=tu_clave   (Mac/Linux)
python guion.py
python historias.py
python reel.py
```
Mercados y fuentes se cambian en `config.py`. El modelo de Gemini se puede cambiar con la variable `GEMINI_MODEL`.

## Publicación automática (paso 4)
- `.github/workflows/diario.yml` genera el contenido en GitHub Actions todos los días (~6:15 en invierno).
  Se descarga desde la pestaña Actions → la ejecución del día → "Artifacts". También se puede lanzar a mano ("Run workflow").
- Para que además lo publique solo a las 8:00: crear la variable de repositorio `PUBLICAR_AUTO` = `true`
  (Settings → Secrets and variables → Actions → Variables). Requiere repositorio **público** (GitHub Pages gratis) y Pages con Source "GitHub Actions".
- Cada vídeo lleva una `pregunta` que se contesta con una palabra: sale en pantalla hacia el segundo 5, cierra el vídeo y `publicar.py` la pone como primer comentario del reel.
- Los reels de los días de bolsa pueden llevar una curiosidad breve antes de la pregunta final (`pildoras.py`, se enciende con `ACTIVA`).
- Cuando no hay cierres nuevos sale un vídeo de `curiosidades.py`, con textos escritos a mano: los domingos y los lunes, un término de bolsa explicado (`terminos.py`, 12 vídeos; al acabarse vuelven a empezar), y tras un festivo en el que no abren ni Wall Street ni Europa (25-dic, 1-ene, Viernes Santo), tres curiosidades. Si solo cierra algún mercado, se omite ese.
- `publicar.py` sube el reel y las historias con la API de Instagram.
- `.github/workflows/prueba_conexion.yml` comprueba el token sin publicar nada.
- Si algo falla, `.github/workflows/reintentar.yml` repite solo lo que falta cada 10 minutos hasta que se publica o acaba el día.

## TikTok
TikTok no deja publicar en abierto con una app propia sin auditoría, así que el reel se sube con vidIQ (gratis).
- `diario.yml` deja el reel y su texto en la release `contenido-AAAA-MM-DD`.
- Una tarea programada de Claude (no está en este repositorio) la coge sobre las 8:00, todos los días, y la publica en @bolsaenunminuto.

### Secretos (Settings → Secrets and variables → Actions → New repository secret)
- `GEMINI_API_KEY`: clave de Google AI Studio (imprescindible desde ya)
- `IG_ID` y `IG_TOKEN`: ID de la cuenta de Instagram y token de usuario del sistema (SUAT, no caduca) de la app de Meta. Se usa graph.facebook.com.
