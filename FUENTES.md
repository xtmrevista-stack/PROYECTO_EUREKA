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
