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
