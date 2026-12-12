"""Traductor multilingüe -> español con cadena de respaldo para Proyecto Eureka.

Uso:
    from traductor_fallback import traducir, traducir_con_info, detectar_idioma
    texto_es = traducir("Les chercheurs ont découvert une nouvelle espèce.")
    texto_es = traducir(texto, idioma_origen="fr")   # si la fuente lo declara
    info = traducir_con_info(texto, idioma_origen="de")
    # info = {"texto": ..., "ok": True, "idioma_original": "de",
    #         "idioma": "es", "via": "argos"}

Detección de idioma (en este orden):
    1. `idioma_origen` si la fuente/noticia lo declara (lo más fiable;
       se aceptan formas como "fr", "fr-FR", "pt-BR", "zh-TW").
    2. Heurística de escritura (script): árabe->ar (con matices fa/ur),
       hebreo->he, cirílico->ru/uk, griego->el, devanagari->hi,
       bengalí->bn, tailandés->th, hangul->ko, kana->ja, han->zh, etc.
    3. Palabras frecuentes + diacríticos para alfabeto latino:
       es, en, fr, de, nl, pt, it, ca, gl, id, ms, sv, da, nb, fi, pl,
       cs, ro, tr, sq, et, lt, lv, sk, sl, hu, vi...
    Si nada convence devuelve "und" (indeterminado): las vías que saben
    autodetectar (gtx con sl=auto, Azure/Google/DeepL/Libre sin origen)
    lo intentan igual; Argos y MyMemory se saltan porque necesitan código.

Orden de intento (ver TRADUCCION.md; pruebas en->es del 11-12 dic 2026
y multilingües de la fase 3):
    1. API oficial con clave si existe en el entorno:
       AZURE_TRANSLATOR_KEY + AZURE_TRANSLATOR_REGION, DEEPL_API_KEY o
       GOOGLE_TRANSLATE_API_KEY.
    2. Endpoint gtx de Google (sin clave; mejor calidad en las pruebas
       del 12 dic 2026, pero no oficial y con límite por IP: si da 429
       repetido se marca muerta en esta corrida y sigue la cadena).
    3. NLLB-200 distilled 600M de Meta, offline con CTranslate2 int8
       (~620 MB en caché, sin cuota ni clave; 200 idiomas). Probado:
       directo xx->es falla en pares poco frecuentes (de "Froschart"
       -> "helado", nl "kikker" -> "cucaracha", da "meteorsværmen" ->
       "parásito"), así que para xx!=en pivota xx->en->es DENTRO del
       mismo modelo, con lo que acertó las 10 frases de prueba
       (incl. hr, que Argos no tiene). Licencia CC-BY-NC 4.0:
       uso no comercial. Se desactiva con NLLB_DESACTIVADO=1.
    4. Argos Translate offline, si está instalado (sin cuota ni clave).
       Directo xx->es si existe modelo; si no, pivote xx->en->es.
       OJO, verificado en el índice real de paquetes Argos (100 paquetes):
       directos a español SOLO existen en->es y pt->es; para fr, de, nl,
       ar, ja, zh, ru, it, ko, hi, etc. existe xx->en, así que el pivote
       por inglés es la ruta normal (doble traducción: algo de pérdida).
       Los modelos que falten se descargan una sola vez, solo los
       necesarios, a la caché estándar de Argos
       (~/.local/share/argos-translate/packages, ~90 MB por modelo).
       Se puede desactivar con ARGOS_AUTO_INSTALAR=0 (p. ej. sin red:
       entonces Argos solo usa lo ya instalado y la cadena sigue).
    5. MyMemory API directa (cuota diaria por IP; sube si se define
       MYMEMORY_EMAIL con un email registrado). Necesita código origen.
    6. LibreTranslate solo si LIBRETRANSLATE_URL está configurada
       (las instancias públicas sin clave no respondieron en las pruebas).
    7. Si todo falla: devuelve el texto original marcado con el código
       del idioma original, p. ej. "[FR] ", "[AR] ", "[??] " si ni el
       idioma se pudo detectar. Nunca inventa una traducción.

Dependencias: solo `requests`. NLLB (ctranslate2+sentencepiece+
huggingface_hub) y Argos son opcionales: si no están, se saltan.
"""

import os
import re
import sys
import time
import unicodedata

import requests

TIMEOUT = 20          # segundos por petición HTTP
PAUSA_GTX = 1.0       # pausa mínima entre peticiones al endpoint gtx
REINTENTOS_GTX = 4    # reintentos ante 429/error de red en gtx

_ultima_peticion_gtx = 0.0
_argos = None                # módulo translate de Argos, o False si no está
_argos_pares = None          # set de (desde, hasta) instalados, o None
_argos_indice = None         # paquetes disponibles según el índice, o None
_vias_muertas = set()        # vías que fallaron por cuota/clave en esta corrida
_nllb = None                 # (translator, sentencepiece) o False
_fallos_gtx = 0              # 429 seguidos en gtx


def _log(msg):
    print(f"  [traductor_fallback] {msg}", file=sys.stderr)


# ------------------------------------------------------- detección de idioma

# Códigos que sabemos nombrar (ISO 639-1; "pb" y "zt" son códigos Argos
# para portugués brasileño y chino tradicional, se normalizan a pt/zh
# fuera de Argos).
_CODIGOS_CONOCIDOS = {
    "ar", "az", "bg", "bn", "ca", "cs", "da", "de", "el", "en", "eo",
    "es", "et", "eu", "fa", "fi", "fr", "ga", "gl", "he", "hi", "hu",
    "id", "it", "ja", "ko", "ky", "lt", "lv", "ms", "nb", "nl", "pl",
    "pt", "ro", "ru", "sk", "sl", "sq", "sv", "sw", "th", "tl", "tr",
    "uk", "ur", "vi", "zh", "hr", "sr", "mk", "hy", "ka", "no", "nn", "be", "kk",
}
_ALIAS = {"iw": "he", "in": "id", "ji": "yi", "no": "nb", "nn": "nb",
          "pb": "pt", "zt": "zh", "cmn": "zh", "zho": "zh", "spa": "es",
          "eng": "en", "fra": "fr", "deu": "de", "nld": "nl", "ara": "ar",
          "jpn": "ja", "rus": "ru", "por": "pt", "ita": "it", "kor": "ko",
          "hin": "hi"}


def normalizar_idioma(codigo):
    """'fr-FR'->'fr', 'pt-BR'->'pt', 'zh-TW'->'zh', basura/None->None."""
    if not codigo or not isinstance(codigo, str):
        return None
    c = codigo.strip().lower().replace("_", "-")
    if not c or c in ("und", "auto", "unknown", "desconocido"):
        return None
    base = c.split("-")[0]
    base = _ALIAS.get(base, base)
    if base in _CODIGOS_CONOCIDOS:
        return base
    return None


def _detectar_por_script(texto):
    """Idioma por escritura dominante, o None si es alfabeto latino."""
    conteo = {}
    for ch in texto:
        o = ord(ch)
        if 0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0xFB50 <= o <= 0xFDFF:
            script = "arabe"
        elif 0x0590 <= o <= 0x05FF:
            script = "he"
        elif 0x0400 <= o <= 0x04FF:
            script = "cirilico"
        elif 0x0370 <= o <= 0x03FF:
            script = "el"
        elif 0x0900 <= o <= 0x097F:
            script = "hi"
        elif 0x0980 <= o <= 0x09FF:
            script = "bn"
        elif 0x0E00 <= o <= 0x0E7F:
            script = "th"
        elif 0xAC00 <= o <= 0xD7AF or 0x1100 <= o <= 0x11FF:
            script = "ko"
        elif 0x3040 <= o <= 0x30FF:
            script = "ja"          # hiragana/katakana: inequívoco
        elif 0x4E00 <= o <= 0x9FFF:
            script = "han"
        elif 0x0530 <= o <= 0x058F:
            script = "hy"
        elif 0x10A0 <= o <= 0x10FF:
            script = "ka"
        elif ch.isalpha():
            script = "latino"
        else:
            continue
        conteo[script] = conteo.get(script, 0) + 1
    if not conteo:
        return None
    # El kana manda sobre el han (japonés mezcla kanji + kana).
    if conteo.get("ja"):
        return "ja"
    dominante, n = max(conteo.items(), key=lambda kv: kv[1])
    total = sum(conteo.values())
    if dominante == "latino" or n < max(3, total * 0.3):
        return None                # latino o mezcla sin dominante claro
    if dominante == "han":
        return "zh"
    if dominante == "arabe":
        if any(c in texto for c in "پچگژ"):        # letras persas
            return "fa"
        if any(c in texto for c in "ٹڈڑےھۓ"):      # letras urdu
            return "ur"
        return "ar"
    if dominante == "cirilico":
        if any(c in texto for c in "іїєґІЇЄҐ"):
            return "uk"
        if any(c in texto for c in "ўЎ"):
            return "be" if "be" in _CODIGOS_CONOCIDOS else "ru"
        return "ru"                # ruso por defecto (bg/sr/mk/kk posibles)
    return dominante


# Palabras frecuentes (funcionales) por idioma latino. Puntúan 2 por
# aparición; los diacríticos característicos puntúan aparte.
_PALABRAS = {
    "es": "el la los las un una unos unas de del en y o que es son con por para como más pero su al lo se las del este esta estos estas entre cuando muy sin sobre también me hasta hay donde quien desde todo nos durante uno ni contra otros ese eso ante ellos esto mí antes algunos qué unos yo otro otras otra él tanto esa estos mucho quienes nada muchos cual poco ella estar estas algunas algo nosotros mi mis tú te ti tu tus ellas nosotras vosotros vosotras os mío mía tuyo suyo nuestra vuestra esos esas estoy estás está estamos están ser era fue fueron han has he sido tiene tienen tenía este año años nuevo nueva estudio científicos investigadores según".split(),
    "en": "the of and a an in is are was were to for with on by that this from as at be it its or not but have has had will would can could should may might their they them he she we you his her our your than then when where which who what how all also more most other some such only over under between into about after before during new study scientists researchers according said says".split(),
    "fr": "le la les un une des de du au aux en et ou que qui est sont dans pour par avec sur plus pas ce cette ces il elle nous vous ils elles je tu on se sa son ses leur leurs mais comme tout tous même aussi après avant chez entre vers depuis pendant lors lorsque afin malgré selon étude chercheurs scientifiques nouveau nouvelle découverte".split(),
    "de": "der die das den dem des ein eine einen einem einer eines und oder ist sind war waren in im am an auf für mit von zu zum zur bei nach aus über unter durch gegen ohne um als auch nicht sich es er sie wir ihr ich du man dass weil wenn aber so wie noch nur schon mehr sehr beim vom ins ans neue neuen studie forscher wissenschaftler entdeckung".split(),
    "nl": "het een van ik te dat die in hij niet zijn is op aan met als voor had er maar om hem door over ze uit der bij nog zal mij dit deze naar toe ook tot je daar haar hun mijn zo zich onderzoek onderzoekers wetenschappers nieuwe ontdekking volgens".split(),
    "pt": "o a os as um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas para com sem que e ou é são foi foram como mais mas ao aos à às seu sua seus suas ele ela eles elas nós você isso este esta estes estas esse essa entre sobre também já quando onde estudo cientistas pesquisadores novo nova descoberta segundo".split(),
    "it": "il lo la i gli le un uno una di del dello della dei degli delle in nel nello nella nei negli nelle a al allo alla ai agli alle da dal dallo dalla per con su sul sullo sulla tra fra e o che è sono era erano come più ma anche questo questa questi queste quello quella lui lei noi voi loro mio tuo suo nostro vostro studio scienziati ricercatori nuovo nuova scoperta secondo".split(),
    "ca": "el la els les un una uns unes de del dels en i o que és són amb per com més però seu seva seus seves aquest aquesta aquests aquestes entre sobre també quan on estudi científics investigadors nou nova descoberta segons".split(),
    "gl": "o a os as un unha uns unhas de do da dos das en no na nos nas por polo pola para con sen que e ou é son foi como máis pero seu súa este esta entre sobre tamén cando onde estudo científicos investigadores novo nova descuberta segundo".split(),
    "id": "yang dan di ke dari ini itu dengan untuk pada adalah tidak akan juga atau sebagai telah dapat lebih karena oleh saat sudah ada mereka kita kami saya anda dia penelitian para ilmuwan baru penemuan menurut".split(),
    "ms": "yang dan di ke dari ini itu dengan untuk pada adalah tidak akan juga atau sebagai telah dapat lebih kerana oleh ketika sudah ada mereka kita kami saya anda dia kajian para saintis baru penemuan menurut".split(),
    "sv": "och det att i en jag hon som han på den med var sig för så till är men ett om hade de av icke mig du henne då sin nu har inte hans hennes där min man ej vid kunde skulle från ut när efter upp vi dem vara vad över än dig kan sina här ha mot alla under någon man studie forskare vetenskapsmän ny upptäckt enligt".split(),
    "da": "og det at i en jeg hun som han på den med var sig for så til er men et om havde de af ikke mig du hende da sin nu har hans hendes der min man ej ved kunne skulle fra ud når efter op vi dem være hvad over end dig kan sine her have mod alle under nogen studie forskere videnskabsfolk ny opdagelse ifølge".split(),
    "nb": "og det at i en jeg hun som han på den med var seg for så til er men et om hadde de av ikke meg du henne da sin nå har hans hennes der min man ved kunne skulle fra ut når etter opp vi dem være hva over enn deg kan sine her ha mot alle under noen studie forskere vitenskapsfolk ny oppdagelse ifølge".split(),
    "fi": "ja on se että ei kun niin kuin mutta ovat oli olen olet olemme olette olla tämä nämä tuo nuo joka jotka mikä mitkä kuka ketkä missä mistä mihin milloin miten miksi kuinka paljon hyvin myös vain vielä jo nyt sitten tutkimus tutkijat tiedemiehet uusi löytö mukaan".split(),
    "pl": "i w na z do nie się że to jest są był była były jak ale po od za przez dla o u przy nad pod przed między bardzo już tylko jeszcze także który która które tego tej temu badania naukowcy nowy nowa odkrycie według".split(),
    "cs": "a v na se je jsou byl byla byli že to z do po od za pro o u při nad pod před mezi velmi už jen ještě také který která které toho této výzkum vědci nový nová objev podle".split(),
    "ro": "și în la de pe cu un o este sunt fost era ca mai dar pentru din prin între foarte deja numai încă de asemenea care acest aceasta acești aceste studiu cercetători oameni știință nou nouă descoperire potrivit".split(),
    "tr": "ve bir bu da de ne çok için gibi daha en hiç kadar sonra önce arasında olarak ile ilgili araştırma bilim insanları yeni keşif göre".split(),
    "sq": "dhe në të e i u është janë ishte ishin si më por për nga me pa mbi nën midis shumë tashmë vetëm ende gjithashtu i cili e cila studim shkencëtarë kërkues ri re zbulim sipas".split(),
    "et": "ja on see et ei kui nii nagu aga on oli olen oled oleme olete olla see need too nood kes mis kus kust kuhu millal kuidas miks kui palju väga ka ainult veel juba nüüd siis uuring teadlased uus avastus kohaselt".split(),
    "lt": "ir yra tai kad ne kai taip kaip bet buvo buvo esu esi esame esate būti šis ši šie šios tas ta tie tos kuris kuri kurie kas kur iš į kada kaip kodėl kiek labai taip pat tik dar jau dabar tada tyrimas mokslininkai naujas nauja atradimas pagal".split(),
    "lv": "un ir tas ka ne kad tā kā bet bija biju esi esam esat būt šis šī šie šīs tas tā tie tās kurš kura kuri kas kur no uz kad kā kāpēc cik ļoti arī tikai vēl jau tagad tad pētījums zinātnieki jauns jauna atklājums saskaņā".split(),
    "sk": "a v na sa je sú bol bola boli že to z do po od za pre o u pri nad pod pred medzi veľmi už len ešte tiež ktorý ktorá ktoré toho tejto výskum vedci nový nová objav podľa".split(),
    "sl": "in v na se je so bil bila bili da to iz do po od za za o pri nad pod pred med zelo že samo še tudi kateri katera katere tega tej raziskava znanstveniki nov nova odkritje po".split(),
    "hu": "a az és hogy nem van vannak volt voltak mint de el meg is egy egyiket kutatás tudósok kutatók új felfedezés szerint".split(),
    "vi": "và là của các một trong không có được cho người này với những đã cũng như nghiên cứu nhà khoa học mới phát hiện theo".split(),
    "eu": "eta da dira zen ziren bezala baina ere hau hauek hori horiek ikerketa zientzialariak ikertzaileak berri aurkikuntza arabera".split(),
    "ga": "agus tá an na i go le ar do ó as seo sin iad staidéar eolaithe taighdeoirí nua fionnachtain de réir".split(),
    "sw": "na ni ya wa kwa katika hii hiyo hiyo kama lakini pia kutoka utafiti wanasayansi watafiti mpya ugunduzi kulingana".split(),
    "tl": "ang ng sa na ay mga ito iyon at o pero para mula pag-aaral siyentipiko mananaliksik bago tuklas ayon".split(),
}

# Diacríticos / grafías muy característicos: (caracteres, {idioma: puntos})
_DIACRITICOS = [
    ("ñ¿¡", {"es": 6}),
    ("ãõ", {"pt": 6}),
    ("ß", {"de": 6}),
    ("ø", {"da": 4, "nb": 4}),
    ("å", {"sv": 3, "da": 3, "nb": 3, "fi": 2}),
    ("ğışİ", {"tr": 6}),
    ("șțşţ", {"ro": 5}),
    ("łżź", {"pl": 5}),
    ("őű", {"hu": 6}),
    ("ėįųč", {"lt": 4}),
    ("āēīūģķļņ", {"lv": 4}),
    ("õ", {"et": 3, "pt": 3}),
    ("äöü", {"de": 2, "fi": 2, "et": 2, "sv": 1}),
    ("àèéêëîïôûùç", {"fr": 2}),
    ("àèéíïòóúç", {"ca": 2, "es": 1, "pt": 1}),
    ("áéíóú", {"es": 2, "pt": 1, "gl": 1, "ca": 1}),
    ("àèéìòù", {"it": 3}),
    ("čšžřůěďňťľĺô", {"cs": 3, "sk": 3, "sl": 2}),
    ("ăâî", {"ro": 3}),
    ("ëç", {"sq": 3, "fr": 1}),
    ("êôơưđ", {"vi": 6}),
]


def _detectar_latino(texto):
    bajo = texto.lower()
    palabras = re.findall(r"[^\W\d_]+", bajo, flags=re.UNICODE)
    if not palabras:
        return None
    puntajes = {}
    for idioma, vocabulario in _PALABRAS.items():
        conjunto = set(vocabulario)
        puntos = sum(2 for p in palabras if p in conjunto)
        if puntos:
            puntajes[idioma] = puntos
    for caracteres, pesos in _DIACRITICOS:
        n = sum(bajo.count(c) for c in caracteres)
        if n:
            for idioma, peso in pesos.items():
                puntajes[idioma] = puntajes.get(idioma, 0) + peso * min(n, 3)
    if not puntajes:
        return None
    ordenados = sorted(puntajes.items(), key=lambda kv: -kv[1])
    mejor, puntos = ordenados[0]
    segundo = ordenados[1][1] if len(ordenados) > 1 else 0
    # Exigir algo de evidencia y ventaja: con títulos cortos es fácil
    # confundir es/pt/ca o da/nb; ante la duda, "und" y que autodetecte
    # la vía que sepa, antes que traducir desde el idioma equivocado.
    if puntos < 4 or puntos <= segundo:
        return None
    return mejor


def detectar_idioma(texto, idioma_origen=None):
    """Devuelve el código del idioma del texto, o "und" si no se sabe.

    `idioma_origen` (declarado por la fuente) manda si es un código
    reconocible; si no, heurística de escritura y de palabras frecuentes.
    """
    declarado = normalizar_idioma(idioma_origen)
    if declarado:
        return declarado
    if not texto or not texto.strip():
        return "und"
    por_script = _detectar_por_script(texto)
    if por_script:
        return por_script
    return _detectar_latino(texto) or "und"


# ---------------------------------------------------------------- troceado

def _trocear(texto, max_chars):
    """Parte el texto en trozos <= max_chars respetando frases si puede."""
    if len(texto) <= max_chars:
        return [texto]
    frases = re.split(r"(?<=[.!?。！？])\s*", texto)
    trozos, actual = [], ""
    for frase in frases:
        if not frase:
            continue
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
# Todas reciben (texto, origen, destino); origen puede ser "und".
# Devuelven None si la vía no está configurada/disponible para ese par,
# y lanzan excepción si lo intentó y falló (la cadena sigue con la siguiente).

def _via_azure(texto, origen, dest):
    clave = os.environ.get("AZURE_TRANSLATOR_KEY")
    region = os.environ.get("AZURE_TRANSLATOR_REGION")
    if not clave or not region:
        return None
    params = {"api-version": "3.0", "to": dest}
    if origen != "und":
        params["from"] = origen
    r = requests.post(
        "https://api.cognitive.microsofttranslator.com/translate",
        params=params,
        headers={"Ocp-Apim-Subscription-Key": clave,
                 "Ocp-Apim-Subscription-Region": region,
                 "Content-Type": "application/json"},
        json=[{"text": texto}], timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()[0]["translations"][0]["text"]


def _via_deepl(texto, origen, dest):
    clave = os.environ.get("DEEPL_API_KEY")
    if not clave:
        return None
    host = ("https://api-free.deepl.com" if clave.endswith(":fx")
            else "https://api.deepl.com")
    datos = {"text": texto, "target_lang": dest.upper()}
    if origen != "und":
        datos["source_lang"] = origen.upper()
    r = requests.post(
        host + "/v2/translate",
        headers={"Authorization": f"DeepL-Auth-Key {clave}"},
        data=datos, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["translations"][0]["text"]


def _via_google_cloud(texto, origen, dest):
    clave = os.environ.get("GOOGLE_TRANSLATE_API_KEY")
    if not clave:
        return None
    cuerpo = {"q": texto, "target": dest, "format": "text"}
    if origen != "und":
        cuerpo["source"] = origen
    r = requests.post(
        "https://translation.googleapis.com/language/translate/v2",
        params={"key": clave}, json=cuerpo, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["data"]["translations"][0]["translatedText"]


def _cargar_argos():
    """Devuelve el módulo argostranslate.translate o None si no está."""
    global _argos
    if _argos is not None:
        return _argos or None
    try:
        # Instalación ligera sin stanza/torch: argostranslate.sbd hace
        # `import stanza` incondicional; con ARGOS_CHUNK_TYPE=MINISBD
        # stanza no se usa, así que basta un módulo vacío (ver TRADUCCION.md).
        import types
        sys.modules.setdefault("stanza", types.ModuleType("stanza"))
        os.environ.setdefault("ARGOS_CHUNK_TYPE", "MINISBD")
        from argostranslate import translate as _t
        _argos = _t
    except Exception as e:
        _log(f"Argos no disponible: {type(e).__name__}: {e}")
        _argos = False
        return None
    return _argos


def _pares_instalados_argos():
    global _argos_pares
    if _argos_pares is not None:
        return _argos_pares
    t = _cargar_argos()
    if t is None:
        return set()
    pares = set()
    for idioma in t.get_installed_languages():
        for traduccion in idioma.translations_from:
            pares.add((idioma.code, traduccion.to_lang.code))
    _argos_pares = pares
    return pares


def _instalar_modelo_argos(desde, hasta):
    """Descarga e instala el modelo desde->hasta si existe en el índice.

    Solo ese modelo, una vez; queda en la caché estándar de Argos
    (~/.local/share/argos-translate/packages). Devuelve True si quedó
    instalado (o ya estaba).
    """
    global _argos_pares, _argos_indice
    if (desde, hasta) in _pares_instalados_argos():
        return True
    if os.environ.get("ARGOS_AUTO_INSTALAR", "1") == "0":
        return False
    try:
        from argostranslate import package
        if _argos_indice is None:
            package.update_package_index()
            _argos_indice = package.get_available_packages()
        paquete = next((p for p in _argos_indice
                        if p.from_code == desde and p.to_code == hasta), None)
        if paquete is None:
            _log(f"Argos no tiene modelo {desde}->{hasta} en su índice.")
            return False
        _log(f"descargando modelo Argos {desde}->{hasta} "
             f"(una sola vez, queda en caché)...")
        package.install_from_path(paquete.download())
        _argos_pares = None      # refrescar la lista de instalados
        return (desde, hasta) in _pares_instalados_argos()
    except Exception as e:
        _log(f"no se pudo instalar el modelo Argos {desde}->{hasta}: "
             f"{type(e).__name__}: {e}")
        return False


def _ruta_argos(origen, dest):
    """Ruta de modelos Argos: directa si existe, si no pivote por inglés.

    Devuelve lista de pares [(desde, hasta), ...] ya instalados o
    instalables, o None si Argos no puede con este par.
    """
    if origen == "und" or _cargar_argos() is None:
        return None
    # Argos usa "pb" (portugués brasileño) y "zt" (chino tradicional)
    # además de pt/zh; probamos el código tal cual.
    candidatas = [[(origen, dest)]]
    if origen != "en" and dest != "en":
        candidatas.append([(origen, "en"), ("en", dest)])
    instalados = _pares_instalados_argos()
    for ruta in candidatas:                    # primero lo ya instalado
        if all(par in instalados for par in ruta):
            return ruta
    for ruta in candidatas:                    # luego instalar lo que falte
        if all(_instalar_modelo_argos(d, h) for d, h in ruta):
            return ruta
    return None


def _via_argos(texto, origen, dest):
    ruta = _ruta_argos(origen, dest)
    if ruta is None:
        return None
    t = _cargar_argos()
    resultado = texto
    for desde, hasta in ruta:
        resultado = t.translate(resultado, desde, hasta)
    return resultado


# ------------------------------------------------- NLLB-200 (Meta, offline)
# Códigos FLORES-200 por código ISO usado en este módulo.
_FLORES = {
    "en": "eng_Latn", "es": "spa_Latn", "fr": "fra_Latn", "de": "deu_Latn",
    "nl": "nld_Latn", "ar": "arb_Arab", "fa": "pes_Arab", "ur": "urd_Arab",
    "ja": "jpn_Jpan", "zh": "zho_Hans", "ru": "rus_Cyrl", "uk": "ukr_Cyrl",
    "da": "dan_Latn", "hr": "hrv_Latn", "id": "ind_Latn", "pt": "por_Latn",
    "it": "ita_Latn", "ko": "kor_Hang", "pl": "pol_Latn", "cs": "ces_Latn",
    "sk": "slk_Latn", "sl": "slv_Latn", "ro": "ron_Latn", "hu": "hun_Latn",
    "fi": "fin_Latn", "sv": "swe_Latn", "nb": "nob_Latn", "no": "nob_Latn",
    "tr": "tur_Latn", "el": "ell_Grek", "he": "heb_Hebr", "hi": "hin_Deva",
    "bn": "ben_Beng", "th": "tha_Thai", "vi": "vie_Latn", "ca": "cat_Latn",
    "gl": "glg_Latn", "ms": "zsm_Latn", "sq": "als_Latn", "et": "est_Latn",
    "lt": "lit_Latn", "lv": "lvs_Latn", "bg": "bul_Cyrl", "sr": "srp_Cyrl",
    "mk": "mkd_Cyrl", "bs": "bos_Latn", "ga": "gle_Latn", "cy": "cym_Latn",
    "eu": "eus_Latn", "is": "isl_Latn", "mt": "mlt_Latn", "af": "afr_Latn",
    "sw": "swh_Latn", "tl": "tgl_Latn", "fil": "tgl_Latn",
}
_NLLB_REPO = os.environ.get(
    "NLLB_REPO_CT2", "JustFrederik/nllb-200-distilled-600M-ct2-int8")


def _cargar_nllb():
    """Carga NLLB-200 distilled 600M en CTranslate2 int8, o None.

    El modelo (~620 MB) se descarga una sola vez a la caché de
    Hugging Face (HF_HOME); en GitHub Actions va en actions/cache.
    """
    global _nllb
    if _nllb is not None:
        return _nllb or None
    if os.environ.get("NLLB_DESACTIVADO") == "1":
        _nllb = False
        return None
    try:
        import ctranslate2
        import sentencepiece as spm
        from huggingface_hub import hf_hub_download, snapshot_download
        ruta = os.environ.get("NLLB_MODELO_CT2") or snapshot_download(_NLLB_REPO)
        tok = hf_hub_download("facebook/nllb-200-distilled-600M",
                              "sentencepiece.bpe.model")
        sp = spm.SentencePieceProcessor()
        sp.load(tok)
        traductor = ctranslate2.Translator(
            ruta, device="cpu", compute_type="int8",
            inter_threads=int(os.environ.get("NLLB_INTER_THREADS", "2")),
            intra_threads=int(os.environ.get("NLLB_INTRA_THREADS", "4")))
        _nllb = (traductor, sp)
        _log("NLLB-200 distilled 600M (CT2 int8) cargado.")
    except Exception as e:
        _log(f"NLLB no disponible: {type(e).__name__}: {e}")
        _nllb = False
        return None
    return _nllb


def _nllb_traducir_frases(frases, origen, dest):
    traductor, sp = _cargar_nllb()
    entradas = [sp.encode(f, out_type=str) + ["</s>", _FLORES[origen]]
                for f in frases]
    resultados = traductor.translate_batch(
        entradas, target_prefix=[[_FLORES[dest]]] * len(frases),
        beam_size=4, max_decoding_length=512)
    return [sp.decode(r.hypotheses[0][1:]) for r in resultados]


def _via_nllb(texto, origen, dest):
    if origen == "und" or origen not in _FLORES or dest not in _FLORES:
        return None
    if _cargar_nllb() is None:
        return None
    # NLLB trabaja por frases (máx. ~1024 tokens): trocear por oración.
    frases = [f.strip() for f in re.split(r"(?<=[.!?…])\s+", texto)
              if f.strip()] or [texto]
    if origen != "en" and dest != "en":
        # Directo xx->es es débil en pares poco frecuentes (probado
        # 12 dic 2026: de/nl/da con errores graves); el pivote por
        # inglés dentro del mismo modelo acertó las 10 frases prueba.
        frases = _nllb_traducir_frases(frases, origen, "en")
        origen = "en"
    return " ".join(_nllb_traducir_frases(frases, origen, dest))



def _via_google_gtx(texto, origen, dest):
    """Endpoint no oficial translate.googleapis.com (client=gtx).

    Sin clave; límite por IP no publicado. En las pruebas respondía 429
    ocasionalmente y 200 tras esperar unos segundos: de ahí la pausa
    entre peticiones y los reintentos con espera creciente.
    sl=<origen> si se conoce, sl=auto si es "und".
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
                params={"client": "gtx",
                        "sl": origen if origen != "und" else "auto",
                        "tl": dest, "dt": "t", "q": texto},
                headers={"User-Agent": "Mozilla/5.0"}, timeout=TIMEOUT)
        except requests.RequestException:
            if intento == REINTENTOS_GTX - 1:
                raise
            time.sleep(espera)
            espera *= 2
            continue
        if r.status_code == 200:
            globals()["_fallos_gtx"] = 0
            return "".join(seg[0] for seg in r.json()[0] if seg and seg[0])
        if r.status_code == 429 and intento < REINTENTOS_GTX - 1:
            time.sleep(espera)
            espera *= 2
            continue
        if r.status_code == 429:
            globals()["_fallos_gtx"] = globals().get("_fallos_gtx", 0) + 1
            if globals()["_fallos_gtx"] >= 3:
                _vias_muertas.add("google_gtx")
                _log("gtx dio 429 repetido; se marca muerta en esta corrida.")
        r.raise_for_status()
    return None


def _via_mymemory(texto, origen, dest):
    if origen == "und":
        return None                # MyMemory exige langpair con origen
    params = {"q": texto, "langpair": f"{origen}|{dest}"}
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


def _via_libretranslate(texto, origen, dest):
    base = os.environ.get("LIBRETRANSLATE_URL")
    if not base:
        return None
    cuerpo = {"q": texto,
              "source": origen if origen != "und" else "auto",
              "target": dest, "format": "text"}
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
    ("google_gtx", _via_google_gtx, 1800),
    ("nllb", _via_nllb, 4000),
    ("argos", _via_argos, 4000),
    ("mymemory", _via_mymemory, 450),   # MyMemory limita q a ~500 caracteres
    ("libretranslate", _via_libretranslate, 4000),
]


def marca_sin_traducir(idioma_original):
    """'[FR] ', '[AR] ', '[EN] ', '[??] ' si el idioma no se detectó."""
    codigo = (idioma_original or "und").upper()
    return f"[{codigo if codigo != 'UND' else '??'}] "


def traducir_con_info(texto, dest="es", idioma_origen=None):
    """Traduce `texto` a `dest` probando las vías en orden.

    Devuelve dict: texto (traducción, u original marcado "[XX] " si todo
    falló), ok (True si se tradujo o ya estaba en `dest`),
    idioma_original (código detectado/declarado, "und" si no se supo),
    idioma (dest si ok, si no el original) y via (qué vía lo tradujo).
    Nunca inventa una traducción.
    """
    if not texto or not texto.strip():
        origen = detectar_idioma(texto or "", idioma_origen)
        return {"texto": texto, "ok": True, "idioma_original": origen,
                "idioma": dest if origen == dest else origen, "via": None}
    origen = detectar_idioma(texto, idioma_origen)
    if origen == dest:
        return {"texto": texto, "ok": True, "idioma_original": origen,
                "idioma": dest, "via": "original"}
    for nombre, fn, max_chars in _VIAS:
        if nombre in _vias_muertas:
            continue
        try:
            partes = [fn(trozo, origen, dest)
                      for trozo in _trocear(texto, max_chars)]
        except Exception as e:
            _log(f"{nombre} falló ({origen}->{dest}): "
                 f"{type(e).__name__}: {e}")
            continue
        if any(p is None for p in partes):
            continue  # vía no configurada / sin modelo para este par
        resultado = " ".join(p.strip() for p in partes).strip()
        # Fase 4: Argos a veces devuelve el texto idéntico (p. ej. en->es
        # con "Star shots over Denmark...") y lo daba por traducido.
        # Si la salida es idéntica a la entrada y hay varias palabras,
        # esa vía no tradujo: se prueba la siguiente (gtx, etc.).
        if resultado and resultado.strip().lower() == texto.strip().lower() and len(texto.split()) > 3:
            _log(f"{nombre} devolvió el texto idéntico ({origen}->{dest}); se prueba otra vía.")
            continue
        # Fase 4: el pivote Argos xx->en->es a veces se queda en inglés
        # (da->en bien, en->es devuelve el inglés tal cual). Si la salida
        # se detecta claramente en otro idioma, no es español: otra vía.
        if resultado and dest == "es" and len(resultado.split()) > 4:
            salida = detectar_idioma(resultado)
            if salida not in ("es", "und"):
                _log(f"{nombre} dejó la salida en {salida}, no en español; se prueba otra vía.")
                continue
        if resultado:
            return {"texto": resultado, "ok": True,
                    "idioma_original": origen, "idioma": dest,
                    "via": nombre}
    _log(f"ninguna vía tradujo {origen}->{dest}; "
         "se conserva el original marcado.")
    return {"texto": marca_sin_traducir(origen) + texto, "ok": False,
            "idioma_original": origen, "idioma": origen, "via": None}


def traducir(texto, dest="es", idioma_origen=None):
    """Traduce `texto` a `dest`; si todo falla, original marcado "[XX] ".

    Compatible con la versión en->es: traducir(texto) y
    traducir(texto, dest="es") siguen funcionando igual.
    """
    return traducir_con_info(texto, dest=dest,
                             idioma_origen=idioma_origen)["texto"]


if __name__ == "__main__":
    for frase in [
        "Scientists discover a new species of frog in the Amazon rainforest.",
        "Les chercheurs ont découvert une nouvelle espèce de grenouille "
        "dans la forêt amazonienne.",
        "Forscher haben eine neue Froschart im Amazonas-Regenwald entdeckt.",
    ]:
        info = traducir_con_info(frase)
        print(f"[{info['idioma_original']}->{info['idioma']} "
              f"vía {info['via']}] {info['texto']}")
