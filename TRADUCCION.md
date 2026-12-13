# Traducción automática gratuita para Proyecto Eureka — investigación

Fecha de las pruebas: 11–12 de diciembre de 2026, desde esta VM.
Frases de prueba (las mismas en todas las vías):

1. "Scientists discover a new species of frog in the Amazon rainforest."
2. "The new telescope will observe distant galaxies."
3. "A study links sleep and memory."

Volumen real a traducir: `noticias.json` tiene 150 noticias; título+resumen
suman **40.206 caracteres** por corrida. Si el generador corre a diario,
son **≈1,2 millones de caracteres/mes**. Ese número manda al elegir cuota.

## Resultados de hoy (solo lo que devolvió cada prueba)

| Vía | ¿Funciona hoy? | Resultado exacto |
|---|---|---|
| deep-translator `GoogleTranslator` | **NO** | `TooManyRequests` en las 3 frases y también en `translate_batch`. Usa el endpoint web de Google Translate, que bloquea esta IP. |
| deep-translator `MyMemoryTranslator` | **NO** | Ojo: con `source="en"` ni siquiera arranca (`LanguageNotSupportedException`; exige códigos tipo `en-GB`/`es-ES`). Con `en-GB`→`es-ES`: `TooManyRequests` en las 3 (el mensaje de error que muestra la librería es el de Google, reutilizado; la causa real es la cuota de MyMemory, ver abajo). |
| deep-translator `LibreTranslator` | **NO** | `ApiKeyException: You have to pass your api_key!` — la versión actual (1.11.4) exige clave incluso apuntando a una instancia pública con `base_url` y clave vacía. |
| googletrans 4.0.0-rc1 | **NO** | `ReadTimeout` en las 3 frases (timeout por defecto de 5 s contra translate.google.com). Librería sin mantenimiento desde 2020. |
| Argos Translate (offline, en→es) | **SÍ** | Las 3 frases correctas: «Los científicos descubren una nueva especie de rana en la selva amazónica.», «El nuevo telescopio observará galaxias distantes.», «Un estudio vincula el sueño y la memoria.» Primera llamada 3,6 s (carga del modelo), siguientes 0,2–0,3 s. |
| LibreTranslate API pública sin clave | **NO** | Timeout de lectura (25 s) en las 4 instancias probadas: libretranslate.com, translate.argosopentech.com, libretranslate.de, translate.terraprint.co. Además libretranslate.com hoy exige clave de pago. |
| MyMemory API directa (requests) | **NO hoy** | HTTP **429** en las 3: `MYMEMORY WARNING: YOU USED ALL AVAILABLE FREE TRANSLATIONS FOR TODAY`. Cuota anónima por IP agotada (la IP de esta VM es compartida). |
| translate-python (`translate`) | **NO hoy** | HTTP 429: por dentro llama a la misma API de MyMemory. No aporta nada nuevo. |
| Google endpoint `gtx` directo (translate.googleapis.com/translate_a/single?client=gtx) | **SÍ, intermitente** | Primera petición 429; con pausa de 3 s, 4 de 4 siguientes HTTP 200 con traducción correcta. En otra tanda: 429, 200, 200. Es el endpoint no oficial que usa el traductor del navegador; sin clave, pero con límite por IP y sin garantía. |
| Lingva Translate (lingva.ml) | **NO** | HTTP 403 en las 3 frases. |
| Helsinki-NLP MarianMT (`opus-mt-en-es`, transformers) | No probado (solo evaluado) | Modelo `pytorch_model.bin` = **312 MB** (repo completo 938 MB con variantes TF/Flax), más `transformers` + `torch` (varios GB instalados). Calidad buena (BLEU 54,9 según su tarjeta), pero mucho más pesado que Argos para el mismo trabajo. No se descargó. |

### Peso real de Argos (medido)

- `pip install argostranslate` completo **no cupo en /tmp** (tmpfs de 512 MB):
  `OSError: [Errno 28] No space left on device`. La causa: arrastra
  `stanza` + `torch` + `spacy` (varios GB). En un runner de GitHub Actions
  sí cabe, pero la instalación es lenta.
- Instalación ligera que sí funcionó aquí (244 MB en disco):
  `pip install --no-deps argostranslate ctranslate2 sentencepiece minisbd onnxruntime filelock`,
  con `ARGOS_CHUNK_TYPE=MINISBD` y un *stub* vacío de `stanza` solo para
  satisfacer el `import stanza` incondicional de `argostranslate/sbd.py`.
  Es un truco frágil ante futuras versiones; documentado en
  `traductor_fallback.py`.
- Modelo en→es: descarga de **87,5 MB** (`translate-en_es-1_0.argosmodel`,
  4,9 s desde esta VM), 93 MB instalado.

## Tabla comparativa

| Opción | Gratis | Sin clave | Offline | Cuota | Fiabilidad | Peso | Calidad en→es |
|---|---|---|---|---|---|---|---|
| **Argos Translate** | Sí | Sí | **Sí** | Sin límite | Alta (no depende de red ni IP) | 244 MB ligero / varios GB completo + modelo 88 MB | Buena (idéntica a Google en las 3 frases) |
| Google `gtx` directo | Sí | Sí | No | Límite por IP no publicado; 429 ocasional | Media: funciona con reintentos y pausa; endpoint no oficial, puede cerrarse | 0 (solo `requests`) | Muy buena |
| MyMemory API | Sí | Sí (anónimo) | No | Anónimo: cuota diaria pequeña por IP (hoy agotada). Con email registrado (`de=`) sube ~10× | Media-baja en IP compartida | 0 | Variable (memoria de traducciones + MT) |
| LibreTranslate público | Parcial | Ya no en libretranslate.com | No (o sí, autoalojado) | Según instancia | Baja hoy (timeouts) | 0 (o servidor propio) | Buena (es Argos por dentro) |
| deep-translator Google/MyMemory/Libre | Sí | Sí | No | La de cada servicio | Baja hoy (429 / exige clave) | Ligero | La de cada servicio |
| googletrans 4.0.0-rc1 | Sí | Sí | No | La de Google web | Baja (timeout, sin mantenimiento) | Ligero pero con `httpx` antiguo | Muy buena cuando responde |
| MarianMT Helsinki-NLP | Sí | Sí | Sí | Sin límite | Alta | Modelo 312 MB + torch/transformers (GB) | Buena |
| **Azure Translator F0** (con clave) | Sí | No (clave gratuita) | No | **2 M caracteres/mes, sin caducidad** | Alta (API oficial) | 0 | Muy buena |
| Google Cloud Translation (con clave) | Sí | No | No | 500.000 caracteres/mes (crédito de 10 $) | Alta | 0 | Muy buena |
| DeepL API (con clave) | Parcial | No | No | Cuentas Free antiguas: 500.000/mes. Cuentas nuevas: plan Developer, 1 M de caracteres **una sola vez**, sin reinicio mensual | Alta | 0 | Excelente en español |

Con ≈1,2 M caracteres/mes, de las APIs oficiales gratuitas solo **Azure F0
(2 M/mes)** cubre el volumen diario completo. Google Cloud y DeepL
(500.000/mes) cubrirían unos 12 días al mes.

## Cadena de respaldo recomendada (orden de intento)

Implementada en `traductor_fallback.py`:

1. **Clave oficial si existe en el entorno** (`AZURE_TRANSLATOR_KEY` +
   `AZURE_TRANSLATOR_REGION`, o `DEEPL_API_KEY`, o
   `GOOGLE_TRANSLATE_API_KEY`): API oficial, sin sorpresas de IP.
2. **Argos Translate** si está instalado: offline, sin cuota, determinista.
   Es la vía principal recomendada para GitHub Actions.
3. **Google `gtx` directo** con pausa entre peticiones y reintentos con
   espera creciente ante 429: hoy funciona así desde esta VM.
4. **MyMemory API directa**: respaldo cuando su cuota diaria lo permita
   (en el runner de Actions la IP será otra; si se registra un email en
   `MYMEMORY_EMAIL`, la cuota sube).
5. **LibreTranslate** solo si se configura `LIBRETRANSLATE_URL` (instancia
   propia o con clave); las públicas hoy no responden.
6. Si todo falla: se devuelve el texto original marcado con `[EN] `
   (igual que hace hoy el generador). Nunca se inventa una traducción.

Consejos de uso con el volumen de Eureka: traducir solo título y resumen,
cachear por hash del texto (las noticias se repiten entre corridas) y
mantener la pausa de ~1–3 s entre peticiones a `gtx` para no provocar 429.

## Qué haría falta en GitHub Actions

### Opción A (recomendada): Argos en el runner, sin claves

En el workflow, antes de ejecutar el generador:

```yaml
- uses: actions/cache@v4
  with:
    path: |
      ~/.cache/pip
      ~/.local/share/argos-translate
      ~/.local/cache/argos-translate
    key: argos-en-es-v1
- name: Instalar Argos Translate (ligero) y modelo en->es
  run: |
    pip install --no-deps argostranslate ctranslate2 sentencepiece minisbd onnxruntime filelock requests
    python - <<'EOF'
    import os, sys, types
    sys.modules.setdefault("stanza", types.ModuleType("stanza"))
    os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"
    from argostranslate import package, translate
    if not any(l.code == "en" for l in translate.get_installed_languages()):
        package.update_package_index()
        pkg = next(p for p in package.get_available_packages()
                   if p.from_code == "en" and p.to_code == "es")
        package.install_from_path(pkg.download())
    EOF
```

Con la caché, la descarga de 88 MB y la instalación solo ocurren la
primera vez. Si el truco del *stub* de `stanza` dejara de funcionar en una
versión futura, la alternativa es `pip install argostranslate` completo
(el runner tiene disco de sobra; solo tarda más la primera vez).

### Opción B: clave gratuita de Azure Translator (2 M caracteres/mes)

1. Crear cuenta gratuita en Azure y un recurso «Translator» en el nivel
   **F0 (gratis, 2 M caracteres/mes, sin caducidad)**.
2. Copiar la clave y la región del recurso.
3. En GitHub: *Settings → Secrets and variables → Actions* crear
   `AZURE_TRANSLATOR_KEY` y `AZURE_TRANSLATOR_REGION`.
4. En el workflow pasarlas como variables de entorno al generador;
   `traductor_fallback.py` las detecta y usa Azure primero.

### Opción C: clave de Google Cloud o DeepL (500.000 caracteres/mes)

Mismo patrón de secreto (`GOOGLE_TRANSLATE_API_KEY` o `DEEPL_API_KEY`),
pero la cuota no cubre el mes completo a ritmo diario; serviría como
respaldo de calidad, no como vía única. Ojo con DeepL: las cuentas nuevas
ya no reciben 500.000/mes renovables, sino 1 M de caracteres una sola vez.

## Conclusión en una frase

Hoy solo funcionan de verdad **Argos offline** (sin cuota ni clave, modelo
de 88 MB) y el **endpoint `gtx` de Google con reintentos**; la cadena
recomendada es clave oficial si existe → Argos → gtx → MyMemory →
LibreTranslate configurado → original marcado `[EN]`.

---

# Fase 3: traducción multilingüe (fr, de, nl, ar, ja, zh, ru, pt, it, ko, hi...)

Fecha de las pruebas: 11 de diciembre de 2026 (noche), desde esta VM.
Esto amplía lo de arriba, que era solo inglés→español. La cadena de
respaldo es la misma, pero ahora sirve para cualquier idioma de origen.

## La idea, en simple

1. **¿En qué idioma viene la noticia?** Primero se mira si la fuente lo
   declara (campo `idioma`/`idioma_origen`/`lang` en `fuentes.json`, o el
   `language` del feed). Si no, se detecta solo:
   - por la **escritura**: letras árabes→árabe, kana→japonés, han→chino,
     cirílico→ruso (o ucraniano si trae ї/є/ґ), hangul→coreano,
     devanagari→hindi, hebreo, griego, tailandés, bengalí...
   - por **palabras frecuentes y acentos** en alfabeto latino: francés,
     alemán, neerlandés, portugués, italiano, español, inglés, catalán,
     gallego, sueco, danés, noruego, finés, polaco, checo, rumano,
     turco, indonesio, etc.
   - Si no se sabe, queda `und` (indeterminado) y lo intentan las vías
     que autodetectan (Google gtx con `sl=auto`, Azure/Google/DeepL/
     Libre sin origen). Argos y MyMemory se saltan: necesitan el código.
2. **Traducir al español** con la misma cadena: clave oficial si existe
   → Argos offline → Google gtx (`sl=<idioma>` o `sl=auto`) → MyMemory
   (`langpair=xx|es`) → LibreTranslate configurado → original marcado
   con su código: `[FR]`, `[AR]`, `[JA]`, `[EN]`, `[??]` si ni el
   idioma se detectó. Nunca se inventa una traducción.
3. Cada noticia guarda **`idioma_original`** (p. ej. `"fr"`) y, si se
   tradujo, **`idioma: "es"`**. Si no se pudo, `idioma` queda con el
   código original y el título lleva la marca `[XX]`.

## Qué modelos Argos existen de verdad (índice consultado, no supuesto)

El índice oficial de paquetes Argos tiene **100 paquetes**. Directos a
español solo existen **`en->es`** y **`pt->es`**. Para francés, alemán,
neerlandés, árabe, japonés, chino, ruso, italiano, coreano, hindi y
demás existe `xx->en`, así que la ruta es **pivote `xx->en->es`**:
se traduce dos veces (primero al inglés, luego al español). Funciona,
pero cada paso puede perder o torcer algo (ver ejemplos abajo).

Modelos que el código descarga **solo cuando hacen falta**, una vez, a
la caché `~/.local/share/argos-translate/packages` (71–166 MB cada uno
instalado; los 12 de la prueba suman 1,3 GB). Se puede apagar la
descarga automática con `ARGOS_AUTO_INSTALAR=0`. En GitHub Actions
conviene cachear esa carpeta (como en la Opción A de arriba) para no
redescargar en cada corrida; la primera corrida con un idioma nuevo
tardará lo que tarde su modelo (en la prueba, 24–117 s por idioma
incluida la descarga; ya en caché, 1,5–3,1 s por frase con pivote).

Nota de entorno: en esta VM Argos no estaba instalado en el Python del
sistema; se instaló ligero (sin stanza/torch, como arriba) en el venv
`~/.local/share/proyecto-eureka/venv`. El generador usa Argos si el
Python que lo ejecuta lo tiene; si no, la cadena sigue con gtx, etc.

## Prueba real: misma frase científica en 13 idiomas

Frases escritas para esta prueba (mismo contenido: «Científicos
descubrieron una nueva especie de rana en la selva amazónica y el nuevo
telescopio observará galaxias lejanas»), sin decirle el idioma al
traductor: detección + traducción, todo vía Argos offline.

| Idioma | ¿Detectado bien? | Ruta | Salida exacta en español |
|---|---|---|---|
| Inglés (en) | Sí | directo en->es | Los científicos han descubierto una nueva especie de rana en la selva amazónica, y el nuevo telescopio observará galaxias distantes. |
| Español (es) | Sí | ya estaba en español | (sin cambios) |
| Francés (fr) | Sí | pivote fr->en->es | Los investigadores han descubierto una nueva especie de rana en el bosque amazónico y el nuevo telescopio observará galaxias distantes. |
| Alemán (de) | Sí | pivote de->en->es | Los investigadores han descubierto un nuevo **diagrama de ranas** en la selva amazónica, y el nuevo telescopio observará galaxias distantes. |
| Neerlandés (nl) | Sí | pivote nl->en->es | Los investigadores han descubierto una nueva especie de rana en la selva amazónica y el nuevo telescopio **detectará** galaxias distantes. |
| Árabe (ar) | Sí | pivote ar->en->es | Los científicos descubrieron un nuevo tipo de rana en la selva amazónica, y el nuevo telescopio estará viendo galaxias distantes. |
| Japonés (ja) | Sí | pivote ja->en->es | Los científicos **descubrirán** nuevas especies de **guirrones** en la selva amazónica y el nuevo telescopio observará la galaxia distante. |
| Chino (zh) | Sí | pivote zh->en->es | Los científicos han descubierto una nueva especie de ranas en la selva amazónica, y nuevos telescopios observarán galaxias distantes. |
| Ruso (ru) | Sí | pivote ru->en->es | Los científicos han descubierto una nueva especie de rana en la selva amazónica, y un nuevo telescopio observará galaxias distantes. |
| Portugués (pt) | Sí | **directo pt->es** | Los científicos descubrieron una nueva especie de sapo en la selva amazónica y el nuevo telescopio observará galaxias lejanas. |
| Italiano (it) | Sí | pivote it->en->es | Los científicos han descubierto un nuevo tipo de rana en el bosque amazónico y el nuevo telescopio observará galaxias distantes. |
| Coreano (ko) | Sí | pivote ko->en->es | Los científicos encontraron una nueva especie de rana en **Amazon Rainforest**, y nuevos telescopios verán la galaxia lejana. |
| Hindi (hi) | Sí | pivote hi->en->es | Los científicos han descubierto una nueva especie de rana en la selva amazónica y nuevos telescopios observarán galaxias distantes. |

Resultado: **13 de 13 detectados y traducidos** (el español quedó tal
cual). También se probaron títulos cortos en fr/de/nl/es/en/pt/it/ko/hi
(detección correcta en los 9) y el fallo total simulado: el original
queda marcado `[FR]`, `[AR]` o `[??]`, sin inventar nada.

## Limitaciones honestas

- **El pivote por inglés a veces tuerce el sentido**: «Froschart»
  (especie de rana) salió «diagrama de ranas» en alemán y «gráfico de
  ranas» en otra frase; en japonés «rana» salió «guirrones» (palabra
  inventada por el modelo) y el tiempo verbal cambió a futuro; en
  coreano quedó un trozo sin traducir («Amazon Rainforest»). Para
  titulares de ciencia se entiende casi todo, pero no es calidad de
  traductor humano ni de DeepL/Google con clave.
- **La detección en textos muy cortos puede fallar** entre idiomas
  parecidos (es/pt/ca/gl, da/nb, id/ms). Por eso el generador detecta
  sobre título+resumen juntos y, si la fuente declara su idioma, ese
  manda. Ante la duda el detector devuelve `und` en vez de adivinar.
- Cirílico sin letras distintivas se asume ruso (podría ser búlgaro,
  serbio, macedonio o kazajo); escritura árabe sin letras persas/urdu
  se asume árabe. Si la fuente declara el idioma, no hay problema.
- Cada idioma nuevo con Argos cuesta una descarga única de ~71–166 MB
  y ~1,5–3 s por frase con pivote en esta VM: con muchas fuentes de
  muchos países, la primera corrida será lenta y la caché pesará
  varios GB si se acumulan decenas de idiomas. Solo se descarga el
  modelo del idioma que de verdad aparece.
- Las vías con clave (Azure/DeepL/Google) y gtx/MyMemory quedaron
  generalizadas a cualquier origen en el código, pero en esta prueba
  no se ejercitaron con idiomas distintos del inglés (no hay claves en
  el entorno y Argos respondió primero). Su comportamiento multilingüe
  es el documentado por cada API, no medido aquí.

Nota fase 3: algunos modelos Argos necesitan `sacremoses>=0.0.53,<0.2` en la instalación ligera; sin él fallan da/id y otros. Añadirlo al workflow junto a argostranslate.

## Fase 4 (12 dic 2026): ninguna noticia sin traducir

- Argos sí tiene modelos da->en e id->en (vía pivote a español); no tiene
  modelo de croata (hr) en su índice, así que hr va por la cadena de
  respaldo (Google gtx en la prueba) y, si todo falla, se descarta.
- Corrección: el pivote Argos a veces se quedaba en inglés
  (da->en bien, en->es devolvía el inglés idéntico, p. ej. el título
  danés de Videnskab.dk de la foto del usuario). Ahora
  `traductor_fallback.py` rechaza salidas idénticas a la entrada y
  salidas detectadas claramente en otro idioma que no sea español, y
  prueba la siguiente vía. Prueba: «Stjerneskud over Danmark...» ->
  «Estrellas fugaces sobre Dinamarca: observe cómo baila la lluvia de
  meteoritos Gemínidas en el cielo nocturno» (vía gtx tras Argos).
- El generador ya no marca `[DA]`/`[HR]`/`[ID]`: si título o resumen no
  se pueden traducir al español, la noticia se descarta de esa corrida.
  Se seleccionan candidatas de más (1,4×) para seguir llegando a 150.

## Fase 6 (12 dic 2026): mejorar la calidad — DeepL, NLLB y demás opciones

El usuario notó traducciones malas y pidió revisar DeepL y otras opciones.
Volumen Eureka: 150 títulos+resúmenes ≈ 40–60 mil caracteres/día
≈ 1,2–1,8 millones/mes. Eso manda: una cuota gratis mensual menor que
eso no alcanza sola.

### Cuotas gratis verificadas en web (12 dic 2026)

| Opción | Gratis real | ¿Llave/cuenta? | ¿Alcanza para Eureka? |
|---|---|---|---|
| **DeepL API** | OJO, cambió: el plan nuevo **Developer da 1.000.000 de caracteres UNA SOLA VEZ, no se renueva** (support.deepl.com, "DeepL API plans", consultado 12 dic 2026). El viejo API Free de 500.000/mes ya no acepta altas nuevas. | Sí, cuenta DeepL | No como solución permanente: 1 millón total ≈ menos de un mes de Eureka. Después, Growth de pago. |
| **Azure Translator F0** | **2.000.000 caracteres/mes, gratis permanente** (verificado nov–dic 2026 en varias fuentes contra la página de precios de Azure) | Sí, cuenta Azure (tarjeta para verificar identidad) | **Sí, es la única cuota gratis mensual que cubre Eureka entero** (1,2–1,8 M/mes). |
| **Google Cloud Translation** | 500.000 caracteres/mes gratis, luego $20/millón | Sí, cuenta Google Cloud con facturación/tarjeta | No sola: cubre ~1/3 del mes. |
| LibreTranslate público | Sin clave no respondió (pruebas fase 2); libretranslate.com exige clave de pago. Autoalojado usa modelos Argos: misma calidad que Argos. | — | No mejora calidad. |
| MyMemory | Cuota diaria por IP, agotada en pruebas (429) | No | No. |

### Modelos locales sin llave, probados/comparados

| Modelo | Calidad | Idiomas → español | Tamaño / velocidad CPU | Licencia |
|---|---|---|---|---|
| **NLLB-200 distilled 600M (Meta), CTranslate2 int8** | Buena; ver prueba abajo | 200 idiomas. Directo xx→es débil en pares raros; pivote xx→en→es en el mismo modelo, excelente en la prueba | ~620 MB en caché; ~1,7–3,9 s/frase en esta VM (1,5 CPU), el doble con pivote | CC-BY-NC 4.0 (no comercial) |
| Argos (actual) | Regular; pivote xx→en→es, errores como ja "rana"→"guirrones"; no tiene croata | Directo solo en→es y pt→es | ~90 MB/modelo, 0,2–0,3 s/frase | MIT / modelos CC |
| MarianMT/OPUS-MT Helsinki-NLP | Parecida a Argos (Argos se basa en OPUS-MT) | Un modelo por par (~300 MB c/u); habría que bajar decenas | Rápido, <0,15 s/frase | CC-BY/Apache |
| MADLAD-400 3B (Google) | Muy buena, comparable a NLLB 3.3B | 400+ idiomas, directo | ~1,65 GB int8, 1–3 s/frase o más; pesado para Actions diario | Apache 2.0 |
| Bergamot (Mozilla) | Parecida a OPUS-MT, pensado para navegador | Pocos pares | Ligero | MPL |
| SeamlessM4T v2 (Meta) | Buena, pero es voz+texto, 2,3B, ~5 GB | ~100 idiomas texto | Pesado para esto | CC-BY-NC |

### Prueba real (12 dic 2026, 10 frases, misma frase "nueva especie de rana…")

En en/fr/zh/ru/ar todos acertaron. Diferencias concretas:

- **de** "eine neue Froschart": Argos ✓ "nueva especie de rana";
  NLLB directo ✗ "un nuevo **helado**"; NLLB pivote ✓; Google gtx ✓.
- **nl** "een nieuwe kikkersoort": Argos ✓; NLLB directo ✗ "nueva
  especie de **cucaracha**"; NLLB pivote ✓; gtx ✓.
- **da** "Se meteorsværmen Geminiderne danse": Argos falló (dependencia);
  NLLB directo ✗ "Ver el **parásito** de meteoros"; NLLB pivote ✓
  "Vea la lluvia de meteoros…"; gtx ✓ mejor: "observe cómo baila la
  lluvia de meteoritos Gemínidas".
- **ja**: Argos ✗ "nuevas especies de **guirrones**"; NLLB directo y
  pivote ✓; gtx ✓.
- **hr**: Argos ✗ no tiene modelo croata; NLLB directo y pivote ✓; gtx ✓.
- **Google gtx (sin llave) fue el mejor en las 10**, pero es un endpoint
  no oficial con límite por IP (429 ocasional en fases anteriores).

### Cadena nueva (fase 6, en traductor_fallback.py)

1. API con llave si existe en secrets: Azure → DeepL → Google Cloud.
2. **Google gtx sin llave** (mejor calidad probada; si da 429 repetido
   se marca muerta en esa corrida y sigue la cadena).
3. **NLLB-200 distilled 600M offline** (CTranslate2 int8, pivote
   xx→en→es dentro del modelo; sin cuota ni llave; ~620 MB en caché).
4. Argos offline (respaldo rápido).
5. MyMemory → LibreTranslate configurado. Si todo falla, la noticia
   se descarta (fase 4): ninguna visible sin traducir.

En GitHub Actions diario cabe: gtx resuelve la mayoría en minutos;
si su IP es bloqueada, NLLB traduce todo offline (más lento, decenas
de minutos en el peor caso, dentro del límite de 6 h de Actions).
El modelo NLLB se guarda en actions/cache (ver workflow local).

### Cómo obtener una llave gratis (opcional, mejora a calidad comercial)

La llave NUNCA se comparte en chat: va directo en GitHub Secrets
(repo PROYECTO_EUREKA → Settings → Secrets and variables → Actions →
New repository secret).

**Azure (recomendada: 2 millones/mes gratis, cubre Eureka):**
1. Crear cuenta en azure.microsoft.com (pide tarjeta para verificar,
   no cobra en el nivel F0).
2. En el portal de Azure, crear un recurso "Translator" y elegir el
   nivel de precios **Free F0**.
3. En el recurso, "Keys and Endpoint": copiar KEY 1 y la región.
4. En GitHub Secrets crear `AZURE_TRANSLATOR_KEY` y
   `AZURE_TRANSLATOR_REGION` con esos valores.

**DeepL (1 millón una sola vez, no se renueva):**
1. Crear cuenta en deepl.com y elegir el plan API **Developer** (gratis).
2. En la cuenta, pestaña de claves API, copiar la clave.
3. En GitHub Secrets crear `DEEPL_API_KEY`. Al agotarse el millón,
   la cadena sigue sola con gtx/NLLB/Argos.

**Google Cloud (500.000/mes):** crear proyecto en console.cloud.google.com,
activar Cloud Translation API y facturación, crear clave API y guardarla
como secreto `GOOGLE_TRANSLATE_API_KEY`.

## Fase 7: traducción del texto completo

El generador entra a la página original de cada una de las 150 noticias, extrae el artículo completo (trafilatura, respaldo readability-lxml y BeautifulSoup) y lo traduce por bloques de párrafos (≤1.500 caracteres por bloque, misma cadena gtx → NLLB pivote → Argos). Tope: 12.000 caracteres por noticia (si es más larga se marca truncada). Presupuesto de tiempo de la fase de texto completo: 40 minutos por defecto (`EUREKA_TC_DEADLINE_MIN`); pasado ese plazo las restantes quedan solo con resumen y motivo `tiempo`, para no colgar la corrida diaria. Si la fuente bloquea o pide dinero, `texto_completo_disponible=false` y el PDF lleva el resumen con nota honesta. Dependencias nuevas en el workflow: `trafilatura readability-lxml`.

