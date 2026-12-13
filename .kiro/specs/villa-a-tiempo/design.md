# Design Document — Villa a Tiempo MVP

## Overview

Villa a Tiempo es un backend serverless (Lambda + API Gateway) más un frontend estático (Amplify). La arquitectura sigue un modelo de función única con ruteo por path en `app.py`. Toda la lógica de dominio horario vive en `estado.py` sin dependencias de AWS; los módulos que llaman a servicios AWS (`ask.py`, `tts.py`, `reporte.py`) reciben el cliente boto3 como parámetro para facilitar las pruebas con stubs.

**Decisiones clave:**

| Decisión | Elección | Razón |
|---|---|---|
| Región | us-east-2 | Home region de la cuenta; otras regiones denegadas |
| Modelo LLM | Claude Haiku 4.5 (`us.anthropic.claude-haiku-4-5-20251001-v1:0`) | Único con cuota disponible en la cuenta |
| Voz | Polly standard, Lupe (es-US) | No hay voces neural en us-east-2 |
| RAG | Context stuffing en el prompt con `ordenanza.json` | Knowledge Bases con OpenSearch cobra por hora |
| Plan B /ask | Búsqueda de palabras clave normalizadas sobre campo `palabras_clave` de cada artículo | Garantiza respuesta aunque Bedrock no esté disponible; sinónimos en el JSON evitan dependencia de NLP |
| ASK_MODO default | `local` en `template.yaml` | Bedrock no tiene cuota garantizada; cambiar a `bedrock` cuando la cuenta lo permita |
| API Bedrock | Converse API con prompt en campo `system` | Interfaz de chat estándar de Anthropic; más limpia que `invoke_model` raw |
| Timeout Bedrock | `Config(retries={"max_attempts": 1}, read_timeout=10)` | Evita esperas largas de Lambda antes de activar el plan B |
| Zona horaria | `zoneinfo.ZoneInfo("America/Lima")` con fallback UTC−5 | El runtime de Lambda trae tzdata; sin horario de verano en Lima |
| IaC | AWS SAM | Requerido por las reglas de proyecto; sin docker ni sam local |
| Frontend | HTML/CSS/JS sin framework | Sin build; deploy directo desde GitHub a Amplify |

---

## Architecture

```mermaid
graph TD
    Browser["Navegador / celular"] -- HTTPS --> Amplify["Amplify Hosting\n(frontend estático)"]
    Browser -- fetch HTTPS --> APIGW["API Gateway\nHTTP API (us-east-2)"]
    APIGW --> Lambda["Lambda Python 3.12\napp.lambda_handler"]
    Lambda --> estado["estado.py\n(lógica pura)"]
    Lambda --> ask["ask.py\nBedrock + plan B local"]
    Lambda --> tts["tts.py\nPolly → S3"]
    Lambda --> reporte["reporte.py\nRekognition + borrador"]
    Lambda --> ics["ics.py\narchivo .ics"]
    ask --> Bedrock["Bedrock\nClaude Haiku 4.5"]
    ask --> ordenanza["ordenanza.json\n(en /var/task/data)"]
    tts --> Polly["Polly standard\nLupe es-US"]
    tts --> S3["S3 bucket\ntts/ fotos/ audios/\nlifecycle 1 día"]
    reporte --> Rekognition["Rekognition\nDetectLabels (opcional)"]
    reporte --> S3
    Lambda --> CW["CloudWatch Logs\n+ alarma errores"]
```

---

## Components and Interfaces

### `backend/src/app.py` — Handler y router

Recibe el evento de API Gateway, extrae `rawPath` y `httpMethod`, y delega a la función correspondiente. Devuelve siempre un dict con `statusCode`, `headers` (incluyendo CORS) y `body` JSON.

```python
# backend/src/app.py
from src.estado import calcular_estado
from src.ics import generar_ics
from src.ask import responder as ask_responder
from src.tts import sintetizar
from src.reporte import analizar

def lambda_handler(event, context) -> dict:
    path = event.get("rawPath", "/")
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    # dispatch por (method, path)
    ...
```

**CORS:** `Access-Control-Allow-Origin` gestionado por `AWS::Serverless::HttpApi` con `CorsConfiguration` (métodos GET, POST, OPTIONS; header `Content-Type`). La variable `ALLOWED_ORIGIN` se usa en `app.py` como valor de respaldo. El bucket S3 tiene una regla CORS que permite PUT desde el dominio de Amplify para las subidas directas desde el frontend.

### Convenciones de paquete Python

`backend/src/` es un paquete Python con `backend/src/__init__.py` vacío. El handler en SAM usa `Handler: src.app.lambda_handler` y `CodeUri: backend/`, lo que hace que el directorio `backend/` sea la raíz del paquete desplegado. Dentro de `backend/src/` cada módulo importa a los demás con rutas relativas al paquete:

```python
# desde app.py
from src.estado import calcular_estado
from src.ics import generar_ics

# desde ask.py (mismo paquete)
from src import estado  # si necesita acceder a constantes compartidas
```

**Carga de `ordenanza.json`:** todos los módulos que leen el JSON usan una ruta relativa al archivo fuente para funcionar tanto en Lambda (`/var/task/`) como en tests locales (`backend/`):

```python
from pathlib import Path
import json

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def _cargar_ordenanza() -> dict:
    return json.loads((_DATA_DIR / "ordenanza.json").read_text(encoding="utf-8"))
```

Con `CodeUri: backend/` y `Handler: src.app.lambda_handler`, la estructura en `/var/task/` es:

```
/var/task/
  src/
    __init__.py
    app.py
    estado.py
    ask.py
    tts.py
    ics.py
    reporte.py
  data/
    ordenanza.json
    horarios.json
```

`Path(__file__).resolve().parent` apunta a `/var/task/src/`; `.parent.parent / "data"` resuelve a `/var/task/data/`, que es donde SAM deposita los archivos de `backend/data/`.

### `backend/tests/conftest.py` — Configuración de tests

Agrega `backend/` al `sys.path` para que los imports `from src.X import Y` funcionen en pytest sin instalar el paquete:

```python
# backend/tests/conftest.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

Con esto, `pytest backend/tests` puede importar `from src.estado import calcular_estado` directamente.

### `backend/src/estado.py` — Lógica pura de estado horario

```python
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo  # fallback: desfase fijo UTC-5

LIMA_TZ = ZoneInfo("America/Lima")
FRANJA_INICIO = time(17, 0, 0)   # 17:00
FRANJA_FIN    = time(20, 0, 0)   # 20:00
CAMION_FIN    = time(2, 0, 0)    # 02:00

def calcular_estado(ahora: datetime) -> dict:
    """
    Recibe datetime con tzinfo. Devuelve dict con:
      puede_sacar: bool
      en_ruta_camion: bool
      mensaje: str
      franja: {inicio, fin}
      servicio: {inicio, fin}
      proxima_apertura: datetime ISO
      articulo: "14"
      vigencia: str
    """
```

**Lógica de ventana que cruza la medianoche:**
- 17:00–19:59:59 → franja de saque activa
- 20:00–23:59:59 → camión en ruta (misma noche); mensaje indica horario oficial programado, hora real puede variar (art. 14)
- 00:00–01:59:59 → camión en ruta (madrugada); ídem
- 02:00–16:59:59 → fuera de ambas franjas

**`proxima_apertura`:** si `ahora` es anterior a las 17:00 del mismo día → hoy a las 17:00; en cualquier otro caso → mañana a las 17:00.

### `backend/src/ask.py` — Pregúntale a Villa

```python
def responder(pregunta: str, bedrock_client, ordenanza: dict,
              ask_modo: str = "local") -> dict:
    """
    Devuelve {respuesta, articulos, fuente}.
    ask_modo="local" (default) o error de Bedrock → plan B.
    bedrock_client debe crearse con:
      boto3.client("bedrock-runtime", region_name="us-east-2",
                   config=Config(retries={"max_attempts": 1}, read_timeout=10))
    """
```

**Prompt de Bedrock (API Converse, campo `system`):**
```
Eres un asistente vecinal de Villa El Salvador (Lima). Responde SOLO con la
información de la ordenanza que se te da a continuación. Si la respuesta no
está en la ordenanza, di exactamente: "No lo dice la ordenanza; consulta con
la Municipalidad de VES". Responde en español peruano sencillo, en 80 palabras
o menos, cita el artículo así: (art. N). Si mencionas multas u obligaciones,
añade: "Rige desde enero de 2027. 2026 es periodo de sensibilización."

ORDENANZA:
{texto_articulos}
```

La pregunta del vecino se envía como mensaje `user` en el campo `messages`.

**Plan B local (`_buscar_local`):**
1. Normalizar `pregunta`: minúsculas, eliminar tildes (`unicodedata.normalize`), quitar stopwords en español (`["de","la","el","que","en","y","a","los","del","se","con","por","es","un","una","su","al","lo"]`), split por espacios y puntuación.
2. Para cada artículo: contar coincidencias de tokens normalizados contra el campo `palabras_clave` (lista de strings con sinónimos; p. ej. `["quemar","incinerar","fuego"]` para art. 13).
3. Si artículo de mayor puntuación tiene ≥ 1 coincidencia: devolver `lectura_facil + " (art. N)"` más texto de vigencia si `es_multa_o_prohibicion` del artículo es `true`.
4. Si ninguno: devolver `"No lo dice la ordenanza; consulta con la Municipalidad de VES"`.

### `backend/src/tts.py` — Texto a voz

```python
def sintetizar(texto: str, polly_client, s3_client,
               bucket: str, s3_prefix: str = "tts/") -> dict:
    """
    Llama a Polly (standard, Lupe, es-US, mp3).
    Guarda en S3 bajo tts/<uuid>.mp3.
    Devuelve {audio_url} con URL prefirmada 3600 s.
    """
```

### `backend/src/ics.py` — Recordatorio iCalendar

```python
def generar_ics(ahora: datetime) -> str:
    """
    Devuelve string ICS con:
      VTIMEZONE America/Lima (UTC-5, sin DST)
      DTSTART;TZID=America/Lima: próximo día a las 17:00
      RRULE:FREQ=DAILY
      SUMMARY, DESCRIPTION, UID único
    """
```

### `backend/src/reporte.py` — Reporte guiado

```python
def analizar(tipo_problema: str, referencia: str,
             s3_key: str | None,
             rekognition_client,
             rekognition_enabled: bool = False) -> dict:
    """
    Devuelve {etiquetas, borrador_reporte, instrucciones_oefa, enlace_oefa}.
    Si rekognition_enabled y s3_key: llama DetectLabels.
    instrucciones_oefa: lista numerada de pasos para usar el formulario de denuncias ambientales (SINADA) del OEFA.
    """
```

---

## Data Models

### `ordenanza.json` (en `/var/task/data/`)

```json
{
  "norma": "Ordenanza N.° 542-MVES",
  "fuente_url": "https://www.gob.pe/...",
  "vigencia": "Desde enero de 2027 (2026 es periodo de sensibilización)",
  "franja_sacar": {"inicio": "17:00", "fin": "20:00"},
  "servicio_camion": {"inicio": "20:00", "fin": "02:00"},
  "frecuencia": "diaria",
  "zona_horaria": "America/Lima",
  "articulos": [
    {
      "num": "13",
      "titulo": "Prohibición de quemar residuos",
      "texto": "...",
      "lectura_facil": "...",
      "palabras_clave": ["quemar", "incinerar", "fuego", "humo", "basura"],
      "es_multa_o_prohibicion": true
    },
    {
      "num": "14",
      "titulo": "Horario de recolección",
      "texto": "...",
      "lectura_facil": "...",
      "palabras_clave": ["horario", "franja", "camion", "recoleccion", "sacar", "basura"],
      "es_multa_o_prohibicion": false
    }
  ],
  "sectores": ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XIII","XIV"]
}
```

**Nota:** el contenido real de `texto` y `lectura_facil` lo cura el equipo desde el PDF oficial. El archivo de prueba en Wave 0 solo necesita la estructura con 1–2 artículos de ejemplo con datos ficticios para que los tests de propiedad puedan ejecutarse; el contenido curado se agrega antes del deploy.

### Respuesta de `/status`

```json
{
  "puede_sacar": false,
  "mensaje": "El camión está en ruta según el horario oficial programado (20:00–02:00). La hora real puede variar (art. 14).",
  "franja": {"inicio": "17:00", "fin": "20:00"},
  "servicio": {"inicio": "20:00", "fin": "02:00"},
  "proxima_apertura": "2026-12-15T17:00:00-05:00",
  "articulo": "14",
  "vigencia": "Rige desde enero de 2027. 2026 es periodo de sensibilización.",
  "simulado": false
}
```

### Respuesta de `/ask`

```json
{
  "respuesta": "No puedes quemar basura. Está prohibido en vías públicas, viviendas y terrenos (art. 13). Rige desde enero de 2027.",
  "articulos": ["13"],
  "fuente": "bedrock"
}
```

---

## Error Handling

| Situación | Código HTTP | Comportamiento |
|---|---|---|
| `now` no es ISO 8601 válido | 400 | JSON `{error: "..."}` |
| `pregunta` vacía o ausente | 400 | JSON `{error: "..."}` |
| `texto` vacío o ausente en `/tts` | 400 | JSON `{error: "..."}` |
| `tipo` inválido en `/upload-url` | 400 | JSON `{error: "..."}` |
| `tipo_problema` o `referencia` ausentes | 400 | JSON `{error: "..."}` |
| Error de Bedrock en `/ask` | — | Silencioso; activa plan B local |
| Error de Polly | 502 | JSON `{error: "Error al generar el audio"}` |
| Ruta no encontrada | 404 | JSON `{error: "Ruta no encontrada"}` |
| Excepción no esperada | 500 | JSON `{error: "Error interno"}` + log en CloudWatch |

Nunca se propagan stack traces al cliente. Todos los errores se registran en CloudWatch con `logging.exception`.

---

## Infrastructure (`template.yaml`)

```yaml
# Mecanismo de empaquetado: CodeUri: backend/ con Handler: src.app.lambda_handler
# garantiza que backend/data/*.json queda en /var/task/data/ en el paquete Lambda.
# Verificar tras sam build: .aws-sam/build/VillaAtiempoFunction/data/ordenanza.json

VillaAtiempoFunction:
  Type: AWS::Serverless::Function
  Properties:
    Runtime: python3.12
    Handler: src.app.lambda_handler
    CodeUri: backend/
    Timeout: 30
    MemorySize: 256
    Environment:
      Variables:
        BUCKET_NAME: !Ref MediaBucket
        ALLOWED_ORIGIN: "*"          # actualizar con dominio Amplify tras el primer deploy
        ASK_MODO: local              # predeterminado local; cambiar a "bedrock" cuando haya cuota
        REKOGNITION_ENABLED: "false"
        BEDROCK_MODEL_ID: us.anthropic.claude-haiku-4-5-20251001-v1:0
        POLLY_VOICE_ID: Lupe
        POLLY_ENGINE: standard
    Events:
      Api:
        Type: HttpApi
        Properties:
          ApiId: !Ref VillaAtiempoApi

VillaAtiempoApi:
  Type: AWS::Serverless::HttpApi
  Properties:
    CorsConfiguration:
      AllowMethods: ["GET", "POST", "OPTIONS"]
      AllowHeaders: ["Content-Type"]
      AllowOrigins: ["*"]           # actualizar con dominio Amplify
    # Rutas definidas vía eventos en la función

# Políticas IAM mínimas (en Policies de la función):
# - bedrock:InvokeModel sobre:
#     arn:aws:bedrock:us-east-2:<cuenta>:inference-profile/us.anthropic.claude-haiku-4-5-20251001-v1:0
#     arn:aws:bedrock:*::foundation-model/anthropic.claude-haiku-4-5-20251001-v1:0
# - polly:SynthesizeSpeech sobre *
# - s3:PutObject y s3:GetObject sobre !Sub arn:aws:s3:::${MediaBucket}/*
# - rekognition:DetectLabels sobre *
# (s3:GeneratePresignedUrl no es una acción IAM: la firma la hace el SDK con GetObject/PutObject)

MediaBucket:
  Type: AWS::S3::Bucket
  Properties:
    CorsConfiguration:
      CorsRules:
        - AllowedMethods: [PUT]
          AllowedOrigins: ["*"]     # actualizar con dominio Amplify
          AllowedHeaders: ["*"]
    LifecycleConfiguration:
      Rules:
        - Id: ExpireMediaObjects
          Status: Enabled
          ExpirationInDays: 1

LambdaErrorAlarm:
  Type: AWS::CloudWatch::Alarm
  Properties:
    MetricName: Errors
    Namespace: AWS/Lambda
    Dimensions:
      - Name: FunctionName
        Value: !Ref VillaAtiempoFunction
    Statistic: Sum
    Period: 300
    EvaluationPeriods: 1
    Threshold: 5
    ComparisonOperator: GreaterThanOrEqualToThreshold
```

**Versión mínima para el primer deploy (Wave 3.5):** solo `VillaAtiempoFunction` + `VillaAtiempoApi` con rutas `GET /status` y `GET /reminder.ics`, sin bucket ni alarma. Las rutas adicionales se agregan en su ola correspondiente.

**`frontend/config.js`:** exporta `const API_URL = "https://<id>.execute-api.us-east-2.amazonaws.com"`. Se actualiza manualmente tras cada `sam deploy`. El archivo se incluye en el repo con un valor de placeholder.

---

## Testing Strategy

### Pruebas unitarias sin AWS (`pytest backend/tests`)

| Módulo | Qué se prueba | Tipo |
|---|---|---|
| `estado.py` | 8 bordes horarios + invariantes de rangos | Property + ejemplo |
| `ask.py` | Plan B búsqueda de palabras clave | Property |
| `ask.py` | Prompt enviado a Bedrock (stub), ASK_MODO=local, fallback | Ejemplo |
| `tts.py` | Parámetros a Polly stub, clave S3 generada | Ejemplo |
| `ics.py` | Contenido del ICS generado | Property + ejemplo |
| `reporte.py` | Borrador sin Rekognition, con stub de Rekognition | Ejemplo |
| `app.py` | Routing 404, CORS headers, 400 en entradas inválidas | Ejemplo |

Los módulos con boto3 reciben el cliente como parámetro → stubs sin `moto` ni mocks de red.

**Dependencias de test:** `backend/requirements-dev.txt` con `pytest`, `hypothesis`, `tzdata`. La Lambda no tiene dependencias externas en `backend/src/requirements.txt` (usa solo stdlib en el MVP).

### Tests de integración post-deploy

- `curl` a la URL real de API Gateway para cada ruta con inputs válidos e inválidos.
- Verificar logs en CloudWatch y que la alarma se configura correctamente.
- Verificar el `.ics` en Google Calendar (repetición diaria, hora correcta).

---

## Correctness Properties

### Property 1: Cobertura total de la franja de saque

Para todo instante `t` generado aleatoriamente en el rango 17:00:00–19:59:59 de cualquier fecha en `America/Lima`, `calcular_estado(t)["puede_sacar"]` es `True`.

**Validates: Requirements 1.2, 8.3**

Estrategia: generar con Hypothesis `st.datetimes()` filtrado al rango horario; ≥ 100 ejemplos.

### Property 2: Cobertura total de la franja del camión

Para todo instante `t` en 20:00:00–23:59:59 o 00:00:00–01:59:59, `calcular_estado(t)["puede_sacar"]` es `False` y `calcular_estado(t)["en_ruta_camion"]` es `True`.

**Validates: Requirements 1.3, 8.4**

Estrategia: Hypothesis con dos rangos horarios; ≥ 100 ejemplos por rango.

### Property 3: Cobertura total de la ventana cerrada

Para todo instante `t` en 02:00:00–16:59:59, `calcular_estado(t)["puede_sacar"]` es `False` y `calcular_estado(t)["en_ruta_camion"]` es `False`.

**Validates: Requirements 1.4, 8.5**

Estrategia: Hypothesis con rango; ≥ 100 ejemplos.

### Property 4: Campos estructurales siempre presentes

Para todo instante `t` válido con tzinfo, el dict devuelto por `calcular_estado(t)` contiene las claves `puede_sacar`, `en_ruta_camion`, `mensaje`, `franja`, `servicio`, `proxima_apertura`, `articulo`, `vigencia`.

**Validates: Requirements 1.5, 1.6, 8.1**

### Property 5: proxima_apertura siempre a las 17:00

Para todo instante `t`, `calcular_estado(t)["proxima_apertura"]` tiene hora local Lima igual a 17:00:00 y es estrictamente posterior a `t`.

**Validates: Requirements 1.5, 8.6**

### Property 6: Plan B con coincidencia devuelve lectura_facil con cita

Para todo artículo `a` de `ordenanza.json` y toda pregunta `q` construida concatenando al menos una palabra del campo `palabras_clave` de `a` (sin normalizar), `_buscar_local(q, articulos)` devuelve una cadena que contiene `lectura_facil` de `a` y el texto `(art. {a.num})`; además, si `a.es_multa_o_prohibicion` es `true`, la cadena contiene el texto de vigencia.

**Validates: Requirements 2.6, 2.7**

Estrategia: Hypothesis `st.sampled_from(articulos)` para elegir artículo, `st.sampled_from(a["palabras_clave"])` para construir `q`; ≥ 50 ejemplos.

### Property 7: Plan B sin coincidencia devuelve mensaje estándar

Para toda cadena `q` generada con caracteres alfanuméricos que no aparezcan en ningún campo `palabras_clave` de ningún artículo de `ordenanza.json`, `_buscar_local(q, articulos)` devuelve exactamente `"No lo dice la ordenanza; consulta con la Municipalidad de VES"`.

**Validates: Requirements 2.6**

Estrategia: generar strings de dígitos (p. ej. `"99999"`) que no estén en ningún `palabras_clave`; ≥ 50 ejemplos.

### Property 8: ICS contiene RRULE y DTSTART correctos con UID único

Para todo instante `t` válido, el string devuelto por `generar_ics(t)` contiene `RRULE:FREQ=DAILY`, `DTSTART;TZID=America/Lima:` y la hora `170000` (17:00:00), y el campo `UID` es único entre dos llamadas consecutivas con el mismo `t`.

**Validates: Requirements 4.2, 4.3, 4.6**

Estrategia: Hypothesis `st.datetimes()`; ≥ 50 ejemplos; verificar unicidad comparando dos invocaciones.
