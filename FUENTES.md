# Proyecto Eureka v2 — Fuentes verificadas (11 dic 2026)

Verificación real, feed por feed, con feedparser. Totales: **122 RSS únicos
que funcionan, 112 que fallan o están vacíos**. El detalle máquina-legible
está en `fuentes.json` (OK) y `fuentes_fallidas.json` (fallan).

## Que funcionan (122) — selección

Ciencia general: PHYS.ORG, ScienceAlert, Science News, Nature, Science
Magazine, New Scientist, Live Science, Popular Science, MIT Technology
Review, WIRED, Ars Technica Science, BBC Science, ScienceDaily (general,
salud, tecnología y 10 temáticos), Smithsonian Ciencia, Quanta Magazine,
Aeon, Nautilus, The Guardian (Ciencia, Tecnología, Medio Ambiente),
The Atlantic Ciencia, NPR Ciencia/Tecnología, El País Ciencia/Tecnología.

Espacio y física: NASA, NASA Imagen del Día, ESA, Space.com, Space News,
Fermilab, arXiv Física Cuántica, arXiv CS AI / CS.LG / CS.CL / CS.RO / Q-Bio,
Frontiers Planetary/Physics.

IA y tecnología: OpenAI News, Google DeepMind, TechCrunch AI, The Verge IA,
ZDNet, IEEE Spectrum (general e IA), GitHub Blog, Microsoft Research, NVIDIA
Blog, Engadget, Gizmodo, Hackaday, Futurism, Singularity Hub.

Salud y neuro: Medical Xpress, Neuroscience News, Nature Medicine, NEJM
(feed viejo, se filtra por fecha), STAT News, KFF Health News, Nature
Biotechnology, Nature Genetics, Genetic Engineering News, PLOS (Biology,
Medicine, Genetics, Computational Biology, ONE), Frontiers (Neuroscience,
AI, Robotics, Medicine).

Universidades: MIT News (vía `news.mit.edu/rss/topic/all` — el `/rss` directo
sale vacío), Harvard Gazette y Harvard Science, Berkeley News, Michigan,
Washington, Georgia Tech, Purdue, Texas Austin, Wisconsin Madison, CONAHCYT.

Psicoanálisis y psicología: American Psychoanalytic Association (última
30 oct 2026), Freud Museum (26 nov 2026), Lacan Quotidien (entradas de
2021 — el filtro de 45 días las descarta), PsyPost, Frontiers Psychology,
Stanford Encyclopedia of Philosophy.

Revistas Nature: Nature Astronomy, Physics, Chemistry, Neuroscience, Energy,
Materials, Communications, Scientific Reports, Nature Reviews Drug Discovery.

## Que fallan (112) — las importantes

UNAM Gaceta, UNAM Ciencia, UNAM DGDC, CINVESTAV, IPN y Tec de Monterrey
(bloqueo/proxy o 404 desde esta VM); Oxford, Cambridge, Imperial, UCL,
ETH Zurich, Max Planck, Sorbona, Leiden, Delft, Karolinska; Yale, Caltech,
Stanford, Princeton, Columbia, U. Chicago, Johns Hopkins, UCLA, UCSF,
Carnegie Mellon; Scientific American, Reuters Science, EurekAlert,
The Conversation, IFLScience, Discover, National Geographic Ciencia,
CERN, American Physical Society, Cell Press, The Lancet, Medical News
Today, NIH, WHO, Agencia SINC, La Jornada Ciencia, American Psychological
Association, Psychology Today. Muchas devuelven 403/404 o cierran la
conexión desde esta VM; no está demostrado que estén muertas en general,
pero el generador las descarta y lo anota en `reporte_generacion.json`.

## Generación del 11–12 dic 2026

- 122 fuentes leídas; 116 aportaron entradas en esta corrida; 3 vacías
  transitorias (GitHub Blog, Neuroscience News, Freud Museum) y 3 con
  error transitorio (Space.com, arXiv CS AI, arXiv CS.LG).
- **150 entradas**, fechas reales **11 y 12 dic 2026**, **145 con imagen
  real** (muestra de 30: 28 cargan por HEAD; 1 da 403 en HEAD, TechCrunch,
  y la página lo sustituye por placeholder neutro). Cero picsum.
- Idioma: 3 en español (El País Ciencia/Tecnología, The Guardian Medio
  Ambiente), 147 en inglés marcadas `[EN]` — la traducción automática
  gratuita estaba bloqueada hoy (MyMemory: cuota agotada 24 h; Google:
  TooManyRequests; LibreTranslate/Google gtx: bloqueados). El generador
  lo intenta en cada corrida y, si falla, conserva el inglés marcado.
- Por área: TECNOLOGÍA 42, SALUD 22, CIENCIA 18, ESPACIO 17,
  INTELIGENCIA ARTIFICIAL 15, BIOLOGÍA 7, PSICOLOGÍA 7, FÍSICA 7,
  BIOTECNOLOGÍA 4, MATEMÁTICAS 3, PSICOANÁLISIS 1, CLIMA 2,
  NEUROCIENCIA 2, QUÍMICA 1, ENERGÍA 1. (Psicoanálisis queda corto:
  APSA publica poco; es un área a reforzar con más fuentes.)

## Segunda fase — 11-12 dic 2026 (traducción y ampliación)

El usuario aprobó: traducir las 150 noticias al español, buscar otras
librerías de traducción, dejar TODAS las fuentes sin borrar ninguna,
agregar universidades de América a Oceanía y más fuentes de
Psicoanálisis, Psicología, Filosofía, Antropología, Sociología,
Comunicación, Estética, Artes Plásticas y Arquitectura.

- **Traducción de hoy:** las 150 entradas de `noticias.json` quedaron en
  español (148 traducidas por Muse, 2 que ya estaban en español),
  sin prefijo `[EN]`, con fechas, enlaces e imágenes reales intactos.
  El original en inglés se guardó en `noticias_en.json`.
- **Librerías probadas (ver TRADUCCION.md):** hoy solo funcionan Argos
  Translate offline (en→es, modelo de 88 MB, sin cuota ni clave) y el
  endpoint `gtx` de Google con reintentos. deep-translator (Google,
  MyMemory, Libre), googletrans, LibreTranslate público, MyMemory
  (cuota 429) y Lingva no funcionan hoy desde esta VM. El generador
  ahora usa la cadena: clave oficial si existe (Azure F0 gratuita,
  2 M caracteres/mes) → Argos → Google gtx → MyMemory → LibreTranslate
  configurado → original marcado `[EN]`.
- **Fuentes:** se probaron 437 URL más. Se añaden **65 fuentes nuevas
  que funcionan** y **137 agrupadas que fallan** (detalle en
  `fuentes_nuevas.json`). Totales ahora: **187 RSS que funcionan**
  (`fuentes.json`) y **249 entradas que fallan** (`fuentes_fallidas.json`,
  247 URL únicas; hay 2 URL repetidas de la primera ronda y se
  conservan, sin borrar ninguna). Total registrado: 436 entradas.
- **Nuevas OK por región:** EEUU 35, Europa 15, México 5,
  Internacional 4, Chile 2, Argentina 1, Brasil 1, Perú 1, Asia 1.
  Canadá, Oceanía y África: 0 nuevas (Toronto, UBC, McGill, Melbourne,
  Sídney, ANU, Auckland y Ciudad del Cabo no respondieron).
- **Nuevas OK por área:** Cultura 15, Ciencia 14, Arquitectura 8,
  Artes Plásticas 8, Filosofía 6, Comunicación 5, Antropología 2,
  Ciencias Sociales 2, Psicoanálisis 2, Sociología 1, Salud 1,
  Tecnología 1. Psicología y Estética: 0 nuevas.
- **Universidades que ahora sí funcionan:** UNAM Ciencia
  (`ciencia.unam.mx/rss`), UAM Boletines y Comunicación, UBA Exactas,
  UNICAMP, PUCP PuntoEdu, Yale News, Cambridge News, Kyoto (en
  japonés) y el repositorio COLMEX. En español también ArchDaily
  México/Chile y Plataforma Arquitectura.
- **Siguen fallando (importantes):** UNAM Gaceta y DGDC, IPN,
  CINVESTAV, Tec de Monterrey, USP (403), U. de Chile, PUC Chile,
  U. Nacional de Colombia, Uniandes, CONICET (410), Stanford News
  (403; entró Stanford Daily), Caltech, Princeton, Columbia, Chicago,
  Johns Hopkins, UCLA, Carnegie Mellon, Oxford, Imperial, UCL,
  ETH Zurich, Max Planck, Sorbona, Tokio, NUS, Seúl, IPA y École de
  la Cause freudienne, Tate, MoMA, Museo del Prado, APA y Psychology
  Today. No está demostrado que esos feeds no existan: puede ser
  bloqueo 403/proxy desde esta VM. Se conservan en
  `fuentes_fallidas.json` para reintentarlas desde GitHub Actions.
- Psicoanálisis suma solo 2 (EFPP e International Psychoanalysis Net);
  con APSA, Freud Museum y Lacan Quotidien son 5 fuentes del área.
