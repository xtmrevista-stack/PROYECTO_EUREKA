"""Traductor en->es con cadena de respaldo para Proyecto Eureka.

Uso:
    from traductor_fallback import traducir
    texto_es = traducir("Scientists discover a new species of frog.")

Orden de intento (ver TRADUCCION.md para las pruebas del 11-12 dic 2026):
    1. API oficial con clave si existe en el entorno:
       AZURE_TRANSLATOR_KEY + AZURE_TRANSLATOR_REGION, DEEPL_API_KEY o
       GOOGLE_TRANSLATE_API_KEY.
    2. Argos Translate offline, si está instalado (sin cuota ni clave).
    3. Endpoint no oficial de Google (client=gtx) con pausa y reintentos
       ante HTTP 429. Hoy funciona así desde esta VM.
    4. MyMemory API directa (cuota diaria por IP; sube si se define
       MYMEMORY_EMAIL con un email registrado).
    5. LibreTranslate solo si LIBRETRANSLATE_URL está configurada
       (las instancias públicas sin clave no respondieron en las pruebas).
    6. Si todo falla: devuelve el texto original marcado con "[EN] ".
       Nunca inventa una traducción.

Dependencias: solo `requests` (ya la usa el generador). Argos es opcional.
"""

import os
import re
import sys
import time

import requests

TIMEOUT = 20          # segundos por petición HTTP
PAUSA_GTX = 1.0       # pausa mínima entre peticiones al endpoint gtx
REINTENTOS_GTX = 4    # reintentos ante 429/error de red en gtx
MARCA_SIN_TRADUCIR = "[EN] "

_ultima_peticion_gtx = 0.0
_argos_translate = None      # función de Argos ya cargada, o False si no está
_vias_muertas = set()        # vías que fallaron por cuota/clave en esta corrida


def _log(msg):
    print(f"  [traductor_fallback] {msg}", file=sys.stderr)


def _trocear(texto, max_chars):
    """Parte el texto en trozos <= max_chars respetando frases si puede."""
    if len(texto) <= max_chars:
        return [texto]
    frases = re.split(r"(?<=[.!?])\s+", texto)
    trozos, actual = [], ""
    for frase in frases:
        if len(actual) + len(frase) + 1 <= max_chars:
            actual = f"{actual} {frase}".strip()
        else:
            if actual:
                trozos.append(actual)
            while len(frase) > max_chars:  # frase gigante: corte duro
                trozos.append(frase[:max_chars])
                frase = frase[max_chars:]
            actual = frase
    if actual:
        trozos.append(actual)
    return trozos


# ---------------------------------------------------------------- vías

def _via_azure(texto, dest):
    clave = os.environ.get("AZURE_TRANSLATOR_KEY")
    region = os.environ.get("AZURE_TRANSLATOR_REGION")
    if not clave or not region:
        return None
    r = requests.post(
        "https://api.cognitive.microsofttranslator.com/translate",
        params={"api-version": "3.0", "from": "en", "to": dest},
        headers={"Ocp-Apim-Subscription-Key": clave,
                 "Ocp-Apim-Subscription-Region": region,
                 "Content-Type": "application/json"},
        json=[{"text": texto}], timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()[0]["translations"][0]["text"]


def _via_deepl(texto, dest):
    clave = os.environ.get("DEEPL_API_KEY")
    if not clave:
        return None
    host = ("https://api-free.deepl.com" if clave.endswith(":fx")
            else "https://api.deepl.com")
    r = requests.post(
        host + "/v2/translate",
        headers={"Authorization": f"DeepL-Auth-Key {clave}"},
        data={"text": texto, "source_lang": "EN",
              "target_lang": dest.upper()}, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["translations"][0]["text"]


def _via_google_cloud(texto, dest):
    clave = os.environ.get("GOOGLE_TRANSLATE_API_KEY")
    if not clave:
        return None
    r = requests.post(
        "https://translation.googleapis.com/language/translate/v2",
        params={"key": clave},
        json={"q": texto, "source": "en", "target": dest, "format": "text"},
        timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["data"]["translations"][0]["translatedText"]


def _cargar_argos():
    """Devuelve la función translate de Argos o None si no está disponible."""
    global _argos_translate
    if _argos_translate is not None:
        return _argos_translate or None
    try:
        # Instalación ligera sin stanza/torch: argostranslate.sbd hace
        # `import stanza` incondicional; con ARGOS_CHUNK_TYPE=MINISBD
        # stanza no se usa, así que basta un módulo vacío (ver TRADUCCION.md).
        import types
        sys.modules.setdefault("stanza", types.ModuleType("stanza"))
        os.environ.setdefault("ARGOS_CHUNK_TYPE", "MINISBD")
        from argostranslate import translate as _t
        if not any(l.code == "en" for l in _t.get_installed_languages()):
            _log("Argos instalado pero sin modelo en->es; se salta.")
            _argos_translate = False
            return None
        _argos_translate = _t.translate
    except Exception as e:
        _log(f"Argos no disponible: {type(e).__name__}: {e}")
        _argos_translate = False
        return None
    return _argos_translate


def _via_argos(texto, dest):
    fn = _cargar_argos()
    if fn is None:
        return None
    return fn(texto, "en", dest)


def _via_google_gtx(texto, dest):
    """Endpoint no oficial translate.googleapis.com (client=gtx).

    Sin clave; límite por IP no publicado. En las pruebas respondía 429
    ocasionalmente y 200 tras esperar unos segundos: de ahí la pausa
    entre peticiones y los reintentos con espera creciente.
    """
    global _ultima_peticion_gtx
    espera = 2.0
    for intento in range(REINTENTOS_GTX):
        pausa = PAUSA_GTX - (time.time() - _ultima_peticion_gtx)
        if pausa > 0:
            time.sleep(pausa)
        _ultima_peticion_gtx = time.time()
        try:
            r = requests.get(
                "https://translate.googleapis.com/translate_a/single",
                params={"client": "gtx", "sl": "en", "tl": dest,
                        "dt": "t", "q": texto},
                headers={"User-Agent": "Mozilla/5.0"}, timeout=TIMEOUT)
        except requests.RequestException:
            if intento == REINTENTOS_GTX - 1:
                raise
            time.sleep(espera)
            espera *= 2
            continue
        if r.status_code == 200:
            return "".join(seg[0] for seg in r.json()[0] if seg and seg[0])
        if r.status_code == 429 and intento < REINTENTOS_GTX - 1:
            time.sleep(espera)
            espera *= 2
            continue
        r.raise_for_status()
    return None


def _via_mymemory(texto, dest):
    params = {"q": texto, "langpair": f"en|{dest}"}
    email = os.environ.get("MYMEMORY_EMAIL")
    if email:
        params["de"] = email
    r = requests.get("https://api.mymemory.translated.net/get",
                     params=params, timeout=TIMEOUT)
    if r.status_code == 429:
        _vias_muertas.add("mymemory")  # cuota del día agotada: no insistir
        raise RuntimeError("MyMemory HTTP 429: cuota gratuita agotada hoy")
    r.raise_for_status()
    datos = r.json()
    traducido = datos.get("responseData", {}).get("translatedText", "")
    if not traducido or "MYMEMORY WARNING" in traducido:
        _vias_muertas.add("mymemory")
        raise RuntimeError(f"MyMemory sin traducción útil: {traducido[:120]}")
    return traducido


def _via_libretranslate(texto, dest):
    base = os.environ.get("LIBRETRANSLATE_URL")
    if not base:
        return None
    cuerpo = {"q": texto, "source": "en", "target": dest, "format": "text"}
    clave = os.environ.get("LIBRETRANSLATE_API_KEY")
    if clave:
        cuerpo["api_key"] = clave
    r = requests.post(base.rstrip("/") + "/translate", json=cuerpo,
                      timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["translatedText"]


# nombre, función, tamaño máximo de trozo por petición
_VIAS = [
    ("azure", _via_azure, 9000),
    ("deepl", _via_deepl, 9000),
    ("google_cloud", _via_google_cloud, 9000),
    ("argos", _via_argos, 4000),
    ("google_gtx", _via_google_gtx, 1800),
    ("mymemory", _via_mymemory, 450),   # MyMemory limita q a ~500 caracteres
    ("libretranslate", _via_libretranslate, 4000),
]


def traducir(texto, dest="es"):
    """Traduce `texto` (inglés) a `dest` probando las vías en orden.

    Devuelve la traducción de la primera vía que responda. Si ninguna
    funciona, devuelve el texto original marcado con "[EN] ".
    """
    if not texto or not texto.strip():
        return texto
    for nombre, fn, max_chars in _VIAS:
        if nombre in _vias_muertas:
            continue
        try:
            partes = [fn(trozo, dest) for trozo in _trocear(texto, max_chars)]
        except Exception as e:
            _log(f"{nombre} falló: {type(e).__name__}: {e}")
            continue
        if any(p is None for p in partes):
            continue  # vía no configurada / no instalada
        resultado = " ".join(p.strip() for p in partes).strip()
        if resultado:
            return resultado
    _log("ninguna vía tradujo; se conserva el original marcado.")
    return MARCA_SIN_TRADUCIR + texto


if __name__ == "__main__":
    for frase in [
        "Scientists discover a new species of frog in the Amazon rainforest.",
        "The new telescope will observe distant galaxies.",
        "A study links sleep and memory.",
    ]:
        print(traducir(frase))
