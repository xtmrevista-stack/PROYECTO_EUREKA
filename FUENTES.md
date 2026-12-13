# Proyecto Eureka — fuentes (fase 5, 12 dic 2026)

**Alcance corregido por el usuario:** solo ciencia, tecnología, descubrimientos, invenciones y humanidades serias. Sin noticias generales, deportes, sucesos, política general, farándula ni **cultura de entretenimiento** (cine, TV, series, estrenos, celebridades, literatura comercial). De arte solo: artistas plásticos, museos, exposiciones, patrimonio, arqueología y subastas (Banksy, Christie's, Sotheby's, etc.). Ya no existe el área CULTURA genérica.

**Total registrado: 2111 fuentes.** Activas y verificadas en `fuentes.json`: **582**. Sin RSS público accesible / retiradas: **1529** en `fuentes_fallidas.json` (registro histórico, no se borra ninguna).

Antes (fase 4): 591 activas, 18 CULTURA. Ahora: **582 activas, 0 CULTURA, 0 NOTICIAS GENERALES**. Retiradas en fase 5: **12** (detalle en `fuentes_retiradas_fase5.json`): LITERARY HUB (la nota de la película navideña de hockey de la foto), ELECTRIC LIT, GUARDIAN LIBROS, GUERNICA, LONDON REVIEW, NEW YORKER CULTURA, NYT ARTES, OPEN CULTURE, PARIS REVIEW BLOG, THE MARGINALIAN, THE MILLIONS, LETRAS LIBRES. El generador además descarta por tema cine/TV/series/estrenos/celebridades/deportes aunque vengan de una fuente conservada.

Renombradas a su área específica: SMITHSONIAN CULTURA → ARTES PLÁSTICAS, SMITHSONIAN HISTORIA e INAH → ANTROPOLOGÍA, JSTOR DAILY / BBC EDUCACIÓN / ROYAL IRISH ACADEMY → CIENCIAS SOCIALES, PUBLIC DOMAIN REVIEW → ESTÉTICA.

## Museos y subastas (fase 5, probados con petición real el 12 dic 2026)

**Con RSS funcionando y activos:** GUGGENHEIM, SMITHSONIAN MAGAZINE (ciencia, arte e historia), INAH (México), FREUD MUSEUM, y prensa de arte/subastas ARTNET NEWS, THE ART NEWSPAPER, HYPERALLERGIC, ARTFORUM, COLOSSAL, GUARDIAN ARTE Y DISEÑO, más los nuevos **ARTNEWS**, **ART REVIEW** e **INVALUABLE SUBASTAS**. Christie's, Sotheby's, Phillips, Bonhams y Banksy entran por Artnet/Art Newspaper/Artnews (en la muestra del 12 dic salió una nota de Sotheby's vía Artnews y exposiciones de museos vía NRC).

**Registrados sin RSS público accesible hoy** (en `fuentes_fallidas.json`, para reintentar, no forzados): BRITISH MUSEUM (403), LOUVRE, SMITHSONIAN INSTITUTION (si.edu), MET MUSEUM (429), MOMA (403), TATE, MUSEO DEL PRADO (403), REINA SOFÍA, CENTRE POMPIDOU, UFFIZI, HERMITAGE, MUSEO NACIONAL DE ANTROPOLOGÍA MX (468; INAH sí activo), CHRISTIE'S, PHILLIPS, BONHAMS, V&A, NATIONAL GALLERY LONDON, RIJKSMUSEUM, MUSEO THYSSEN, MUNAL, MUSEO TAMAYO, MUSEO FRANZ MAYER, WHITNEY, SFMOMA, LACMA. SOTHEBY'S y MACBA tienen RSS pero con el canal vacío (0 entradas) el 12 dic 2026.

Se conservan además: Science, Nature, ScienceAlert, Science News, phys.org, Tech Xplore, Medical Xpress, New Scientist, Live Science, agencias (NASA, ESA, CERN, CNRS, RIKEN, CAS...), empresas de IA (Meta, OpenAI, Mistral, Qwen, Yandex, Stability, DeepMind...; Anthropic registrada sin RSS público), universidades del ranking mundial y fuentes específicas de humanidades/ciencias sociales.

## Activas por área
| Área | Fuentes |
|---|---|
| CIENCIA | 282 |
| TECNOLOGÍA | 61 |
| IA | 57 |
| SALUD | 30 |
| CLIMA | 19 |
| ESPACIO | 16 |
| FÍSICA | 13 |
| INTELIGENCIA ARTIFICIAL | 12 |
| ARTES PLÁSTICAS | 11 |
| CIENCIAS SOCIALES | 10 |
| BIOLOGÍA | 10 |
| ARQUITECTURA | 8 |
| BIOTECNOLOGÍA | 7 |
| FILOSOFÍA | 7 |
| COMUNICACIÓN | 6 |
| NEUROCIENCIA | 6 |
| PSICOLOGÍA | 5 |
| PSICOANÁLISIS | 5 |
| ENERGÍA | 4 |
| ANTROPOLOGÍA | 4 |
| MATEMÁTICAS | 3 |
| QUÍMICA | 3 |
| SOCIOLOGÍA | 2 |
| ESTÉTICA | 1 |

## Activas por idioma
| Idioma | Fuentes |
|---|---|
| en | 388 |
| es | 43 |
| de | 23 |
| fr | 23 |
| it | 16 |
| pt | 11 |
| nl | 11 |
| ru | 9 |
| ja | 7 |
| pl | 7 |
| ro | 6 |
| cs | 5 |
| el | 5 |
| hu | 5 |
| fi | 3 |
| no | 3 |
| sv | 3 |
| bg | 2 |
| zh | 2 |
| da | 2 |
| sk | 2 |
| et | 1 |
| id | 1 |
| is | 1 |
| he | 1 |
| lt | 1 |
| sr | 1 |

## Activas por país
| País | Fuentes |
|---|---|
| Internacional | 174 |
| EEUU | 40 |
| Global | 37 |
| Estados Unidos | 36 |
| Alemania | 23 |
| Francia | 20 |
| Italia | 17 |
| Japón | 16 |
| España | 14 |
| Países Bajos | 12 |
| Reino Unido | 12 |
| Canadá | 11 |
| Rusia | 11 |
| México | 8 |
| Australia | 7 |
| Brasil | 7 |
| Polonia | 7 |
| Argentina | 6 |
| China | 6 |
| India | 6 |
| Rumanía | 6 |
| Chequia | 5 |
| Chile | 5 |
| Grecia | 5 |
| Hungría | 5 |
| Nigeria | 5 |
| Suecia | 5 |
| Austria | 4 |
| Bélgica | 4 |
| Finlandia | 4 |
| Irlanda | 4 |
| Israel | 3 |
| Noruega | 3 |
| Nueva Zelanda | 3 |
| Portugal | 3 |
| Suiza | 3 |
| Bulgaria | 2 |
| Corea del Sur | 2 |
| Cuba | 2 |
| Dinamarca | 2 |
| Emiratos Árabes Unidos | 2 |
| Eslovaquia | 2 |
| Indonesia | 2 |
| Malasia | 2 |
| Singapur | 2 |
| Sudáfrica | 2 |
| Turquía | 2 |
| Arabia Saudita | 1 |
| Argelia | 1 |
| Bolivia | 1 |
| Colombia | 1 |
| Costa de Marfil | 1 |
| El Salvador | 1 |
| Estonia | 1 |
| Ghana | 1 |
| Hong Kong | 1 |
| Islandia | 1 |
| Kazajistán | 1 |
| Lituania | 1 |
| Mozambique | 1 |
| Nicaragua | 1 |
| Pakistán | 1 |
| Panamá | 1 |
| Paraguay | 1 |
| Perú | 1 |
| Puerto Rico | 1 |
| Qatar | 1 |
| Serbia | 1 |
| Tailandia | 1 |
| Taiwán | 1 |

## Fase 7 (12 dic 2026): solo fuentes gratuitas + texto completo + más universidades

**Auditoría paywall de las 582 activas** (petición real a un artículo de cada fuente, extracción trafilatura/readability/BeautifulSoup; detalle en `fase7_auditoria_paywall.json`): 352 con texto completo gratis (≥250 palabras), 52 medio (120-249), 104 corto/teaser, 39 bloqueo anti-bot 401/403/429 (ojo: varios son sitios gratuitos que bloquean bots, p. ej. phys.org/Medical Xpress/Tech Xplore/Smithsonian; se conservan porque para el lector son gratis, y si el bot no puede bajar el texto el PDF lleva resumen con nota), 35 con feed vacío/error ese día.

**Retiradas por pedir dinero / muro de pago: 67** (detalle con auditoría en `fuentes_retiradas_fase7_paywall.json`, registro histórico conservado en `fuentes_fallidas.json`): ABC CIENCIA, ARCHITECTURAL DIGEST, ART REVIEW, ARTFORUM, ASAHI CIENCIA, BIG THINK, CORRIERE SCIENZE, DE VOLKSKRANT WETENSCHAP, DER STANDARD WISSENSCHAFT, EL MUNDO CIENCIA, EL PAÍS CIENCIA, EL PAÍS TECNOLOGÍA, EXPRESSO CIENCIA, FAZ WISSEN, FOCUS ITALIA, JAMA NETWORK, LA VANGUARDIA CIENCIA, LE SCIENZE, LE TEMPS SCIENCES, MIT TECHNOLOGY REVIEW, MUY INTERESANTE, NATURE, NATURE ASTRONOMY, NATURE BIOMEDICAL ENGINEERING, NATURE BIOTECHNOLOGY, NATURE CHEMISTRY, NATURE CLIMATE, NATURE ECOLOGY & EVOLUTION 2, NATURE ENERGY, NATURE GENETICS, NATURE HUMAN BEHAVIOUR 2, NATURE MACHINE INTELLIGENCE 2, NATURE MATERIALS, NATURE MEDICINE, NATURE NEUROSCIENCE, NATURE PHYSICS, NATURE REVIEWS DRUG, NATURE REVIEWS NEUROSCIENCE, NATURE SUSTAINABILITY 2, NAUTILUS, NEJM, NEW SCIENTIST, NEW SCIENTIST NL, NIKKEI ASIA, NRC WETENSCHAP, NYT CIENCIA, NYT TECNOLOGÍA, OBSERVADOR CIENCIA, PHILOSOPHY NOW, PHYSICS WORLD, PNAS, REPUBBLICA SCIENZE, SCIENCE MAGAZINE, SCMP TECNOLOGÍA, SPACE NEWS, SPEKTRUM DER WISSENSCHAFT, SPIEGEL WISSENSCHAFT, STAT NEWS, SUEDDEUTSCHE WISSEN, TECH IN ASIA, THE ART NEWSPAPER, THE ATLANTIC CIENCIA, THE PHILOSOPHERS' MAGAZINE, TROUW WETENSCHAP, WIRED, WIRED ITALIA SCIENZA, WIRED SCIENCE. Nota: Nature Communications y Scientific Reports (NATURE COMPUTING) se conservan porque son acceso abierto gratuito, igual que Frontiers, PLOS, eLife y bioRxiv. Scientific American se verificó (artículo ejemplo extraíble) pero NO se añadió: es revista de suscripción con muro suave. Popular Mechanics sí entró (RSS 200, artículo ejemplo 843 palabras gratis; su feed es general y el filtro de relevancia descarta productos/compras) y Tech Xplore también (gratuito, hermano de phys.org).

**Universidades añadidas en fase 7: 176** (78 América/Europa verificadas de 744 candidatas probadas; 74 Asia/Oceanía/África/Medio Oriente; 24 por sondeo propio). Honestidad: la mayoría de universidades de élite NO expone RSS de noticias accesible (Oxford, Imperial, UCL, ETH, EPFL, Toronto, Tokio, etc. no dieron feed verificable en esta pasada); no se inventaron URLs ni se forzó con fuentes mediocres. Las añadidas son boletines universitarios oficiales gratuitos con RSS reciente y artículo accesible; mezclan investigación con algo de vida institucional y el filtro de relevancia del generador descarta lo administrativo/deportivo.

**Totales fase 7: 691 activas gratuitas** (antes 582; 582 − 67 de pago + 176 universidades + Popular Mechanics + Tech Xplore), 1596 en registro histórico/fallidas, 2287 registradas en total.

Activas por área: CIENCIA 426, IA 57, TECNOLOGÍA 53, SALUD 25, CLIMA 17, ESPACIO 14, FÍSICA 11, INTELIGENCIA ARTIFICIAL 11, CIENCIAS SOCIALES 10, BIOLOGÍA 9, ARTES PLÁSTICAS 8, ARQUITECTURA 7, COMUNICACIÓN 6, FILOSOFÍA 5, PSICOANÁLISIS 5, NEUROCIENCIA 4, PSICOLOGÍA 4, ANTROPOLOGÍA 4, BIOTECNOLOGÍA 4, MATEMÁTICAS 3, ENERGÍA 3, QUÍMICA 2, SOCIOLOGÍA 2, ESTÉTICA 1.

Activas por país (top): Internacional 143, Estados Unidos 66, EEUU 40, Francia 35, Global 29, Alemania 27, Japón 25, Italia 18, Brasil 14, Canadá 13, España 13, Polonia 12, Reino Unido 12, Nigeria 11, Rusia 11, India 10, Australia 9, Países Bajos 9, México 8, Turquía 8, Chile 7, Rumanía 7, Argentina 6, Chequia 6, China 6.

