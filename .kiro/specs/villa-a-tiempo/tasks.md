# Implementation Plan: Villa a Tiempo MVP

## Overview

Implementación por olas del MVP de Villa a Tiempo. El orden sigue la prioridad del producto: estado horario puro primero, luego recordatorio ICS, router Lambda, Bedrock con plan B, Polly, reporte guiado, SAM IaC, frontend y verificación final. Cada ola es independientemente verificable con `pytest backend/tests`. No se usa docker ni sam local; el deploy se hace con `sam build && sam deploy`.

## Tasks

### Wave 0 — Esqueleto del proyecto

- [x] 1.1 Crear directorios `backend/src/`, `backend/tests/`, `backend/data/`, `frontend/`
  _Requirements: 7.6_
- [x] 1.2 Crear `backend/src/__init__.py` vacío y esqueletos vacíos: `backend/src/app.py`, `estado.py`, `ics.py`, `ask.py`, `tts.py`, `reporte.py`
  _Requirements: 8.1, 7.6_
- [x] 1.3 Crear `backend/tests/__init__.py` vacío y `backend/tests/conftest.py` con `sys.path.insert(0, str(Path(__file__).resolve().parent.parent))` para que `from src.X import Y` funcione en pytest sin instalar el paquete
  _Requirements: 8.1_
- [x] 1.4 Crear `backend/data/ordenanza.json` de prueba mínimo (estructura válida con 2 artículos ficticios que incluyan los campos `num`, `titulo`, `texto`, `lectura_facil`, `palabras_clave` y `es_multa_o_prohibicion`) y `backend/data/horarios.json` vacío; el contenido real lo cura el equipo desde el PDF
  _Requirements: 7.6_
- [x] 1.5 Crear `frontend/index.html`, `frontend/app.js`, `frontend/styles.css` y `frontend/config.js` vacíos
  _Requirements: 9.1, 9.9_
- [x] 1.6 Crear `backend/requirements-dev.txt` con `pytest`, `hypothesis`, `tzdata`; crear `backend/src/requirements.txt` vacío (sin dependencias externas en el MVP); verificar `pytest backend/tests` sin errores
  _Requirements: 7.7_

### Wave 1 — `estado.py`: lógica pura

- [x] 2.1 Implementar detección de franja de saque (17:00–19:59:59) con `puede_sacar: True`
  _Requirements: 1.2, 8.3_
- [x] 2.2 Implementar detección de franja del camión (20:00–01:59:59, cruza medianoche) con `en_ruta_camion: True`; el mensaje SHALL indicar que es el horario oficial programado y que la hora real puede variar (art. 14)
  _Requirements: 1.3, 8.4_
- [x] 2.3 Implementar ventana cerrada (02:00–16:59:59) con `puede_sacar: False` y `en_ruta_camion: False`
  _Requirements: 1.4, 8.5_
- [x] 2.4 Implementar `proxima_apertura`: mismo día a 17:00 si aún no pasó; mañana a 17:00 en cualquier otro caso
  _Requirements: 1.5, 8.6_
- [x] 2.5 Incluir `articulo: "14"` y `vigencia: "Rige desde enero de 2027. 2026 es periodo de sensibilización."` en el dict
  _Requirements: 1.6_
- [x] 2.6 Manejar fallback UTC−5 cuando `zoneinfo` no está disponible
  _Requirements: 1.1_

### Wave 1 — Tests de `estado.py`

- [x] 3.1 Tests de los 8 bordes exactos en `America/Lima`: 16:59, 17:00, 19:59, 20:00, 23:59, 00:30, 01:59, 02:00
  _Requirements: 8.2_
- [x] 3.2 PBT Hypothesis Property 1: franja de saque 17:00–19:59, ≥ 100 muestras, `puede_sacar` siempre `True`
  _Requirements: 1.2, 8.3_
- [x] 3.3 PBT Hypothesis Property 2: franja camión 20:00–01:59, ≥ 100 muestras por rango, `en_ruta_camion` siempre `True`
  _Requirements: 1.3, 8.4_
- [x] 3.4 PBT Hypothesis Property 3: ventana cerrada 02:00–16:59, ≥ 100 muestras, ambos flags `False`
  _Requirements: 1.4, 8.5_
- [x] 3.5 PBT Hypothesis Property 4: campos estructurales siempre presentes, ≥ 100 muestras
  _Requirements: 1.5, 1.6, 8.1_
- [x] 3.6 PBT Hypothesis Property 5: `proxima_apertura` siempre a las 17:00 y posterior a `t`, ≥ 100 muestras
  _Requirements: 1.5, 8.6_

### Wave 2 — `ics.py`: recordatorio iCalendar

- [x] 4.1 Implementar bloque `VTIMEZONE` para `America/Lima` (UTC−5, sin DST)
  _Requirements: 4.4_
- [x] 4.2 Calcular `DTSTART;TZID=America/Lima:` como próximo día a las 17:00
  _Requirements: 4.2_
- [x] 4.3 Incluir `RRULE:FREQ=DAILY`, `SUMMARY` y `DESCRIPTION`
  _Requirements: 4.3, 4.5_
- [x] 4.4 Generar `UID` único por llamada con `uuid4`
  _Requirements: 4.6_
- [x] 4.5 Formatear el archivo con líneas `\r\n` según RFC 5545 y devolver el string completo
  _Requirements: 4.1_

### Wave 2 — Tests de `ics.py`

- [x] 5.1 Test de ejemplo: `RRULE:FREQ=DAILY` aparece en el output
  _Requirements: 4.3_
- [x] 5.2 Test de ejemplo: `DTSTART;TZID=America/Lima:` con hora `170000` aparece en el output
  _Requirements: 4.2_
- [x] 5.3 PBT Hypothesis Property 8: RRULE, DTSTART y UID único entre dos llamadas, ≥ 50 muestras
  _Requirements: 4.2, 4.3, 4.6_

### Wave 3 — `app.py`: handler y router con `/status` y `/reminder.ics`

- [x] 6.1 Parsear `rawPath` y `httpMethod` del evento API Gateway HTTP en `lambda_handler`; los módulos de dominio se importan como paquete (`from src.estado import calcular_estado`, `from src.ics import generar_ics`, etc.)
  _Requirements: 7.1, 7.2_
- [x] 6.2 Implementar helper `_responder(status_code, body, extra_headers)` con cabeceras CORS
  _Requirements: 1.9_
- [x] 6.3 Implementar ruta `GET /status`: parsear `now` opcional (ISO 8601 → 400 si inválido), llamar `calcular_estado`, agregar `simulado`
  _Requirements: 1.1, 1.7, 1.8_
- [x] 6.4 Implementar ruta `GET /reminder.ics`: llamar `generar_ics`, responder con `Content-Type: text/calendar`
  _Requirements: 4.1_
- [x] 6.5 Implementar respuesta 404 para rutas no registradas y captura global de excepciones con 500
  _Requirements: 7.1_

### Wave 3 — Tests de routing y `/status`

- [x] 7.1 Test: `GET /status` sin `now` devuelve 200 con `puede_sacar`, `franja`, `servicio`, `vigencia`, `simulado: false`
  _Requirements: 1.5, 1.6_
- [x] 7.2 Test: `GET /status?now=2026-12-14T21:00:00-05:00` devuelve `simulado: true` y `puede_sacar: false`
  _Requirements: 1.7_
- [x] 7.3 Test: `GET /status?now=invalid` devuelve 400
  _Requirements: 1.8_
- [x] 7.4 Test: `GET /reminder.ics` devuelve 200 con `Content-Type: text/calendar` y body con `RRULE`
  _Requirements: 4.1_
- [x] 7.5 Test: ruta desconocida devuelve 404
  _Requirements: 7.2_
- [x] 7.6 Test: cabecera `Access-Control-Allow-Origin` presente en todas las respuestas
  _Requirements: 1.9_

### Wave 3.5 — `template.yaml` mínimo + primer deploy

- [x] 7.7 Escribir `template.yaml` mínimo: `AWS::Serverless::Function` (Python 3.12, `Handler: src.app.lambda_handler`, `CodeUri: backend/`, timeout 30 s, memoria 256 MB, `ASK_MODO: local`) + `AWS::Serverless::HttpApi` con `CorsConfiguration` (GET, POST, OPTIONS; Content-Type) con rutas `GET /status` y `GET /reminder.ics`
  _Requirements: 7.1, 7.2, 7.6_
- [x] 7.8 Ejecutar `sam build` y verificar que `.aws-sam/build/VillaAtiempoFunction/data/ordenanza.json` existe
  _Requirements: 7.6_
- [x] 7.9 Ejecutar `sam deploy --guided` (pedir confirmación antes); anotar la URL del API Gateway en el output
  _Requirements: 7.1_
- [x] 7.10 `curl <API_URL>/status` y verificar que devuelve JSON con `puede_sacar`, `franja` y `vigencia`; también ejecutar prueba preflight: `curl -i -X OPTIONS <API_URL>/status -H "Origin: https://ejemplo.com" -H "Access-Control-Request-Method: GET"` y verificar que la respuesta incluye `Access-Control-Allow-Origin` y `Access-Control-Allow-Methods`
  _Requirements: 1.5, 1.9_
- [x] 7.11 `curl <API_URL>/reminder.ics` y verificar `Content-Type: text/calendar` y presencia de `RRULE`
  _Requirements: 4.1_

### Wave 4 — `ask.py`: plan B local

- [x] 8.1 Normalizar `pregunta`: minúsculas, eliminar tildes con `unicodedata.normalize("NFD")`, quitar stopwords en español, split por espacios y puntuación
  _Requirements: 2.6_
- [x] 8.2 Puntuar artículos contando coincidencias de tokens normalizados contra el campo `palabras_clave` de cada artículo
  _Requirements: 2.6_
- [x] 8.3 Si puntuación ≥ 1: devolver `lectura_facil + " (art. N)"` más texto de vigencia si `es_multa_o_prohibicion` es `true`, con `fuente: "local"`
  _Requirements: 2.6, 2.7_
- [x] 8.4 Si ningún artículo coincide: devolver `"No lo dice la ordenanza; consulta con la Municipalidad de VES"` con `fuente: "local"`
  _Requirements: 2.6_

### Wave 4 — `ask.py`: Bedrock y fallback

- [x] 9.1 Construir el texto del prompt con todos los artículos de `ordenanza.json` e instrucciones de lectura fácil (≤ 80 palabras), cita `(art. N)` y vigencia cuando aplique
  _Requirements: 2.2, 2.3_
- [x] 9.2 Llamar a `bedrock_client.converse` (API Converse) con el prompt en el campo `system` y la `pregunta` como mensaje `user`; `max_tokens` ≤ 300
  _Requirements: 2.1_
- [x] 9.3 Parsear la respuesta de Converse y extraer el texto del asistente
  _Requirements: 2.8_
- [x] 9.4 Si `ask_modo == "local"`: saltar directamente a `_buscar_local` sin llamar a Bedrock
  _Requirements: 2.4_
- [x] 9.5 Si `converse` lanza excepción: capturar, loggear y delegar a `_buscar_local`
  _Requirements: 2.5_
- [x] 9.6 Incluir `fuente: "bedrock"` o `fuente: "local"` según el origen de la respuesta
  _Requirements: 2.7_

### Wave 4 — Ruta `POST /ask` y tests

- [x] 10.1 Parsear body JSON en ruta `POST /ask`, validar `pregunta` no vacía (400 si falta)
  _Requirements: 2.9_
- [x] 10.2 Cargar `ordenanza.json` usando `Path(__file__).resolve().parent.parent / "data" / "ordenanza.json"` (funciona en Lambda y en pytest locales); leer `ASK_MODO` del entorno (predeterminado `"local"`)
  _Requirements: 2.4_
- [x] 10.3 Crear cliente `bedrock-runtime` en `us-east-2` con `Config(retries={"max_attempts": 1}, read_timeout=10)` y llamar a `responder`
  _Requirements: 2.1, 2.3b_
- [x] 11.1 Test: `ASK_MODO=local` llama solo a `_buscar_local`, nunca al cliente Bedrock (stub)
  _Requirements: 2.4_
- [x] 11.2 Test: stub de Bedrock que lanza `Exception` → respuesta con `fuente: "local"`
  _Requirements: 2.5_
- [x] 11.3 PBT Hypothesis Property 6: coincidencia por `palabras_clave` → `lectura_facil` con cita art. + vigencia si `es_multa_o_prohibicion`, ≥ 50 muestras
  _Requirements: 2.6, 2.7_
- [x] 11.4 PBT Hypothesis Property 7: tokens que no están en ningún `palabras_clave` → mensaje estándar, ≥ 50 muestras
  _Requirements: 2.6_
- [x] 11.5 Test: `POST /ask` sin `pregunta` devuelve 400
  _Requirements: 2.9_

### Wave 5 — `tts.py` y ruta `POST /tts`

- [x] 12.1 Llamar a `polly_client.synthesize_speech` con `Engine="standard"`, `VoiceId="Lupe"`, `LanguageCode="es-US"`, `OutputFormat="mp3"`
  _Requirements: 3.1_
- [x] 12.2 Leer stream de audio y subir a S3 bajo `tts/<uuid>.mp3`
  _Requirements: 3.2_
- [x] 12.3 Generar URL prefirmada con expiración de 3600 s y devolver `{audio_url}`
  _Requirements: 3.3_
- [x] 13.1 Ruta `POST /tts`: parsear `texto`, validar no vacío (400), crear clientes, llamar `sintetizar`
  _Requirements: 3.4, 3.6_
- [x] 13.2 Si `sintetizar` lanza excepción: devolver 502
  _Requirements: 3.5_
- [x] 13.3 Agregar `AWS::S3::Bucket` (con lifecycle 1 día y CORS para PUT) al `template.yaml`; agregar variables `BUCKET_NAME` y políticas `s3:PutObject`/`s3:GetObject` a la función; agregar rutas `POST /ask` y `POST /tts` al `HttpApi`; ejecutar `sam deploy`
  _Requirements: 7.3, 7.4, 5.1, 5.2_
- [x] 14.1 Test con stub de Polly: verificar `Engine="standard"` y `VoiceId="Lupe"` en la llamada
  _Requirements: 3.1_
- [x] 14.2 Test con stub de S3: verificar que el objeto se guarda bajo el prefijo `tts/`
  _Requirements: 3.2_
- [x] 14.3 Test: `POST /tts` sin `texto` devuelve 400
  _Requirements: 3.4_

### Wave 6 — Reporte guiado y URL prefirmada

- [x] 15.1 Ruta `POST /upload-url`: parsear `tipo`; si no es `"foto"` o `"audio"` → 400
  _Requirements: 5.4_
- [x] 15.2 Generar `s3_key` con prefijo `fotos/` o `audios/` + UUID
  _Requirements: 5.1, 5.2_
- [x] 15.3 Generar URL prefirmada PUT (expiración 300 s) y devolver `{upload_url, s3_key}`
  _Requirements: 5.1, 5.2, 5.3_
- [x] 16.1 Implementar `analizar`: generar `borrador_reporte` con `tipo_problema` y `referencia`; generar `instrucciones_oefa` como lista numerada (1. Abrir Reporta Residuos, 2. Crear reporte, 3. Pegar el texto, 4. Adjuntar foto si tiene, 5. Enviar)
  _Requirements: 6.1_
- [x] 16.2 Si `rekognition_enabled` y `s3_key`: llamar `detect_labels`, filtrar etiquetas relevantes y agregarlas al borrador
  _Requirements: 6.2_
- [x] 16.3 Incluir `enlace_oefa: "https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias/#/bienvenida"` e `instrucciones_oefa` en la respuesta
  _Requirements: 6.1, 6.4_
- [x] 17.1 Ruta `POST /report/analyze`: validar `tipo_problema` y `referencia` (400 si faltan), leer `REKOGNITION_ENABLED`, llamar `analizar`
  _Requirements: 6.5_
- [x] 18.1 Test: `POST /report/analyze` sin `tipo_problema` devuelve 400
  _Requirements: 6.5_
- [x] 18.2 Test: `analizar` sin Rekognition devuelve borrador con `enlace_oefa`
  _Requirements: 6.1, 6.3, 6.4_
- [x] 18.3 Test: `analizar` con stub de Rekognition agrega etiquetas al borrador
  _Requirements: 6.2_
- [x] 18.4 Test: `POST /upload-url` con `tipo: "video"` devuelve 400
  _Requirements: 5.4_

### Wave 7 — `template.yaml` completo

- [x] 19.1 Actualizar función: confirmar `Handler: src.app.lambda_handler`, `CodeUri: backend/`, timeout 30 s, memoria 256 MB; agregar todas las variables de entorno restantes (`REKOGNITION_ENABLED`, `BEDROCK_MODEL_ID`, `POLLY_VOICE_ID`, `POLLY_ENGINE`)
  _Requirements: 7.1_
- [x] 19.2 Confirmar `AWS::Serverless::HttpApi` con `CorsConfiguration` (GET, POST, OPTIONS; Content-Type) y agregar rutas `POST /upload-url` y `POST /report/analyze`
  _Requirements: 7.2_
- [x] 19.3 Confirmar `AWS::S3::Bucket` con lifecycle 1 día para `tts/`, `fotos/`, `audios/` y CORS para PUT desde el origen Amplify
  _Requirements: 7.3, 10.2, 5.1, 5.2_
- [x] 19.4 Definir política IAM: `bedrock:InvokeModel` sobre los dos ARNs (inference profile en us-east-2 y modelo base `arn:aws:bedrock:*::foundation-model/anthropic.claude-haiku-4-5-20251001-v1:0`); `polly:SynthesizeSpeech` sobre `*`; `s3:PutObject` y `s3:GetObject` sobre el bucket; `rekognition:DetectLabels` sobre `*`
  _Requirements: 7.4_
- [x] 19.5 Agregar `AWS::CloudWatch::Alarm` con `Dimensions: [{Name: FunctionName, Value: !Ref VillaAtiempoFunction}]`, umbral ≥ 5 errores en 5 minutos
  _Requirements: 7.5_
- [x] 19.6 Confirmar variables de entorno completas en `template.yaml`; ejecutar `sam deploy`
  _Requirements: 7.1_

### Wave 8 — Frontend accesible y Amplify

- [x] 20.1 `index.html`: `<html lang="es">`, viewport móvil, sección de estado con texto e ícono (no solo color), ambas franjas con etiqueta separada
  _Requirements: 9.1, 9.2, 9.3_
- [x] 20.2 `index.html`: botón «Escuchar» con `aria-label`, botón de micrófono con `aria-label`, enlace de descarga del `.ics`
  _Requirements: 9.4, 9.8_
- [x] 20.3 `index.html`: paso final del reporte guiado con botón «Copiar texto», instrucciones numeradas para usar Reporta Residuos y botón de enlace al OEFA
  _Requirements: 6.1, 9.6_
- [x] 20.4 `index.html`: aviso de hackathon visible en todas las vistas
  _Requirements: 9.6_
- [x] 21.1 `config.js`: definir `const API_URL = "https://PLACEHOLDER.execute-api.us-east-2.amazonaws.com"` (placeholder a actualizar tras deploy)
  _Requirements: 9.9_
- [x] 21.2 `app.js`: importar `API_URL` de `config.js`; llamar `GET /status` al cargar y actualizar el DOM
  _Requirements: 9.2, 9.9_
- [x] 21.3 `app.js`: llamar `POST /ask` al enviar pregunta y mostrar respuesta
  _Requirements: 9.2_
- [x] 21.4 `app.js`: llamar `POST /tts` al presionar «Escuchar» y reproducir con `<audio>`
  _Requirements: 9.2_
- [x] 21.5 `app.js`: flujo de reporte guiado (4 pasos: tipo → foto → referencia → texto + botón Copiar + instrucciones + enlace OEFA)
  _Requirements: 6.1, 9.2_
- [x] 21.6 `app.js`: activar Web Speech API en botón de micrófono si el navegador la soporta
  _Requirements: 9.7_
- [x] 22.1 `styles.css`: tipografía mínima 18px, contraste AA ≥ 4.5:1, área táctil 44×44 px en botones
  _Requirements: 9.1_
- [x] 22.2 `styles.css`: outline de foco visible para navegación por teclado
  _Requirements: 9.5_
- [x] 22.3 Conectar Amplify Hosting al repositorio de GitHub (rama principal); verificar que el primer push desencadena un deploy automático y obtener el dominio de Amplify
  _Requirements: 9.1_
- [x] 22.4 Actualizar `ALLOWED_ORIGIN` en `template.yaml` y `CorsConfiguration` del `HttpApi` y del bucket S3 con el dominio real de Amplify; actualizar `API_URL` en `config.js` con la URL del API Gateway; ejecutar `sam deploy`
  _Requirements: 7.2, 9.9_

### Wave 9 — Verificación final

- [x] 24.1 `curl <API_URL>/ask -d '{"pregunta":"¿puedo quemar basura?"}'` y verificar campo `fuente` y que la respuesta cita art. 13
  _Requirements: 2.7_
- [ ] 24.2 `curl <API_URL>/ask` con `ASK_MODO=bedrock` activo y verificar `fuente: "bedrock"` (si la cuenta tiene cuota)
  _Requirements: 2.1_
- [ ] 24.3 Verificar que el `.ics` descargado se importa en Google Calendar con repetición diaria y hora 17:00 Lima
  _Requirements: 4.3_
- [x] 24.4 Verificar logs y métrica de errores visibles en CloudWatch; confirmar que la alarma está configurada con `FunctionName`
  _Requirements: 7.5_
- [x] 25.1 Revisar contraste, aria-labels y navegación por teclado con axe o revisión manual
  _Requirements: 9.4, 9.5_
- [x] 25.2 Verificar que el lifecycle de S3 está activo para los 3 prefijos de media
  _Requirements: 10.2_
- [x] 25.3 Verificar que CloudWatch no registra contenido de fotos ni texto de preguntas
  _Requirements: 10.3_

## Notes

- Todas las pruebas unitarias y de propiedades se ejecutan con `pytest backend/tests` sin AWS ni mocks de red.
- Los módulos `ask.py`, `tts.py` y `reporte.py` reciben el cliente boto3 como parámetro → stubs simples, sin `moto`.
- El plan B de `/ask` (`_buscar_local`) busca sobre `palabras_clave` (no sobre `titulo`/`texto`), incluye normalización de tildes y eliminación de stopwords, y es obligatorio pasar los tests de propiedades aunque Bedrock no esté disponible.
- `ASK_MODO` es `local` por defecto en `template.yaml`; cambiar a `bedrock` cuando la cuenta tenga cuota activa.
- `estado.py` no importa boto3; es la única función verificable offline al 100 %.
- El cliente Bedrock se configura con `Config(retries={"max_attempts": 1}, read_timeout=10)` para activar el plan B rápidamente ante errores.
- Usar la API Converse de Bedrock; el prompt va en el campo `system` y la pregunta como mensaje `user`.
- `CodeUri: backend/` con `Handler: src.app.lambda_handler` es el único mecanismo de empaquetado; verificar `.aws-sam/build/VillaAtiempoFunction/data/ordenanza.json` tras `sam build`.
- `s3:GeneratePresignedUrl` no es una acción IAM; la URL prefirmada la genera el SDK con los permisos `s3:GetObject` y `s3:PutObject` ya otorgados.
- El deploy manual requiere credenciales activas con `aws login` (rol `AccountFullAccessRole`); pedir confirmación antes de cada `sam deploy`.
- Orden de recorte si falta tiempo: Rekognition → DynamoDB. Nunca se recortan: `/status`, `/ask` (con plan B), `/tts`, `/reminder.ics`, reporte guiado (aunque sea sin foto).

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1", "1.2", "1.3", "1.4", "1.5", "1.6"] },
    { "id": 1, "tasks": ["2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "3.1", "3.2", "3.3", "3.4", "3.5", "3.6"] },
    { "id": 2, "tasks": ["4.1", "4.2", "4.3", "4.4", "4.5", "5.1", "5.2", "5.3"] },
    { "id": 3, "tasks": ["6.1", "6.2", "6.3", "6.4", "6.5", "7.1", "7.2", "7.3", "7.4", "7.5", "7.6"] },
    { "id": 4, "tasks": ["7.7", "7.8", "7.9", "7.10", "7.11"] },
    { "id": 5, "tasks": ["8.1", "8.2", "8.3", "8.4", "9.1", "9.2", "9.3", "9.4", "9.5", "9.6", "10.1", "10.2", "10.3", "11.1", "11.2", "11.3", "11.4", "11.5"] },
    { "id": 6, "tasks": ["12.1", "12.2", "12.3", "13.1", "13.2", "13.3", "14.1", "14.2", "14.3"] },
    { "id": 7, "tasks": ["15.1", "15.2", "15.3", "16.1", "16.2", "16.3", "17.1", "18.1", "18.2", "18.3", "18.4"] },
    { "id": 8, "tasks": ["19.1", "19.2", "19.3", "19.4", "19.5", "19.6"] },
    { "id": 9, "tasks": ["20.1", "20.2", "20.3", "20.4", "21.1", "21.2", "21.3", "21.4", "21.5", "21.6", "22.1", "22.2", "22.3", "22.4"] },
    { "id": 10, "tasks": ["24.1", "24.2", "24.3", "24.4", "25.1", "25.2", "25.3"] }
  ]
}
```
