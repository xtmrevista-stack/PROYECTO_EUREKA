#!/usr/bin/env python3
"""
Proyecto Eureka v2 — Generador de noticias de ciencia y tecnología.

Reemplaza a generador_noticias.py (v1, de Gemini), que tenía estos fallos:
  * solo ~20 fuentes reales (decía 160), sin verificarlas;
  * usaba googletrans 4.0.0-rc1 (roto) y spacy (pesado);
  * asignaba un año ALEATORIO 2020-2026 en vez de la fecha real;
  * usaba imágenes aleatorias de picsum.photos, no de la noticia;
  * inventaba resúmenes genéricos cuando el feed no traía texto.

Esta v2, solo feedparser + requests + BeautifulSoup:
  * lee fuentes.json (RSS específicos de ciencia/tecnología/humanidades
    verificados, fase 5 12 dic 2026 (ver FUENTES.md para el total); ver FUENTES.md.
    Las fuentes generalistas retiradas y las que fallan están en
    fuentes_fallidas.json / fuentes_retiradas_fase4.json,
    sin borrar ninguna, para reintentarlas);
  * fecha REAL de publicación (published_parsed / updated_parsed), nunca aleatoria;
  * título y resumen REALES del feed (primeras 2-3 frases, máx. ~450 caracteres,
    limpios de HTML); si no hay resumen real, la entrada se descarta, no se inventa;
  * imagen REAL (media:content, media:thumbnail, enclosure o <img> del resumen;
    si no hay, se intenta og:image del artículo; si tampoco hay, img queda vacía
    y la página muestra un placeholder neutro con el nombre de la fuente);
  * deduplica por enlace; solo noticias de los últimos 45 días; máx. 6 por fuente;
  * traducción MULTILINGÜE al español con cadena de respaldo (ver
    TRADUCCION.md y traductor_fallback.py): el idioma original se toma
    de la fuente si lo declara (campo idioma/idioma_origen/lang en
    fuentes.json, o el language del feed) y si no se detecta por
    escritura (árabe, japonés, chino, ruso...) y palabras frecuentes
    (francés, alemán, neerlandés, portugués, italiano...). Cadena:
    clave oficial si existe en el entorno (Azure/DeepL/Google Cloud) ->
    endpoint gtx de Google sin llave (mejor calidad probada fase 6; si
    da 429 repetido se marca muerto) -> NLLB-200 distilled 600M offline
    (CTranslate2 int8, pivote xx->en->es en el modelo) -> Argos offline
    -> MyMemory -> LibreTranslate configurado. Ver TRADUCCION.md fase 6.
    Cada noticia guarda idioma_original e idioma="es".
    Fase 4: si todo falla, la noticia se DESCARTA de esa corrida;
    ninguna noticia visible queda sin traducir ni marcada "[XX]".
    NUNCA se inventa un resumen ni una traducción. deep-translator y
    googletrans quedaron descartados: hoy devuelven TooManyRequests /
    timeout desde esta VM.

Uso:
    pip install feedparser requests beautifulsoup4
    # Opcional, recomendado para traducir sin cuota: Argos offline
    # (instalación ligera documentada en TRADUCCION.md)
    python3 generador_noticias_v2.py            # escribe noticias.json
    python3 generador_noticias_v2.py --no-og    # sin buscar og:image
    python3 generador_noticias_v2.py --max 120  # límite de entradas
"""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor, as_completed
import html
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser
import requests
from bs4 import BeautifulSoup

BASE = Path(__file__).resolve().parent
FUENTES_JSON = BASE / "fuentes.json"
SALIDA = BASE / "noticias.json"
REPORTE = BASE / "reporte_generacion.json"

VENTANA_DIAS = 45
MAX_POR_FUENTE = 3
MAX_TOTAL = 150
MAX_RESUMEN = 450
# Fase 7: texto completo del artículo para el PDF. Tope por noticia para
# que la traducción diaria siga siendo viable en GitHub Actions
# (~12.000 caracteres ≈ 1.800-2.000 palabras; la mayoría de notas de
# ciencia trae 400-1.000). Si el artículo es más largo se corta en un
# límite de párrafo y se marca texto_completo_truncado=true.
MAX_TEXTO_COMPLETO_CHARS = 12000
MIN_PALABRAS_COMPLETO = 120
# Presupuesto de tiempo para extraer+traducir textos completos; pasado
# ese plazo las noticias restantes quedan solo con resumen (motivo
# "tiempo") en vez de colgar la corrida diaria.
TC_DEADLINE_MIN = float(os.environ.get("EUREKA_TC_DEADLINE_MIN", "40"))
USER_AGENT = "ProyectoEureka/2.0 (+https://github.com/xtmrevista-stack/PROYECTO_EUREKA)"
UA_NAVEGADOR = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 "
                "ProyectoEureka/2.0")

MESES_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

# Términos reales para clasificar área y palabras clave. Solo se usan
# palabras que aparecen de verdad en el título/resumen de la noticia.
REGLAS_AREA = [
    ("PSICOANÁLISIS", ["psychoanal", "psicoanál", "freud", "lacan", "unconscious", "inconsciente", "psychoanalytic association", "asociación psicoanalítica"]),
    ("INTELIGENCIA ARTIFICIAL", ["artificial intelligence", "inteligencia artificial", "machine learning", "deep learning", "large language model", "llm", "chatbot", "generative ai", "neural network", "openai", "deepmind", "anthropic", "gpt"]),
    ("NEUROCIENCIA", ["neuroscience", "neurociencia", "brain", "cerebro", "neuron", "neurona", "cognitive", "cognitiv"]),
    ("BIOTECNOLOGÍA", ["biotech", "biotecnolog", "gene therapy", "terapia génica", "crispr", "genome editing", "edición gen", "mrna", "vaccine", "vacuna", "genetic"]),
    ("ESPACIO", ["space", "espacio", "nasa", "esa", "mars", "marte", "moon", "luna", "exoplanet", "exoplaneta", "telescope", "telescopio", "rocket", "cohete", "satellite", "satélite", "astronaut"]),
    ("FÍSICA", ["quantum", "cuánt", "particle", "partícula", "physics", "física", "fusion", "fusión", "black hole", "agujero negro", "photon", "fotón"]),
    ("QUÍMICA", ["chemistry", "química", "chemical", "químico", "molecule", "molécula", "catalyst", "catalizador"]),
    ("SALUD", ["health", "salud", "medicine", "medicina", "disease", "enfermedad", "cancer", "cáncer", "clinical trial", "ensayo clínico", "drug", "fármaco", "heart", "corazón", "diabetes", "alzheimer"]),
    ("CLIMA", ["climate", "clima", "global warming", "calentamiento", "carbon", "carbono", "emissions", "emisiones", "renewable", "renovable", "ocean", "océano"]),
    ("ENERGÍA", ["energy", "energía", "battery", "batería", "solar", "wind power", "eólica", "nuclear"]),
    ("MATEMÁTICAS", ["mathematics", "matemáticas", "theorem", "teorema", "equation", "ecuación", "algebra", "geometry", "geometría"]),
    ("BIOLOGÍA", ["biology", "biología", "species", "especie", "evolution", "evolución", "ecosystem", "ecosistema", "animal", "plant", "planta", "dna", "adn", "protein", "proteína", "cell", "célula"]),
    ("PSICOLOGÍA", ["psychology", "psicología", "mental health", "salud mental", "depression", "depresión", "anxiety", "ansiedad", "therapy", "terapia", "behavior", "conducta"]),
    ("FILOSOFÍA", ["philosophy", "filosofía", "ethics", "ética", "consciousness", "conciencia"]),
    ("ARQUITECTURA", ["architecture", "arquitectura", "architect", "arquitecto", "building design", "urban design", "diseño urbano"]),
    ("ARTES PLÁSTICAS", ["art exhibition", "exposición de arte", "exhibition", "exposición", "painting", "pintura", "sculpture", "escultura", "museum", "museo", "gallery", "galería de arte", "artist", "artista", "auction", "subasta", "christie", "sotheby", "banksy", "artwork", "obra de arte", "art collection", "colección de arte", "louvre", "smithsonian", "british museum"]),
    ("ANTROPOLOGÍA", ["anthropology", "antropología", "anthropologist", "arqueología", "archaeology", "cultural heritage", "patrimonio cultural"]),
    ("SOCIOLOGÍA", ["sociology", "sociología", "sociologist", "sociólogo", "social inequality", "desigualdad social"]),
    ("LINGÜÍSTICA", ["linguistic", "lingüíst", "semiolog", "semiotic", "semiótic", "semántica", "semantics", "gramática", "grammar", "syntax", "sintaxis", "phonolog", "fonolog", "language acquisition", "adquisición del lenguaje"]),
    ("ARQUEOLOGÍA", ["archaeolog", "arqueolog", "excavation", "excavación", "fossil site", "yacimiento"]),
    ("COMUNICACIÓN", ["communication studies", "ciencias de la comunicación", "media studies", "estudios de medios", "journalism studies", "investigación en comunicación"]),
    ("ESTÉTICA", ["aesthetics", "estética", "aesthetic theory", "teoría estética"]),
    ("TECNOLOGÍA", ["technology", "tecnología", "robot", "chip", "semiconductor", "software", "computer", "computadora", "internet", "smartphone", "quantum comput"]),
]

TERMINOS_CLAVE = [
    "INTELIGENCIA ARTIFICIAL", "AI", "MUSE", "SEGURIDAD", "CLIMA", "ESPACIO", "NASA",
    "SALUD", "CÁNCER", "BIOTECNOLOGÍA", "CRISPR", "GENOMA", "NEUROCIENCIA", "CEREBRO",
    "FÍSICA CUÁNTICA", "ENERGÍA", "ROBÓTICA", "MARS", "MARTE", "EXOPLANETA", "TELÉFONO",
    "PSICOANÁLISIS", "FREUD", "LACAN", "PSICOLOGÍA", "VACUNA", "ALZHEIMER", "DIABETES",
    "OCÉANO", "SOLAR", "BATERÍA", "CHIP", "SEMICONDUCTOR", "SOFTWARE", "MATEMÁTICAS",
    "BIOLOGÍA", "EVOLUCIÓN", "ADN", "PROTEÍNA", "QUÍMICA", "FUSIÓN", "AGUJERO NEGRO",
    "SATÉLITE", "COHETE", "TELESCOPIO", "MEDICINA", "ENSAYO CLÍNICO", "CAMBIO CLIMÁTICO",
    "ARQUITECTURA", "ARTE", "FILOSOFÍA", "ANTROPOLOGÍA", "SOCIOLOGÍA", "COMUNICACIÓN",
    "ESTÉTICA", "MUSEO", "SUBASTA", "BANKSY", "EXPOSICIÓN", "UNIVERSIDAD", "UNAM",
    "DOPAMINA", "ENFERMEDAD", "INVESTIGACIÓN", "DESCUBRIMIENTO", "TRATAMIENTO", "TERAPIA",
    "INVENCIONES", "DESCUBRIMIENTOS", "INNOVACIONES", "AVANCES",
]


def limpiar_texto(raw: str) -> str:
    if not raw:
        return ""
    soup = BeautifulSoup(raw, "html.parser")
    texto = soup.get_text(" ")
    texto = html.unescape(texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    # Quitar coletillas habituales de los feeds ("Read more", "Continue reading"...)
    texto = re.sub(r"(?i)\s*(read more|continue reading|leer más|seguir leyendo|click here).*$", "", texto)
    return texto


def recortar_resumen(texto: str, max_chars: int = MAX_RESUMEN) -> str:
    """Primeras 2-3 frases, máx. ~450 caracteres, cortando en fin de frase."""
    if len(texto) <= max_chars:
        return texto
    # Intentar cortar tras la 2ª o 3ª frase dentro del límite.
    frases = re.split(r"(?<=[.!?])\s+", texto)
    out = ""
    for f in frases:
        if out and len(out) + len(f) + 1 > max_chars:
            break
        out = (out + " " + f).strip()
        if len(frases) >= 2 and out.count(".") >= 1 and len(out) > 180:
            break
    return out or texto[:max_chars].rsplit(" ", 1)[0] + "…"


def extraer_imagen(entry) -> str:
    # 1) media:content / media:thumbnail
    for key in ("media_content", "media_thumbnail"):
        for m in entry.get(key, []) or []:
            url = m.get("url", "")
            if url and url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")):
                return url
            if url:
                return url
    # 2) enclosure de imagen
    for link in entry.get("enclosures", []) or []:
        if (link.get("type") or "").startswith("image") and link.get("href"):
            return link["href"]
    # 3) <img> dentro del resumen/contenido
    for campo in ("summary", "description"):
        if entry.get(campo):
            soup = BeautifulSoup(entry[campo], "html.parser")
            img = soup.find("img")
            if img and img.get("src"):
                return img["src"]
    if entry.get("content"):
        soup = BeautifulSoup(entry["content"][0].get("value", ""), "html.parser")
        img = soup.find("img")
        if img and img.get("src"):
            return img["src"]
    return ""


# ---------------------------------------------------------------- fase 7
# Texto completo: entrar a la página original y extraer el artículo.
# Probado 12 dic 2026 en 20 fuentes reales: trafilatura >= readability
# en palabras útiles en la mayoría (phys.org/ScienceAlert/universidades/
# museos/empresas IA); readability y un respaldo BeautifulSoup cubren
# casos donde trafilatura devuelve poco. Muro de pago / bloqueo: si lo
# extraído es corto o es un teaser, texto_completo_disponible=false y
# NO se inventa el resto; el PDF lleva el resumen con nota honesta.
_BOILERPLATE = [
    "subscribe", "suscríbete", "suscribete", "sign up", "cookie",
    "advertisement", "publicidad", "read more", "leer más", "leer mas",
    "continue reading", "seguir leyendo", "all rights reserved",
    "todos los derechos reservados", "share this", "compartir en",
    "follow us", "síguenos", "siguenos", "newsletter", "boletín",
    "already a subscriber", "ya eres suscriptor", "log in", "iniciar sesión",
    "create an account", "crear una cuenta", "terms of use",
    "privacy policy", "política de privacidad",
]
_PAYWALL = [
    "subscribe to continue", "subscribe to read", "suscríbete para seguir",
    "suscribete para seguir", "this article is for subscribers",
    "artículo exclusivo para suscriptores", "contenido exclusivo para suscriptores",
    "to continue reading", "para seguir leyendo", "register to continue",
    "regístrate para seguir", "registrate para seguir",
]


def _parrafos_limpios(parrafos):
    out, vistos = [], set()
    for par in parrafos or []:
        par = re.sub(r"\s+", " ", html.unescape(str(par or ""))).strip()
        if len(par) < 40:
            continue
        low = par.lower()
        if any(b in low for b in _BOILERPLATE) and len(par) < 220:
            continue
        if low in vistos:
            continue
        vistos.add(low)
        out.append(par)
    return out


def _palabras(parrafos):
    return sum(len(p.split()) for p in parrafos)


def extraer_texto_completo(url):
    """Entra a la URL original. Devuelve dict con parrafos/autor/fecha/
    imagenes/metodo/motivo/http_status. Nunca inventa texto."""
    res = {"parrafos": [], "autor": "", "fecha_articulo": "",
           "imagenes": [], "metodo": "", "motivo": "", "http_status": None}
    try:
        r = requests.get(url, headers={"User-Agent": UA_NAVEGADOR},
                         timeout=15, stream=True)
        res["http_status"] = r.status_code
        if r.status_code != 200:
            res["motivo"] = f"http_{r.status_code}"
            return res
        ctype = (r.headers.get("content-type") or "").lower()
        if ctype and "html" not in ctype and "xml" not in ctype:
            res["motivo"] = "no_html"
            return res
        crudo = b""
        for trozo in r.iter_content(chunk_size=65536):
            crudo += trozo
            if len(crudo) > 3_000_000:
                break
        pagina = crudo.decode(r.encoding or "utf-8", errors="replace")
    except Exception as e:
        res["motivo"] = f"error_red:{type(e).__name__}"
        return res

    low = pagina.lower()
    es_paywall = any(p in low for p in _PAYWALL)

    # 1) trafilatura (XML para conservar párrafos e imágenes)
    try:
        import trafilatura
        xml = trafilatura.extract(pagina, output_format="xml",
                                  include_comments=False,
                                  include_tables=False) or ""
        if xml:
            soup_x = BeautifulSoup(xml, "xml")
            pars = _parrafos_limpios([p.get_text(" ") for p in soup_x.find_all("p")])
            imgs = [g.get("src") for g in soup_x.find_all("graphic") if g.get("src")]
            if _palabras(pars) >= MIN_PALABRAS_COMPLETO:
                res.update(parrafos=pars, imagenes=imgs[:6], metodo="trafilatura")
        meta = trafilatura.extract_metadata(pagina)
        if meta is not None:
            res["autor"] = (getattr(meta, "author", "") or "").strip()
            res["fecha_articulo"] = (getattr(meta, "date", "") or "").strip()
            if getattr(meta, "image", None) and meta.image not in res["imagenes"]:
                res["imagenes"].insert(0, meta.image)
    except Exception:
        pass

    # 2) readability-lxml si trafilatura dio poco
    if not res["parrafos"]:
        try:
            from readability import Document
            doc = Document(pagina)
            soup_r = BeautifulSoup(doc.summary(), "html.parser")
            pars = _parrafos_limpios([p.get_text(" ") for p in soup_r.find_all("p")])
            imgs = [i.get("src") for i in soup_r.find_all("img") if i.get("src")]
            if _palabras(pars) >= MIN_PALABRAS_COMPLETO:
                res.update(parrafos=pars, imagenes=imgs[:6], metodo="readability")
        except Exception:
            pass

    # 3) respaldo BeautifulSoup: <article>/<main> párrafos
    if not res["parrafos"]:
        try:
            soup = BeautifulSoup(pagina, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header",
                             "aside", "form", "noscript"]):
                tag.decompose()
            raiz = soup.find("article") or soup.find("main") or soup.body
            if raiz is not None:
                pars = _parrafos_limpios([p.get_text(" ") for p in raiz.find_all("p")])
                imgs = [i.get("src") for i in raiz.find_all("img") if i.get("src")]
                if _palabras(pars) >= MIN_PALABRAS_COMPLETO:
                    res.update(parrafos=pars, imagenes=imgs[:6], metodo="beautifulsoup")
        except Exception:
            pass

    if not res["parrafos"]:
        res["motivo"] = "paywall" if es_paywall else "texto_corto_o_bloqueo"
    return res


def traducir_parrafos(trad, parrafos, origen, max_chars=MAX_TEXTO_COMPLETO_CHARS):
    """Traduce párrafos agrupados en bloques <=1.500 caracteres (menos
    peticiones a gtx que párrafo a párrafo). Devuelve
    (texto_es, truncado) o (None, truncado) si alguna parte no se
    pudo traducir: nunca se entrega texto a medias sin traducir."""
    elegidos, total, truncado = [], 0, False
    for par in parrafos:
        if total + len(par) + 2 > max_chars:
            truncado = True
            break
        elegidos.append(par)
        total += len(par) + 2
    if origen == "es":
        return "\n\n".join(elegidos), truncado
    bloques, actual = [], ""
    for par in elegidos:
        if actual and len(actual) + len(par) + 2 > 1500:
            bloques.append(actual)
            actual = par
        else:
            actual = (actual + "\n\n" + par) if actual else par
    if actual:
        bloques.append(actual)
    salida = []
    for bloque in bloques:
        texto, ok, _ = trad.traducir_uno(bloque, idioma_origen=origen)
        if not ok or not texto:
            return None, truncado
        salida.append(texto.strip())
    return "\n\n".join(salida), truncado



def og_image(url: str) -> str:
    """Imagen real del artículo (og:image / twitter:image). Solo como respaldo."""
    try:
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=6)
        if r.status_code != 200:
            return ""
        soup = BeautifulSoup(r.text, "html.parser")
        for prop in ("og:image", "twitter:image"):
            tag = soup.find("meta", property=prop) or soup.find("meta", attrs={"name": prop})
            if tag and tag.get("content"):
                return tag["content"]
    except Exception:
        pass
    return ""


# Fase 4: Eureka es solo ciencia, tecnología, descubrimientos,
# invenciones y humanidades. Se descartan deportes, sucesos/policial,
# política general, farándula y mercados aunque vengan en un feed amplio.
# Fase 5: fuera cultura de entretenimiento (cine, TV, series, estrenos,
# celebridades, deportes) aunque venga de una fuente conservada. Lo que
# sí entra de arte: artistas plásticos, museos, exposiciones, patrimonio,
# arqueología y subastas (Banksy, Christie's, Sotheby's...).
TEMAS_EXCLUIDOS = [
    "gaza", "hamás", "hamas", "bombardeo", "ataques israelíes", "ataque aéreo", "muertos en", "indulto", "fiscal general", "tribunal supremo", "juicio", "condena", "sentencia judicial", "partido político", "elecciones", "congreso", "senado", "diputados",
    "arrested", "arrestados", "police said", "policía dijo", "boxing", "boxeo",
    "football match", "partido de fútbol", "world cup", "copa del mundo",
    "tyson fury", "anthony joshua", "game awards", "video game awards",
    "stock market", "bolsa de valores", "election campaign", "campaña electoral",
    "celebrity", "celebrities", "farándula", "illegal mining operation",
    "cinema", "cine", "film festival", "festival de cine", "movie", "película",
    "box office", "taquilla", "streaming series", "serie de televisión",
    "tv series", "actor ", "actress", "actriz", "director de cine", "film director",
    "explotación minera ilegal",
    # cine / TV / series / estrenos
    "christmas movie", "película de navidad", "película navideña", "new movie",
    "movie review", "film review", "reseña de la película", "estreno de la película",
    "film festival", "festival de cine", "box office", "taquilla",
    "tv series", "television series", "serie de televisión", "serie de tv",
    "tv show", "netflix", "hbo", "disney+", "streaming series",
    "season finale", "final de temporada", "new season of", "nueva temporada de",
    "actor ", "actress", "actriz", "starring", "protagonizada por",
    "hockey", "heated rivalry", "romance novel", "novela romántica",
    "bestseller", "best seller", "book club", "club de lectura",
    # deportes
    "champions league", "premier league", "nfl", "nba", "olympic games",
    "juegos olímpicos", "gol de", "goalkeeper", "portero del",
    # entretenimiento de empresas, promociones y avisos (31 dic 2026)
    "se vuelve musical", "becomes a musical", "musical mientras",
    "goes musical", "scam se bacho",
    "dune part", "dune-part", "dune: part", "estiramientos que te ayudarán", "tirarte pedos",
    "le regalará", "regalará una", "free gift", "when you buy",
    "gratis cuando compre", "convocatoria de ponencias", "call for papers",
    "incertidumbre, inteligencia artificial, guerra",
]

TERMINOS_RELEVANCIA = [
    "investig", "research", "estudio", "study", "científ", "scientist",
    "descubr", "discover", "tecnolog", "technology", "innovac", "innovation",
    "invenc", "invent", "avance", "breakthrough", "patente", "patent",
    "prototipo", "prototype", "nuevo método", "new method", "primera vez", "first time",
    "laborator", "experimento", "experiment", "hallazgo", "finding",
    "universidad", "university", "académic", "academic", "revista", "journal",
    "forschung", "wissenschaft", "recherche", "chercheur", "onderzoek",
    "pesquisa", "ricerca", "badania", "naukow", "výzkum", "kutatás",
    "museum", "museo", "exhibition", "exposición", "auction", "subasta",
    "artist", "artista plástico", "painting", "pintura", "sculpture", "escultura",
]
ADMIN_EXCLUIDO = [
    "graduac", "gradúa", "aniversario", "nombramiento", "sala de estudio",
    "aviso sobre", "suspensión temporal", "ceremonia de", "touchdown",
    "casino", "códigos promocionales", "megamansión", "salario mínimo",
    "hipoteca", "precio del petróleo", "compra estrella", "caen de precio",
    "explosiones cerca", "primeros disparos", "bandas sonoras, rap",
    "hoy no circula", "qué autos pueden circular",
]

def es_relevante(texto: str, area_fuente: str) -> bool:
    low = texto.lower()
    if any(p in low for p in ADMIN_EXCLUIDO):
        return False
    if any(p in low for p in TERMINOS_RELEVANCIA):
        return True
    return any(p in low for _, palabras in REGLAS_AREA for p in palabras)

def es_tema_excluido(texto: str) -> bool:
    low = texto.lower()
    return any(p in low for p in TEMAS_EXCLUIDOS)


AREAS_ESPECIFICAS = {
    "PSICOANÁLISIS", "ARQUITECTURA", "ARTES PLÁSTICAS", "ANTROPOLOGÍA",
    "SOCIOLOGÍA", "COMUNICACIÓN", "ESTÉTICA", "FILOSOFÍA",
    "CIENCIAS SOCIALES",
}


def clasificar(texto: str, area_fuente: str) -> str:
    # Las fuentes de humanidades ya vienen bien clasificadas: una nota de
    # ArchDaily es ARQUITECTURA aunque mencione "technology".
    if area_fuente == "CULTURA":
        area_fuente = "ARTES PLÁSTICAS"
    if area_fuente in AREAS_ESPECIFICAS:
        return area_fuente
    low = texto.lower()
    for area, palabras in REGLAS_AREA:
        if any(p in low for p in palabras):
            return area
    return area_fuente or "CIENCIA"


ETIQUETAS_AVANCE = [
    ("INVENCIONES", ["invenc", "invent", "patente", "patent", "prototipo", "prototype"]),
    ("DESCUBRIMIENTOS", ["descubr", "discover", "hallazgo", "finding", "entdeckung", "découverte"]),
    ("INNOVACIONES", ["innovac", "innovation", "avance", "breakthrough", "nuevo método", "new method"]),
]

def palabras_clave(texto: str, area: str) -> str:
    low = texto.lower()
    kws = []
    # Etiquetas de avance cientifico y tecnologico (orden de XTM).
    for etiqueta, raices in ETIQUETAS_AVANCE:
        if any(r in low for r in raices):
            kws.append(etiqueta)
    for term in TERMINOS_CLAVE:
        if term.lower() in low and term not in kws:
            kws.append(term)
    kws = [k for k in kws if k.upper() != (area or "").upper()]
    if not kws:
        kws = ["INVESTIGACIÓN"]
    return ", ".join(kws[:6])


def parece_espanol(texto: str) -> bool:
    low = texto.lower()
    if any(c in texto for c in "áéíóúñ¿¡"):
        return True
    marcas = [" el ", " la ", " de ", " los ", " las ", " una ", " con ", " para ", " por ",
              "científicos", "investigadores", "descubren", "nuevo", "estudio"]
    return sum(1 for m in marcas if m in low) >= 2


class Traductor:
    """Traduce al español con la cadena de respaldo de traductor_fallback.py.

    Orden: clave oficial (Azure/DeepL/Google Cloud) -> Argos offline
    (directo xx->es si hay modelo; si no, pivote xx->en->es) -> Google
    gtx con reintentos -> MyMemory -> LibreTranslate configurado.
    Si todo falla, el texto queda en su idioma original y la noticia se
    marca con su código ("[FR]", "[AR]", "[EN]"...). Nunca se inventa nada.
    """

    def __init__(self):
        self._traducir_con_info = None
        self._detectar = None
        self._cache = {}
        try:
            from traductor_fallback import traducir_con_info, detectar_idioma
            self._traducir_con_info = traducir_con_info
            self._detectar = detectar_idioma
        except Exception as e:
            print(f"  [traductor] traductor_fallback no disponible: {e}",
                  file=sys.stderr)

    def detectar(self, texto: str, idioma_fuente=None) -> str:
        """Idioma original: el declarado por la fuente o el detectado."""
        if self._detectar is not None:
            return self._detectar(texto, idioma_origen=idioma_fuente)
        if idioma_fuente:
            return str(idioma_fuente).strip().lower().split("-")[0]
        return "es" if parece_espanol(texto) else "und"

    def traducir_uno(self, texto: str, idioma_origen=None):
        """Devuelve (texto, ok, idioma_original).

        ok=False si quedó sin traducir (texto = original, sin marca;
        la marca "[XX]" se pone al final, sobre el título).
        """
        if not texto:
            return texto, True, idioma_origen or "und"
        clave = (texto, idioma_origen)
        if clave in self._cache:
            return self._cache[clave]
        if self._traducir_con_info is None:
            resultado = (texto, False, idioma_origen or "und")
        else:
            try:
                info = self._traducir_con_info(
                    texto, dest="es", idioma_origen=idioma_origen)
            except Exception as e:
                print(f"  [traductor] falló: {e}", file=sys.stderr)
                info = {"texto": texto, "ok": False,
                        "idioma_original": idioma_origen or "und"}
            if info["ok"]:
                resultado = (info["texto"].strip(), True,
                             info["idioma_original"])
            else:
                resultado = (texto, False, info["idioma_original"])
        self._cache[clave] = resultado
        return resultado


def fecha_entry(entry):
    for key in ("published_parsed", "updated_parsed"):
        tp = entry.get(key)
        if tp:
            try:
                return datetime(*tp[:6], tzinfo=timezone.utc)
            except Exception:
                pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-og", action="store_true", help="No buscar og:image de respaldo")
    ap.add_argument("--max", type=int, default=MAX_TOTAL)
    ap.add_argument("--dias", type=int, default=VENTANA_DIAS)
    ap.add_argument("--sin-texto-completo", action="store_true",
                    help="No extraer el texto completo (solo resumen)")
    ap.add_argument("--max-texto-chars", type=int,
                    default=MAX_TEXTO_COMPLETO_CHARS)
    args = ap.parse_args()

    fuentes = json.loads(FUENTES_JSON.read_text(encoding="utf-8"))
    hoy = datetime.now(timezone.utc)
    limite = hoy - timedelta(days=args.dias)

    # Descarga en paralelo (707 fuentes: secuencial tardaría demasiado).
    def _descargar(f):
        try:
            r = requests.get(f["url"], headers={"User-Agent": USER_AGENT}, timeout=12)
            r.raise_for_status()
            return f, feedparser.parse(r.content), None
        except Exception as e:
            return f, None, str(e)
    descargadas = []
    with ThreadPoolExecutor(max_workers=32) as ex:
        for fut in as_completed([ex.submit(_descargar, f) for f in fuentes]):
            descargadas.append(fut.result())
    vistos, items = set(), []
    fuentes_ok, fuentes_vacias, fuentes_error = [], [], []
    for f, d, error in descargadas:
        if error or d is None:
            fuentes_error.append({"fuente": f["fuente"], "url": f["url"], "error": error or "sin datos"})
            continue
        if not d.entries:
            fuentes_vacias.append({"fuente": f["fuente"], "url": f["url"]})
            continue
        fuentes_ok.append(f["fuente"])
        n_fuente = 0
        for e in d.entries:
            if n_fuente >= MAX_POR_FUENTE:
                break
            link = (e.get("link") or "").strip()
            if not link or link in vistos:
                continue
            fecha = fecha_entry(e)
            if not fecha or fecha < limite or fecha > hoy + timedelta(days=1):
                continue
            titulo = limpiar_texto(e.get("title", ""))
            resumen_raw = limpiar_texto(
                e.get("summary", "") or e.get("description", "") or
                (e.get("content", [{}])[0].get("value", "") if e.get("content") else "")
            )
            if not titulo or len(resumen_raw) < 40:
                continue
            if f.get("area") == "NOTICIAS GENERALES" or es_tema_excluido(titulo + " " + resumen_raw) or not es_relevante(titulo + " " + resumen_raw, f.get("area", "")):
                continue
            resumen = recortar_resumen(resumen_raw)
            area = clasificar(titulo + " " + resumen, f["area"])
            # Idioma declarado: campo de la fuente si existe (idioma /
            # idioma_origen / lang / language) o el language del feed.
            # Si ninguno lo declara, se detecta al traducir.
            idioma_fuente = (f.get("idioma") or f.get("idioma_origen")
                             or f.get("lang") or f.get("language")
                             or d.feed.get("language") or None)
            vistos.add(link)
            items.append({
                "titulo": titulo,
                "resumen": resumen,
                "resumen_largo": recortar_resumen(resumen_raw, 1200),
                "area": area,
                "palabras_clave": palabras_clave(titulo + " " + resumen, area),
                "fecha": fecha.strftime("%Y-%m-%d"),
                "fecha_texto": f"{fecha.day} {MESES_ES[fecha.month - 1]} {fecha.year}",
                "img": extraer_imagen(e),
                "link": link,
                "fuente": f["fuente"],
                "procedencia": f["fuente"],
                "pais": f.get("pais", "Internacional"),
                "leyenda": area,
                # Provisional hasta traducir: idioma_original se fija con
                # la detección sobre título+resumen; idioma pasa a "es"
                # solo si título Y resumen se tradujeron (o ya eran es).
                "idioma": "es" if parece_espanol(titulo + " " + resumen) else "und",
                "idioma_original": "und",
                "_idioma_fuente": idioma_fuente,
                "_ts": fecha.timestamp(),
            })
            n_fuente += 1

    items.sort(key=lambda x: x["_ts"], reverse=True)
    # Selección equilibrada: ronda por (idioma de fuente, país, área) para
    # mezclar países e idiomas, no solo lo más nuevo en inglés. Fase 4:
    # ya no hay fuentes de noticias generales en fuentes.json.
    # Renovación cada 8 horas: las noticias de la edición anterior pasan
    # al final de su grupo, para que cada corrida traiga noticias nuevas
    # y solo repita si no hay suficientes nuevas.
    enlaces_anteriores = set()
    try:
        if SALIDA.exists():
            for _n in json.loads(SALIDA.read_text(encoding="utf-8")):
                if _n.get("link"):
                    enlaces_anteriores.add(_n["link"])
    except Exception:
        enlaces_anteriores = set()
    PRESTIGIO = ["HARVARD","YALE","CAMBRIDGE","OXFORD","CALTECH","MIT NEWS",
                 "PHYS.ORG","SCIENCEALERT","SCIENCE DAILY","NATURE COMMUNICATIONS",
                 "SCIENTIFIC REPORTS","NASA","ESA ","CERN","CNRS","PRINCETON",
                 "STANFORD","UNAM","AMERICAN PSYCHOANALYTIC","ANTHROPOLOGY NEWS",
                 "FRONTIERS","PLOS","ELIFE","SMITHSONIAN","THE CONVERSATION","SCIENCEDAILY",
                 "EUREKALERT","POPULAR SCIENCE","POPULAR MECHANICS","TECH XPLORE",
                 "MEDICAL XPRESS","NEW ATLAS","ARS TECHNICA"]
    def _prioridad(it):
        anterior = 1 if it.get("link") in enlaces_anteriores else 0
        fuente = (it.get("fuente") or "").upper()
        prestigio = 0 if any(k in fuente for k in PRESTIGIO) else 1
        return (anterior, prestigio)
    # Prioridad por temas (orden de XTM, 17 dic 2026):
    # 1 ciencia y tecnologia, 2 salud, 3 ciencias sociales, 4 bellas artes.
    # Cuotas de la edicion: 60% / 25% / 10% / 5%. Dentro de cada nivel
    # se mezcla por idioma, pais y area, sin repetir la edicion anterior.
    NIVELES = {
        1: {"CIENCIA","TECNOLOGÍA","INTELIGENCIA ARTIFICIAL","INTELIGENCIA ARTIFICIAL (AI)","ESPACIO",
            "FÍSICA","QUÍMICA","MATEMÁTICAS","ENERGÍA","CLIMA","BIOTECNOLOGÍA"},
        2: {"SALUD","BIOLOGÍA","PSICOLOGÍA","NEUROCIENCIA","PSICOANÁLISIS"},
        3: {"CIENCIAS SOCIALES","SOCIOLOGÍA","ANTROPOLOGÍA","HISTORIA",
            "FILOSOFÍA","COMUNICACIÓN","ESTÉTICA","LINGÜÍSTICA","ARQUEOLOGÍA"},
        4: {"ARTES PLÁSTICAS","ARQUITECTURA","LITERATURA"},
    }
    def _nivel(it):
        for n, areas in NIVELES.items():
            if it["area"] in areas:
                return n
        return 3
    total_candidatas = int(args.max * 1.4)
    cuotas = {1: int(total_candidatas * 0.60), 2: int(total_candidatas * 0.25),
              3: int(total_candidatas * 0.10), 4: total_candidatas}
    cuotas[4] = total_candidatas - cuotas[1] - cuotas[2] - cuotas[3]
    seleccion = []
    for nivel in (1, 2, 3, 4):
        grupos = collections.defaultdict(list)
        for it in items:
            if _nivel(it) == nivel:
                grupos[(it.get("_idioma_fuente") or "und", it.get("pais"), it["area"])].append(it)
        for g in grupos.values():
            g.sort(key=lambda x: (_prioridad(x), -x["_ts"]))
        claves = sorted(grupos, key=lambda k: -grupos[k][0]["_ts"])
        meta = cuotas[nivel]
        tomadas = 0
        while tomadas < meta and any(grupos.values()):
            for k in list(claves):
                if grupos[k] and tomadas < meta:
                    it = grupos[k][0]
                    fuente = (it.get("fuente") or "").upper()
                    tope = 3 if any(p in fuente for p in PRESTIGIO) else 2
                    if sum(1 for s in seleccion if (s.get("fuente") or "").upper() == fuente) >= tope:
                        grupos[k].pop(0)
                        continue
                    seleccion.append(grupos[k].pop(0))
                    tomadas += 1
    # Si un nivel no lleno su cuota, se completa con lo que haya,
    # en orden de nivel y fecha, sin repetir enlaces.
    if len(seleccion) < total_candidatas:
        ya = {it["link"] for it in seleccion}
        resto = sorted((it for it in items if it["link"] not in ya),
                       key=lambda x: (_nivel(x), _prioridad(x), -x["_ts"]))
        seleccion.extend(resto[:total_candidatas - len(seleccion)])
    # Mezclar los niveles en proporcion a su cuota, para que el recorte
    # final a 150 conserve 60/25/10/5 y no deje fuera sociales y artes.
    por_nivel = collections.defaultdict(list)
    for it in seleccion:
        por_nivel[_nivel(it)].append(it)
    mezcladas = []
    while any(por_nivel.values()):
        for nivel in (1, 1, 1, 1, 1, 1, 2, 2, 3, 4):
            if por_nivel[nivel]:
                mezcladas.append(por_nivel[nivel].pop(0))
    items = mezcladas

    # og:image de respaldo solo para las seleccionadas sin imagen (máx. 60).
    if not args.no_og:
        sin_img = [it for it in items if not it["img"]][:60]
        for it in sin_img:
            img = og_image(it["link"])
            if img:
                it["img"] = img
            time.sleep(0.2)

    # Traducción multilingüe al español con cadena de respaldo
    # (traductor_fallback.py). El idioma original se detecta UNA vez
    # sobre título+resumen (más fiable que el título solo, que es corto)
    # o se toma del declarado por la fuente, y se pasa al traductor para
    # título y resumen. Solo se marca idioma="es" si AMBOS se tradujeron
    # (o si ya estaban en español); idioma_original siempre se guarda.
    trad = Traductor()
    for it in items:
        origen = trad.detectar(it["titulo"] + " " + it["resumen"],
                               idioma_fuente=it.get("_idioma_fuente"))
        it["idioma_original"] = origen
        if origen == "es":
            it["idioma"] = "es"
            continue
        tit, ok_tit, _ = trad.traducir_uno(it["titulo"], idioma_origen=origen)
        res, ok_res, _ = trad.traducir_uno(it["resumen"], idioma_origen=origen)
        if ok_tit and ok_res and tit and res:
            it["titulo"] = tit
            it["resumen"] = recortar_resumen(res)
            if it.get("resumen_largo") and it["resumen_largo"] != it["resumen"]:
                largo, ok_largo, _ = trad.traducir_uno(it["resumen_largo"], idioma_origen=origen)
                it["resumen_largo"] = recortar_resumen(largo, 1200) if ok_largo else it["resumen"]
            it["palabras_clave"] = it["palabras_clave"].replace("AI", "IA")
            it["idioma"] = "es"
        else:
            it["idioma"] = origen

    # Fase 4: ninguna noticia visible sin traducir. Lo que no se pudo
    # traducir al español se descarta de esta corrida (no se marca
    # "[DA]"/"[HR]"/"[ID]" ni se inventa traducción) y se recorta a --max.
    import re as _re
    _no_latino = _re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\u0400-\u04ff\u0600-\u06ff\u0590-\u05ff\u0900-\u097f\uac00-\ud7af]")
    for it in items:
        if it["idioma"] == "es" and _no_latino.search(it["titulo"]):
            it["idioma"] = it.get("idioma_original") or "und"
    descartadas_sin_traducir = [it for it in items if it["idioma"] != "es"]
    items = [it for it in items if it["idioma"] == "es"][:args.max]

    # Fase 7: texto completo de la noticia para el PDF. Se extrae en
    # paralelo solo de las 150 finales (no de las candidatas) y se
    # traduce en serie con la misma cadena (gtx -> NLLB -> Argos),
    # con tope de caracteres y presupuesto de tiempo.
    tc_inicio = time.time()
    tc_motivos = collections.Counter()
    if args.sin_texto_completo:
        for it in items:
            it.update(texto_completo_es="", texto_completo_disponible=False,
                      texto_completo_palabras=0, texto_completo_truncado=False,
                      autor="", imagenes_articulo=[],
                      extraccion={"metodo": "", "motivo": "desactivado",
                                  "http_status": None, "palabras_original": 0})
            tc_motivos["desactivado"] += 1
    else:
        with ThreadPoolExecutor(max_workers=12) as ex:
            futuros = {ex.submit(extraer_texto_completo, it["link"]): it
                       for it in items}
            for fut in as_completed(futuros):
                it = futuros[fut]
                try:
                    it["_extraccion"] = fut.result()
                except Exception as e:
                    it["_extraccion"] = {"parrafos": [], "autor": "",
                        "fecha_articulo": "", "imagenes": [], "metodo": "",
                        "motivo": f"error:{type(e).__name__}",
                        "http_status": None}
        for n, it in enumerate(items, 1):
            ext = it.pop("_extraccion")
            palabras_orig = _palabras(ext["parrafos"])
            it["autor"] = ext.get("autor", "")
            it["imagenes_articulo"] = ext.get("imagenes", [])[:6]
            it["extraccion"] = {"metodo": ext.get("metodo", ""),
                                "motivo": ext.get("motivo", ""),
                                "http_status": ext.get("http_status"),
                                "palabras_original": palabras_orig,
                                "fecha_articulo": ext.get("fecha_articulo", "")}
            it["texto_completo_es"] = ""
            it["texto_completo_disponible"] = False
            it["texto_completo_palabras"] = 0
            it["texto_completo_truncado"] = False
            if not ext["parrafos"]:
                tc_motivos[it["extraccion"]["motivo"] or "sin_texto"] += 1
                continue
            if time.time() - tc_inicio > TC_DEADLINE_MIN * 60:
                it["extraccion"]["motivo"] = "tiempo"
                tc_motivos["tiempo"] += 1
                continue
            texto_es, truncado = traducir_parrafos(
                trad, ext["parrafos"], it["idioma_original"],
                max_chars=args.max_texto_chars)
            if texto_es:
                it["texto_completo_es"] = texto_es
                it["texto_completo_disponible"] = True
                it["texto_completo_palabras"] = len(texto_es.split())
                it["texto_completo_truncado"] = truncado
                tc_motivos["ok"] += 1
            else:
                it["extraccion"]["motivo"] = "traduccion_fallida"
                tc_motivos["traduccion_fallida"] += 1
            if n % 25 == 0:
                print(f"  [texto completo] {n}/{len(items)} "
                      f"({time.time() - tc_inicio:.0f}s)", file=sys.stderr)
    tc_segundos = round(time.time() - tc_inicio, 1)
    for it in items:
        it.pop("_ts", None)
        it.pop("_idioma_fuente", None)

    SALIDA.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    reporte = {
        "generado": hoy.strftime("%Y-%m-%d %H:%M UTC"),
        "fuentes_totales": len(fuentes),
        "fuentes_con_entradas": len(fuentes_ok),
        "fuentes_vacias": fuentes_vacias,
        "fuentes_error": fuentes_error,
        "entradas": len(items),
        "con_imagen": sum(1 for it in items if it["img"]),
        "en_espanol": sum(1 for it in items if it["idioma"] == "es"),
        "sin_traducir": sum(1 for it in items if it["idioma"] != "es"),
        "descartadas_sin_traducir": len(descartadas_sin_traducir),
        "en_ingles_marcado": sum(1 for it in items if it["idioma"] == "en"),
        "por_idioma_original": {
            cod: sum(1 for it in items if it["idioma_original"] == cod)
            for cod in sorted({it["idioma_original"] for it in items})},
        "rango_fechas": f"{items[-1]['fecha']} a {items[0]['fecha']}" if items else "",
        "por_area": {a: sum(1 for it in items if it["area"] == a)
                     for a in sorted({it["area"] for it in items})},
        "con_texto_completo": sum(1 for it in items if it.get("texto_completo_disponible")),
        "solo_resumen": sum(1 for it in items if not it.get("texto_completo_disponible")),
        "texto_completo_motivos": dict(tc_motivos),
        "texto_completo_palabras_promedio": round(
            sum(it.get("texto_completo_palabras", 0) for it in items)
            / max(1, sum(1 for it in items if it.get("texto_completo_disponible")))),
        "texto_completo_truncadas": sum(1 for it in items if it.get("texto_completo_truncado")),
        "texto_completo_segundos": tc_segundos,
    }
    REPORTE.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(reporte, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
