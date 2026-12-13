# Tecnología

- **Región:** única, **us-east-2** (Ohio). Es la home region de la cuenta (plan gratuito, tipo «Proyecto»): los servicios regionales fuera de ella están denegados. Nunca usar us-east-1.
- **Credenciales:** `aws login` (rol temporal `AccountFullAccessRole`), sin usuario IAM ni llaves de acceso. Si caducan, repetir `aws login`.
- **Backend:** AWS Lambda en **Python 3.12**, detrás de API Gateway **HTTP API**. Sin frameworks web; ruteo por path en `app.py`.
- **IA y voz:** Amazon **Bedrock** con **Claude Haiku 4.5** (perfil `us.anthropic.claude-haiku-4-5-20251001-v1:0`, `max_tokens` bajo; en esta cuenta Nova, Llama y Mistral tienen cuota diaria 0 no ajustable) y Amazon **Polly** con motor **standard** (en us-east-2 no hay voces neural): `es-US` Lupe (o Penélope/Miguel), `es-MX` Mia. Opcionales: Rekognition (`DetectLabels`), Transcribe, DynamoDB.
- **Plan B de `/ask` (obligatorio):** si Bedrock no está disponible (variable de entorno `ASK_MODO=local`, o error/throttling de Bedrock), responder por búsqueda de palabras clave en `ordenanza.json`, devolviendo la `lectura_facil` del artículo con «(art. N)», o el mensaje de «No lo dice la ordenanza…». Nunca inventar. La respuesta incluye `fuente: "bedrock" | "local"`.
- **Almacenamiento:** Amazon **S3** para la ordenanza, audios de Polly y fotos temporales, con lifecycle de 1 día en audios y fotos. Acceso por URL prefirmada.
- **IaC:** AWS SAM (`template.yaml`). Todo recurso de AWS se define ahí (Lambda, API, bucket, lifecycle, permisos IAM mínimos, alarma), nada a mano en la consola salvo Amplify, el Budget y el acceso a modelos de Bedrock.
- **Datos:** `backend/data/ordenanza.json` (curado a mano desde el PDF, un objeto por artículo con `texto` y `lectura_facil`), versionado y empaquetado con la Lambda. `backend/data/horarios.json` (sector → zonas) queda como dato de apoyo.
- **Frontend:** HTML/CSS/JS estático sin framework ni build, móvil primero y accesible. Hosting en AWS Amplify desde el repo de GitHub.
- **Monitoreo:** CloudWatch Logs, métricas y una alarma de errores de la Lambda.
- **Costo:** objetivo de pocos USD. AWS Budget de **US$5** con alerta por correo.

## Prohibido por costo

- **No usar Bedrock Knowledge Bases con OpenSearch Serverless** (cobra por hora aunque no se use). La ordenanza es corta: meter el texto curado en el prompt («context stuffing»).
- No dejar recursos con cobro por hora. Apagar o borrar todo después del 17 dic.

## Convenciones

- `estado.py` es lógica pura (sin boto3 ni AWS): recibe la hora de Lima y devuelve un dict. Se prueba con pytest sin mocks. Bordes obligatorios: 16:59, 17:00, 19:59, 20:00, 23:59, 00:30 y 01:59/02:00.
- Zona horaria: `zoneinfo.ZoneInfo("America/Lima")`; si el runtime no trae tzdata, desfase fijo UTC−5.
- La ventana del camión cruza la medianoche (20:00–02:00): tratarla explícitamente.
- Los módulos que llaman a AWS (`ask.py`, `tts.py`, `reporte.py`) reciben el cliente de boto3 como parámetro para poder probarlos con stubs.
- Prompt de Bedrock: contexto cerrado con `ordenanza.json`, español peruano sencillo, ~80 palabras, cita «(art. N)» obligatoria, vigencia desde enero de 2027 al hablar de multas.
- Respuestas JSON con CORS habilitado para el dominio de Amplify.
- Nunca subir credenciales al repo. Pedir confirmación antes de cualquier comando que cree recursos en AWS.

## Comandos

- Tests: `pytest backend/tests`
- Local: `sam build && sam local start-api`
- Desplegar: `sam deploy` (la primera vez, `sam deploy --guided`)
