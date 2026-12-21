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



## Expansión 21 dic 2026: más de 1000 fuentes activas
**Activas verificadas: 1026** (1027 entradas, 1 duplicada BBC preexistente retirada) (antes 696; añadidas 331 en esta expansión; lista completa en `fuentes_anadidas_expansion_20261221.json`). Cada añadida respondió 200 con entradas RSS/Atom parseables en petición real el 21 dic 2026; 11 candidatas que fallaron al reverificar se descartaron. Sin periódicos generalistas nuevos, sin paywall, sin entretenimiento/deportes/política. Deduplicado por URL y nombre contra `fuentes.json` y `fuentes_fallidas.json`.
Origen de las añadidas: expansion_america.json 88, sciencedaily_biorxiv_medrxiv 76, secciones_frontiers_nature 67, asia_propia 28, expansion_africa_global.json 19, expansion_europa.json 19, universidades_wp 12, latam_es 10, institutos_conversation 8, physorg_secciones 3, museos 1. Nota honesta: parte del crecimiento son listas de sección/revista de acceso abierto ya confiables (Frontiers, Nature npj/Communications, ScienceDaily, bioRxiv/medRxiv por tema, Phys.org por sección), además de universidades y agencias nuevas por país.

### Activas por país (21 dic 2026)
| País | Fuentes |
|---|---|
| Internacional | 292 |
| Estados Unidos | 91 |
| EEUU | 40 |
| Francia | 39 |
| Alemania | 32 |
| Brasil | 32 |
| Global | 29 |
| Japón | 27 |
| Canadá | 25 |
| Argentina | 22 |
| Reino Unido | 22 |
| Chile | 20 |
| Italia | 20 |
| España | 15 |
| México | 14 |
| Nigeria | 14 |
| India | 13 |
| Colombia | 12 |
| Polonia | 12 |
| Rusia | 12 |
| Australia | 10 |
| Países Bajos | 9 |
| Indonesia | 8 |
| Turquía | 8 |
| Rumanía | 7 |
| Tailandia | 7 |
| Chequia | 6 |
| China | 6 |
| Finlandia | 6 |
| Suecia | 6 |
| Kenia | 6 |
| Grecia | 5 |
| Hungría | 5 |
| Irlanda | 5 |
| Israel | 5 |
| Qatar | 5 |
| Sudáfrica | 5 |
| Sri Lanka | 5 |
| Etiopía | 5 |
| Uganda | 5 |
| Austria | 4 |
| Bélgica | 4 |
| Eslovaquia | 4 |
| Malasia | 4 |
| Nueva Zelanda | 4 |
| Filipinas | 4 |
| Ecuador | 4 |
| Perú | 4 |
| Arabia Saudita | 3 |
| Emiratos Árabes Unidos | 3 |
| Ghana | 3 |
| Noruega | 3 |
| Pakistán | 3 |
| Singapur | 3 |
| Suiza | 3 |
| Egipto | 3 |
| Venezuela | 3 |
| Argelia | 2 |
| Bolivia | 2 |
| Bulgaria | 2 |
| Corea del Sur | 2 |
| Cuba | 2 |
| Dinamarca | 2 |
| Islandia | 2 |
| Kazajistán | 2 |
| Panamá | 2 |
| Paraguay | 2 |
| Taiwán | 2 |
| Senegal | 2 |
| Uruguay | 2 |
| Bangladesh | 2 |
| Baréin | 2 |
| Hong Kong | 2 |
| Omán | 2 |
| Tanzania | 2 |
| Costa de Marfil | 1 |
| El Salvador | 1 |
| Estonia | 1 |
| Lituania | 1 |
| Mozambique | 1 |
| Nicaragua | 1 |
| Portugal | 1 |
| Puerto Rico | 1 |
| Serbia | 1 |
| Botsuana | 1 |
| Albania | 1 |
| Camerún | 1 |
| Irak | 1 |
| Jordania | 1 |
| Benín | 1 |
| Burkina Faso | 1 |
| Libia | 1 |
| Malí | 1 |
| Marruecos | 1 |
| Namibia | 1 |
| Zimbabue | 1 |
| Jamaica | 1 |
| República Dominicana | 1 |
| África | 1 |
| Bangladés | 1 |

### Activas por área (21 dic 2026)
| Área | Fuentes |
|---|---|
| CIENCIA | 691 |
| TECNOLOGÍA | 64 |
| IA | 58 |
| SALUD | 52 |
| BIOLOGÍA | 29 |
| CLIMA | 18 |
| ESPACIO | 17 |
| FÍSICA | 13 |
| CIENCIAS SOCIALES | 12 |
| INTELIGENCIA ARTIFICIAL | 12 |
| ARTES PLÁSTICAS | 8 |
| ARQUITECTURA | 7 |
| COMUNICACIÓN | 6 |
| FILOSOFÍA | 5 |
| PSICOANÁLISIS | 5 |
| MATEMÁTICAS | 4 |
| QUÍMICA | 4 |
| NEUROCIENCIA | 4 |
| PSICOLOGÍA | 4 |
| ANTROPOLOGÍA | 4 |
| BIOTECNOLOGÍA | 4 |
| ENERGÍA | 3 |
| SOCIOLOGÍA | 2 |
| ESTÉTICA | 1 |

### Activas por idioma (21 dic 2026)
| Idioma | Fuentes |
|---|---|
| en | 658 |
| es | 108 |
| fr | 46 |
| pt | 34 |
| de | 33 |
| it | 19 |
| ja | 13 |
| pl | 12 |
| ar | 10 |
| ru | 9 |
| nl | 7 |
| ro | 7 |
| cs | 6 |
| th | 6 |
| tr | 6 |
| zh | 5 |
| fi | 5 |
| el | 5 |
| hu | 5 |
| id | 5 |
| sv | 4 |
| sk | 3 |
| he | 3 |
| no | 3 |
| am | 3 |
| bg | 2 |
| da | 2 |
| is | 2 |
| et | 1 |
| lt | 1 |
| sr | 1 |
| sq | 1 |
| ca | 1 |
| hi | 1 |


### Corrección final expansión 21 dic 2026 (con Asia/Oceanía)

**Activas verificadas finales: 1103** (base 696, añadidas 408, 1 duplicada BBC preexistente retirada). Lista completa de añadidas en `fuentes_anadidas_expansion_20261221.json` (408). Asia/Oceanía aportó 77 tras reverificación (9 descartadas al reverificar).

#### Activas por país, final
| País | Fuentes |
|---|---|
| Internacional | 292 |
| Estados Unidos | 91 |
| Japón | 46 |
| EEUU | 40 |
| Francia | 39 |
| Alemania | 32 |
| Brasil | 32 |
| Global | 29 |
| Canadá | 25 |
| Argentina | 22 |
| Reino Unido | 21 |
| Chile | 20 |
| Italia | 20 |
| India | 17 |
| Indonesia | 16 |
| Filipinas | 16 |
| España | 15 |
| México | 14 |
| Nigeria | 14 |
| Colombia | 12 |
| Polonia | 12 |
| Rusia | 12 |
| Turquía | 12 |
| Tailandia | 11 |
| Australia | 10 |
| Sri Lanka | 10 |
| Malasia | 9 |
| Países Bajos | 9 |
| Rumanía | 7 |
| Chequia | 6 |
| China | 6 |
| Finlandia | 6 |
| Suecia | 6 |
| Kenia | 6 |
| Grecia | 5 |
| Hungría | 5 |
| Irlanda | 5 |
| Israel | 5 |
| Pakistán | 5 |
| Qatar | 5 |
| Sudáfrica | 5 |
| Etiopía | 5 |
| Uganda | 5 |
| Austria | 4 |
| Bélgica | 4 |
| Eslovaquia | 4 |
| Nueva Zelanda | 4 |
| Ecuador | 4 |
| Perú | 4 |
| Arabia Saudita | 3 |
| Corea del Sur | 3 |
| Emiratos Árabes Unidos | 3 |
| Ghana | 3 |
| Noruega | 3 |
| Singapur | 3 |
| Suiza | 3 |
| Taiwán | 3 |
| Egipto | 3 |
| Venezuela | 3 |
| Camboya | 3 |
| Argelia | 2 |
| Bolivia | 2 |
| Bulgaria | 2 |
| Cuba | 2 |
| Dinamarca | 2 |
| Islandia | 2 |
| Kazajistán | 2 |
| Panamá | 2 |
| Paraguay | 2 |
| Senegal | 2 |
| Uruguay | 2 |
| Bangladesh | 2 |
| Baréin | 2 |
| Hong Kong | 2 |
| Irak | 2 |
| Omán | 2 |
| Tanzania | 2 |
| Nepal | 2 |
| Costa de Marfil | 1 |
| El Salvador | 1 |
| Estonia | 1 |
| Lituania | 1 |
| Mozambique | 1 |
| Nicaragua | 1 |
| Portugal | 1 |
| Puerto Rico | 1 |
| Serbia | 1 |
| Botsuana | 1 |
| Albania | 1 |
| Camerún | 1 |
| Jordania | 1 |
| Benín | 1 |
| Burkina Faso | 1 |
| Libia | 1 |
| Malí | 1 |
| Marruecos | 1 |
| Namibia | 1 |
| Zimbabue | 1 |
| Jamaica | 1 |
| República Dominicana | 1 |
| África | 1 |
| Bangladés | 1 |
| Líbano | 1 |
| Maldivas | 1 |
| Myanmar | 1 |
| Palestina | 1 |
| Siria | 1 |
| Vietnam | 1 |

#### Activas por área, final
| Área | Fuentes |
|---|---|
| CIENCIA | 747 |
| TECNOLOGÍA | 76 |
| IA | 59 |
| SALUD | 53 |
| BIOLOGÍA | 30 |
| ESPACIO | 20 |
| CLIMA | 18 |
| FÍSICA | 13 |
| CIENCIAS SOCIALES | 13 |
| INTELIGENCIA ARTIFICIAL | 12 |
| ARTES PLÁSTICAS | 9 |
| ARQUITECTURA | 7 |
| COMUNICACIÓN | 6 |
| FILOSOFÍA | 5 |
| PSICOANÁLISIS | 5 |
| MATEMÁTICAS | 4 |
| QUÍMICA | 4 |
| NEUROCIENCIA | 4 |
| PSICOLOGÍA | 4 |
| ANTROPOLOGÍA | 4 |
| BIOTECNOLOGÍA | 4 |
| ENERGÍA | 3 |
| SOCIOLOGÍA | 2 |
| ESTÉTICA | 1 |
