# @bolsaenunminuto: motor de contenido

Cada mañana (en la nube, con GitHub Actions):
1. `python recoger.py` → datos de mercado (yfinance) y titulares (RSS) en `datos/AAAA-MM-DD.json`
2. `python guion.py` → guion del reel, descripción e historias con Gemini en `datos/AAAA-MM-DD-guion.json`
3. `python historias.py` → imágenes de historias y `python reel.py` → reel con voz (edge-tts) en `salida/AAAA-MM-DD/`
   (`python reel.py --prueba` monta el reel sin voz, para probar sin conexión). Necesita ffmpeg instalado.
4. (paso 4, pendiente) publicar en Instagram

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
- `.github/workflows/diario.yml` genera el contenido en GitHub Actions de martes a sábado (~6:15 en invierno).
  Se descarga desde la pestaña Actions → la ejecución del día → "Artifacts". También se puede lanzar a mano ("Run workflow").
- Para que además lo publique solo a las 8:00: crear la variable de repositorio `PUBLICAR_AUTO` = `true`
  (Settings → Secrets and variables → Actions → Variables). Requiere repositorio **público** (GitHub Pages gratis) y Pages con Source "GitHub Actions".
- `publicar.py` sube el reel y las historias con la API de Instagram.
- `.github/workflows/renovar_token.yml` renueva el token de Instagram (caduca a los 60 días) el 1 y el 15 de cada mes.

### Secretos (Settings → Secrets and variables → Actions → New repository secret)
- `GEMINI_API_KEY`: clave de Google AI Studio (imprescindible desde ya)
- `IG_USER_ID` y `IG_TOKEN`: de la app de Meta, cuando se conecte Instagram
- `GH_PAT`: token de GitHub con permiso "Secrets: read and write" sobre este repositorio (para renovar `IG_TOKEN`)
