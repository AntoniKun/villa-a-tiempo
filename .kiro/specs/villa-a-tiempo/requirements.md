# Requirements Document

## Introduction

Villa a Tiempo es un asistente web por voz para que los vecinos de Villa El Salvador (Lima) conozcan y cumplan la Ordenanza N.° 542-MVES sobre residuos sólidos y reporten problemas al OEFA. El sistema responde «¿puedo sacar mi basura ahora?» de forma determinística, contesta preguntas sobre la ordenanza en lectura fácil (con voz), ofrece un recordatorio diario `.ics` y guía un reporte que termina en Reporta Residuos del OEFA. Se desarrolla para el Hackatón AWS desde cero (Reto 3: Impacto Social), cierre 14 dic 2026.

**Restricciones técnicas fijas:**
- Región AWS: us-east-2 (Ohio), única región activa de la cuenta.
- Backend: AWS Lambda Python 3.12 detrás de API Gateway HTTP API, sin frameworks web.
- IA: Amazon Bedrock con Claude Haiku 4.5 (`us.anthropic.claude-haiku-4-5-20251001-v1:0`).
- Voz: Amazon Polly motor **standard**, voz `es-US` Lupe (no hay neural en us-east-2).
- IaC: AWS SAM (`template.yaml`); sin docker ni sam local en el flujo de pruebas.
- Almacenamiento: Amazon S3 con lifecycle de 1 día para audios y fotos.
- Fuente de verdad: `backend/data/ordenanza.json` (artículos curados del PDF).

## Glossary

- **Franja de saque**: ventana horaria 17:00–20:00 (America/Lima) en que el vecino puede sacar sus residuos a la vereda.
- **Franja del camión**: ventana horaria 20:00–02:00 del día siguiente (cruza la medianoche) en que el camión recolector recorre las calles.
- **Estado ahora**: resultado determinístico que indica si la franja de saque está activa en este momento.
- **Plan B local**: respuesta generada sin Bedrock buscando palabras clave normalizadas (sin tildes, sin stopwords) en `ordenanza.json` usando el campo `palabras_clave` de cada artículo, y devolviendo `lectura_facil` del artículo más relevante más la vigencia cuando corresponda.
- **ASK_MODO**: variable de entorno Lambda. Valor `local` (predeterminado en `template.yaml`) fuerza el plan B; en caso de error o throttling de Bedrock también activa el plan B.
- **Palabras clave**: campo `palabras_clave` en cada artículo de `ordenanza.json`; incluye sinónimos relevantes (p. ej., quemar/incinerar, desmonte/escombros, multa/sanción, horario/franja).
- **Lectura fácil**: texto corto (≤ 80 palabras), oraciones simples, sin jerga legal, en español peruano.
- **Artículo**: sección de la ordenanza identificada con número (p. ej., «art. 14»).
- **Vigencia**: la ordenanza impone multas desde enero de 2027; 2026 es período de sensibilización.
- **UIT**: Unidad Impositiva Tributaria; unidad de referencia para las multas de la ordenanza.
- **Ordenanza**: Ordenanza N.° 542-MVES, Municipalidad de Villa El Salvador, 29 abr 2026.
- **OEFA**: Organismo de Evaluación y Fiscalización Ambiental; opera el Servicio Nacional de Denuncias Ambientales (SINADA).
- **ICS**: formato de archivo de calendario (iCalendar) que los dispositivos importan como evento.
- **URL prefirmada**: URL de S3 con firma temporal que permite descargar o subir un objeto sin credenciales AWS.
- **Rekognition**: servicio AWS de análisis de imágenes (DetectLabels); recortable del MVP.
- **SAM**: AWS Serverless Application Model; herramienta IaC para Lambda, API Gateway y recursos asociados.
- **Simulado**: campo booleano en la respuesta de `/status` que indica que se usó el parámetro `now` en lugar de la hora real.
- **Stopwords**: palabras vacías en español (de, la, el, que, en, y, a, los, del, etc.) que se excluyen al tokenizar una pregunta en el plan B local.
- **Inference profile**: identificador de modelo Bedrock con prefijo regional `us.`, p. ej. `us.anthropic.claude-haiku-4-5-20251001-v1:0`; requiere permisos sobre el ARN del perfil y sobre el ARN del modelo base.
- **Sistema**: el backend Lambda + API Gateway de Villa a Tiempo.
- **Frontend**: la aplicación web estática servida desde Amplify.

## Requirements

### Requirement 1: Estado ahora (`/status`)

**User Story:** Como vecino de VES quiero saber en este momento si puedo sacar mi basura, para no arriesgarme a una multa desde enero de 2027.

#### Acceptance Criteria

1.1 WHEN el sistema recibe `GET /status` sin parámetro `now`, THE sistema SHALL calcular el estado usando la hora actual en la zona horaria `America/Lima` (UTC−5, sin horario de verano).

1.2 WHEN la hora local de Lima está entre 17:00:00 y 19:59:59 (inclusive), THE sistema SHALL devolver `puede_sacar: true` y un `mensaje` que indique que la franja cierra a las 20:00.

1.3 WHEN la hora local de Lima está entre 20:00:00 y 23:59:59 o entre 00:00:00 y 01:59:59, THE sistema SHALL devolver `puede_sacar: false` y un `mensaje` que indique que el camión está en ruta según el horario oficial programado y que la hora real puede variar (art. 14).

1.4 WHEN la hora local de Lima es exactamente 02:00:00 o está entre 02:00:00 y 16:59:59, THE sistema SHALL devolver `puede_sacar: false` y un `mensaje` que indique la próxima apertura de la franja (hoy o mañana a las 17:00).

1.5 THE sistema SHALL incluir siempre en la respuesta `franja` (inicio y fin de la franja de saque), `servicio` (inicio y fin de la franja del camión) y `proxima_apertura` (timestamp ISO 8601 en Lima de la próxima apertura a las 17:00).

1.6 THE sistema SHALL incluir siempre `articulo: "14"` y un campo `vigencia` con el texto «Rige desde enero de 2027. 2026 es periodo de sensibilización.».

1.7 WHEN el sistema recibe `GET /status?now=<ISO8601>`, THE sistema SHALL calcular el estado usando esa fecha-hora en lugar de la hora real y devolver `simulado: true` en la respuesta.

1.8 IF el parámetro `now` no es una cadena ISO 8601 válida, THEN THE sistema SHALL devolver HTTP 400 con un mensaje de error descriptivo.

1.9 THE sistema SHALL responder en JSON con cabeceras CORS que permitan el origen del frontend en Amplify y `*` durante el desarrollo.

---

### Requirement 2: Pregúntale a Villa (`/ask`)

**User Story:** Como vecino quiero preguntar con mis propias palabras sobre la ordenanza y recibir una respuesta corta y clara, para entender mis obligaciones sin leer el PDF legal.

#### Acceptance Criteria

2.1 WHEN el sistema recibe `POST /ask` con un campo `pregunta` no vacío, THE sistema SHALL intentar responder usando Amazon Bedrock con la API Converse, el inference profile `us.anthropic.claude-haiku-4-5-20251001-v1:0`, y el prompt en el campo `system` del mensaje.

2.2 THE sistema SHALL enviar a Bedrock un prompt que incluya el texto completo de los artículos relevantes de `ordenanza.json` y la instrucción de responder solo con esa información, en español peruano, en lectura fácil y en no más de 80 palabras.

2.3 THE sistema SHALL incluir en el prompt la instrucción de citar siempre el artículo de la ordenanza en el formato «(art. N)» y de mencionar la vigencia (enero 2027) cuando la respuesta involucre multas o prohibiciones.

2.3b THE sistema SHALL configurar el cliente Bedrock con `botocore.config.Config(retries={"max_attempts": 1}, read_timeout=10)` para evitar esperas largas en caso de error.

2.4 IF la variable de entorno `ASK_MODO` tiene el valor `local` (valor predeterminado en `template.yaml`), THEN THE sistema SHALL omitir la llamada a Bedrock y usar el plan B local directamente.

2.5 IF la llamada a Bedrock falla (error de red, throttling, excepción), THEN THE sistema SHALL activar el plan B local sin propagar el error al cliente.

2.6 WHEN el plan B local está activo, THE sistema SHALL normalizar `pregunta` (minúsculas, sin tildes, sin stopwords en español), buscar coincidencias contra el campo `palabras_clave` de cada artículo de `ordenanza.json`, devolver la `lectura_facil` del artículo con mayor coincidencia seguida de «(art. N)» más el texto de vigencia si el artículo trata de multas o prohibiciones, o devolver «No lo dice la ordenanza; consulta con la Municipalidad de VES» si no hay coincidencia.

2.7 THE sistema SHALL incluir en la respuesta `fuente: "bedrock"` cuando responde Bedrock y `fuente: "local"` cuando responde el plan B.

2.8 THE sistema SHALL incluir en la respuesta `articulos` (lista de números de artículo citados) y `respuesta` (texto en lectura fácil).

2.9 IF `pregunta` está vacía o ausente, THEN THE sistema SHALL devolver HTTP 400.

2.10 THE sistema SHALL nunca inventar montos de multa que no figuren en `ordenanza.json`.

---

### Requirement 3: Voz (`/tts`)

**User Story:** Como vecino con baja visión o poca experiencia digital quiero escuchar las respuestas en voz alta, para no depender de leer la pantalla.

#### Acceptance Criteria

3.1 WHEN el sistema recibe `POST /tts` con un campo `texto` no vacío, THE sistema SHALL sintetizar el audio usando Amazon Polly con motor `standard`, voz `Lupe`, idioma `es-US` y formato `mp3`.

3.2 THE sistema SHALL guardar el archivo MP3 resultante en el bucket S3 configurado bajo el prefijo `tts/` con un nombre único (UUID).

3.3 THE sistema SHALL devolver `audio_url` con una URL prefirmada de S3 de al menos 3600 segundos de validez.

3.4 IF `texto` está vacío o ausente, THEN THE sistema SHALL devolver HTTP 400.

3.5 IF la llamada a Polly falla, THEN THE sistema SHALL devolver HTTP 502 con un mensaje de error.

3.6 THE sistema SHALL responder con CORS habilitado.

---

### Requirement 4: Recordatorio diario (`/reminder.ics`)

**User Story:** Como vecino quiero agregar un recordatorio diario a mi calendario para sacar la basura a las 17:00, sin tener que configurarlo a mano.

#### Acceptance Criteria

4.1 WHEN el sistema recibe `GET /reminder.ics`, THE sistema SHALL devolver un archivo con `Content-Type: text/calendar` y `Content-Disposition: attachment; filename="villa-a-tiempo.ics"`.

4.2 THE sistema SHALL incluir en el archivo un evento con `DTSTART;TZID=America/Lima:` a las 17:00 del día siguiente al momento de la solicitud.

4.3 THE sistema SHALL incluir `RRULE:FREQ=DAILY` para que el evento se repita todos los días.

4.4 THE sistema SHALL incluir un bloque `VTIMEZONE` con la definición de `America/Lima` (UTC−5, sin ajuste de horario de verano).

4.5 THE sistema SHALL incluir `SUMMARY:Sacar basura – Villa a Tiempo` y `DESCRIPTION:Franja: 17:00–20:00. Camión: 20:00–02:00. Ordenanza 542-MVES.` en el evento.

4.6 THE sistema SHALL generar un `UID` único por solicitud para evitar conflictos al importar múltiples veces.

---

### Requirement 5: URL prefirmada de subida (`/upload-url`)

**User Story:** Como vecino quiero subir una foto del problema de residuos desde mi celular, para incluirla en el reporte guiado.

#### Acceptance Criteria

5.1 WHEN el sistema recibe `POST /upload-url` con `tipo: "foto"`, THE sistema SHALL generar una URL prefirmada PUT de S3 bajo el prefijo `fotos/` con validez de 300 segundos; el bucket S3 SHALL tener configurada una política CORS que permita PUT desde el origen del frontend.

5.2 WHEN el sistema recibe `POST /upload-url` con `tipo: "audio"`, THE sistema SHALL generar una URL prefirmada PUT de S3 bajo el prefijo `audios/` con validez de 300 segundos; el bucket S3 SHALL tener configurada una política CORS que permita PUT desde el origen del frontend.

5.3 THE sistema SHALL devolver el `s3_key` junto con la `upload_url` para que el cliente pueda referenciar el objeto en pasos siguientes.

5.4 IF `tipo` es distinto de `"foto"` o `"audio"`, THEN THE sistema SHALL devolver HTTP 400.

---

### Requirement 6: Análisis de reporte (`/report/analyze`)

**User Story:** Como vecino quiero que la app analice mi foto y me prepare un texto de reporte listo para enviar al OEFA, para no tener que redactarlo yo mismo.

#### Acceptance Criteria

6.1 WHEN el sistema recibe `POST /report/analyze` con `tipo_problema` y `referencia`, THE sistema SHALL generar un `borrador_reporte` en texto libre, en lectura fácil, que combine el tipo de problema y la referencia del lugar, y SHALL incluir en la respuesta `instrucciones_oefa` (lista numerada de pasos para usar Reporta Residuos) y `enlace_oefa`.

6.2 WHERE Rekognition esté disponible (variable de entorno `REKOGNITION_ENABLED=true`) y se reciba `s3_key`, THE sistema SHALL llamar a `DetectLabels` y agregar las etiquetas relevantes (basura, desmonte, humo, fuego) al `borrador_reporte`.

6.3 WHERE Rekognition no esté disponible o `s3_key` esté ausente, THE sistema SHALL generar el borrador solo con `tipo_problema` y `referencia`, sin llamar a Rekognition.

6.4 THE sistema SHALL incluir en la respuesta `enlace_oefa: "https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias/#/bienvenida"`.

6.5 IF `tipo_problema` o `referencia` están ausentes, THEN THE sistema SHALL devolver HTTP 400.

---

### Requirement 7: Infraestructura y despliegue (SAM)

**User Story:** Como desarrollador quiero que toda la infraestructura esté definida en `template.yaml` para poder desplegar y reproducir el entorno completo con un solo comando.

#### Acceptance Criteria

7.1 THE sistema SHALL definir en `template.yaml` una función Lambda Python 3.12 con handler `app.lambda_handler`, en la región `us-east-2`, con timeout de al menos 30 segundos y memoria de al menos 256 MB.

7.2 THE sistema SHALL definir en `template.yaml` un `AWS::Serverless::HttpApi` con `CorsConfiguration` que permita métodos `GET`, `POST` y `OPTIONS` y el encabezado `Content-Type`, con rutas `GET /status`, `POST /ask`, `POST /tts`, `GET /reminder.ics`, `POST /upload-url` y `POST /report/analyze`, todas integradas con la función Lambda.

7.3 THE sistema SHALL definir en `template.yaml` un bucket S3 con una regla de lifecycle que expire objetos bajo los prefijos `tts/`, `fotos/` y `audios/` a 1 día.

7.4 THE sistema SHALL definir en `template.yaml` permisos IAM mínimos: `bedrock:InvokeModel` sobre el ARN del inference profile `arn:aws:bedrock:us-east-2:<cuenta>:inference-profile/us.anthropic.claude-haiku-4-5-20251001-v1:0` y sobre el ARN del modelo base `arn:aws:bedrock:*::foundation-model/anthropic.claude-haiku-4-5-20251001-v1:0`; `polly:SynthesizeSpeech` sobre `*`; `s3:PutObject` y `s3:GetObject` sobre el bucket de media; y `rekognition:DetectLabels` sobre `*`.

7.5 THE sistema SHALL definir en `template.yaml` una alarma de CloudWatch que se dispare cuando la función Lambda tenga más de 5 errores en 5 minutos, con `Dimensions: [{Name: FunctionName, Value: !Ref VillaAtiempoFunction}]`.

7.6 THE sistema SHALL empaquetar `backend/data/ordenanza.json` y `backend/data/horarios.json` junto con el código Lambda usando `CodeUri: backend/` y `Handler: src.app.lambda_handler` en `template.yaml`, de forma que los archivos queden disponibles en `/var/task/data/` sin llamadas adicionales a S3; tras `sam build` se SHALL verificar que `.aws-sam/build/VillaAtiempoFunction/data/ordenanza.json` existe.

7.7 THE sistema SHALL separar las dependencias en dos archivos: `backend/src/requirements.txt` con solo las dependencias de producción de la Lambda (vacío en el MVP si no se añaden paquetes externos) y `backend/requirements-dev.txt` con `pytest`, `hypothesis` y `tzdata`; no se incluye `python-dateutil` (se usa `datetime.fromisoformat` de la biblioteca estándar).

---

### Requirement 8: Lógica pura de estado (`estado.py`)

**User Story:** Como desarrollador quiero que la lógica de cálculo del estado horario sea una función pura sin dependencias de AWS, para poder probarla con pytest de forma rápida y determinística.

#### Acceptance Criteria

8.1 THE sistema SHALL implementar en `backend/src/estado.py` una función `calcular_estado(ahora: datetime) -> dict` que reciba un objeto `datetime` con zona horaria y devuelva el dict de estado sin llamadas a AWS ni E/S externas.

8.2 THE sistema SHALL cubrir con tests pytest los siguientes bordes horarios exactos en `America/Lima`: 16:59, 17:00, 19:59, 20:00, 23:59, 00:30, 01:59 y 02:00.

8.3 WHEN `ahora` cae entre 17:00:00 y 19:59:59, THE sistema SHALL devolver `puede_sacar: True`.

8.4 WHEN `ahora` cae a las 20:00:00 o en la ventana 20:00:00–01:59:59 (que cruza la medianoche), THE sistema SHALL devolver `puede_sacar: False` con `en_ruta_camion: True`.

8.5 WHEN `ahora` cae a las 02:00:00 o en la ventana 02:00:00–16:59:59, THE sistema SHALL devolver `puede_sacar: False` con `en_ruta_camion: False`.

8.6 THE sistema SHALL calcular `proxima_apertura` como el próximo instante en que la hora local sea 17:00:00; si `ahora` es antes de las 17:00 del mismo día, `proxima_apertura` es ese mismo día; en cualquier otro caso es el día siguiente.

---

### Requirement 9: Frontend accesible

**User Story:** Como vecino con poca experiencia digital o baja visión quiero una interfaz simple, con letra grande y botón de voz bien visible, para usarla sin ayuda.

#### Acceptance Criteria

9.1 THE sistema SHALL servir el frontend como archivos estáticos (HTML, CSS, JS sin framework de build) desde Amplify Hosting, conectado al repositorio de GitHub para que cada push a la rama principal desencadene un redeploy automático.

9.9 THE sistema SHALL incluir `frontend/config.js` con la constante `API_URL` apuntando a la URL del API Gateway; tras el primer deploy, `ALLOWED_ORIGIN` en `template.yaml` SHALL actualizarse con el dominio real de Amplify y se SHALL volver a ejecutar `sam deploy`.

9.2 THE sistema SHALL mostrar en la pantalla de inicio el estado actual de la franja de saque (con colores y texto, no solo color) y un botón prominente «Escuchar».

9.3 THE sistema SHALL mostrar siempre las dos franjas con etiquetas separadas: «Puedes sacar: 17:00–20:00» y «Camión: 20:00–02:00».

9.4 THE sistema SHALL incluir en todos los botones interactivos un atributo `aria-label` descriptivo.

9.5 THE sistema SHALL funcionar con navegación por teclado (Tab y Enter) en todos los controles principales.

9.6 THE sistema SHALL mostrar el aviso «Proyecto de hackathon. No es un servicio oficial de la Municipalidad ni del OEFA» en un lugar visible en todas las pantallas.

9.7 WHERE el navegador soporte la Web Speech API, THE sistema SHALL ofrecer un botón de micrófono para que el vecino dicte la pregunta a `/ask` sin teclado.

9.8 THE sistema SHALL ofrecer un enlace de descarga al archivo `.ics` generado por `/reminder.ics`.

---

### Requirement 10: Privacidad y datos de prueba

**User Story:** Como organizador del hackatón quiero asegurar que el proyecto no exponga datos personales, para cumplir la regla de «solo datos públicos o de prueba».

#### Acceptance Criteria

10.1 THE sistema SHALL no solicitar ni almacenar nombre, DNI, teléfono ni ningún dato personal identificable del usuario.

10.2 THE sistema SHALL aplicar el lifecycle de S3 que expire automáticamente los objetos bajo `fotos/`, `audios/` y `tts/` en 1 día.

10.3 THE sistema SHALL no incluir en logs de CloudWatch ningún contenido de fotografías ni texto de preguntas que pueda identificar a una persona.
