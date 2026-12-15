# Villa a Tiempo

**Asistente web por voz para que los vecinos de Villa El Salvador (Lima) cumplan la nueva ordenanza de residuos y reporten problemas.** Sin descargas, con letra grande y pensado para adultos mayores.

- **Demo:** https://villa-a-tiempo.amplify.app
- **Video (≤ 5 min):** https://youtu.be/ulx8W-R1B2Q
- **Costos y retorno (payback):** [`docs/FINANZAS.md`](docs/FINANZAS.md)
- Hackatón **«AWS desde cero»** (Código Facilito + AWS) · **Reto 3: Impacto Social** · Equipo **Desvelados Yamtonio**

> ⚠️ Proyecto de hackathon. **No es un servicio oficial** de la Municipalidad de Villa El Salvador ni del OEFA.

![Arquitectura de Villa a Tiempo en AWS](docs/arquitectura.png)

---

## El problema

El 10 de mayo de 2026 se publicó la **Ordenanza N.° 542-MVES**, que fija un horario único para todo el distrito:

| | Horario | Fuente |
|---|---|---|
| **Sacar la basura** | 17:00 a 20:00 | art. 14 |
| **Paso del camión** | 20:00 a 02:00 (horario programado) | art. 14 |
| **Frecuencia** | Todos los días, de lunes a domingo | art. 15 |

Durante 2026 la Municipalidad solo sensibiliza; **desde enero de 2027 la ordenanza rige y se pueden aplicar multas** (artículo segundo). Hay multas nuevas, por ejemplo **50 % de la UIT por quemar basura** en la vía pública (código 03-151).

Pero la norma es un PDF legal de 5 páginas. Muchos vecinos, sobre todo adultos mayores y personas con baja visión o poca experiencia digital, no saben:

- si **ahora mismo** pueden sacar la basura;
- qué dice la ordenanza sobre quemar basura, el desmonte o las multas;
- cómo **denunciar** un punto de basura ante el OEFA. El antiguo enlace de «Reporta Residuos» ya no lleva a esa herramienta, y el canal vigente (el formulario SINADA) no explica cómo redactar la denuncia.

> **El OEFA ya tiene dónde reportar. Lo que falta es que el vecino conozca las reglas y pueda usar esa herramienta. Villa a Tiempo es el puente: sin descargas, por voz y para cualquier persona.**

## La solución

| Función | Qué hace | Servicio de AWS |
|---|---|---|
| **¿Puedo sacar mi basura ahora?** | Responde **SÍ / NO / NO, LA FRANJA YA CERRÓ** con la hora de Lima, y muestra siempre las dos franjas por separado y la vigencia 2027. | Lambda (lógica determinística) |
| **Pregúntale a Villa** | Preguntas libres, escritas o dictadas por voz («¿puedo quemar basura?»). Responde en lectura fácil, **citando el artículo**, y si la ordenanza no lo dice, deriva a la Municipalidad. Nunca inventa montos de multa. | Lambda (Bedrock preparado) |
| **Escuchar** | Cada respuesta se puede escuchar en voz alta. | Polly + S3 |
| **Recordatorio diario** | Descarga un `.ics` que agrega al calendario un aviso diario a las 17:00 (hora de Lima). | Lambda |
| **Reporte guiado en 4 pasos** | Tipo de problema → foto opcional → referencia del lugar → texto listo para copiar, con los pasos para el **formulario de denuncias ambientales (SINADA) del OEFA**, el enlace oficial y la línea gratuita 0800-10058. | S3 + Rekognition |
| **Privacidad en las fotos** | Rekognition detecta basura, humo o fuego para el borrador y **avisa si la foto tiene personas**, para no adjuntarla. | Rekognition |

**Accesibilidad:** letra Lexend grande con botones A− y A+, alto contraste AA con los colores del escudo del distrito (azul marino, amarillo y verde lima), íconos rellenos **siempre con texto**, botones de 44 px o más, foco visible, navegación con teclado, `aria-live` en los resultados y dictado por voz con Web Speech API.

**Prueba de la demo a cualquier hora:** agrega `?now=` a la dirección para simular una hora de Lima, por ejemplo
https://villa-a-tiempo.amplify.app/?now=2026-12-14T18:30:00-05:00 (franja abierta) o
https://villa-a-tiempo.amplify.app/?now=2026-12-14T21:00:00-05:00 (franja cerrada, camión en ruta).

## Arquitectura

1. El vecino abre la página publicada en **AWS Amplify Hosting** (HTML, CSS y JS sin framework ni build).
2. La página llama por `fetch` a **Amazon API Gateway (HTTP API)**, con CORS limitado al dominio de Amplify.
3. Una sola **AWS Lambda (Python 3.12)** atiende todas las rutas: calcula el estado con la hora de Lima, busca en la ordenanza, arma el `.ics` y prepara el reporte.
4. Para la voz, la Lambda pide el audio a **Amazon Polly** (voz Lupe), lo guarda en **Amazon S3** y devuelve una **URL prefirmada**.
5. Para el reporte, el navegador sube la foto **directo a S3** con otra URL prefirmada, y la Lambda la analiza con **Amazon Rekognition**.
6. **Amazon CloudWatch** guarda los logs y dispara una alarma si hay 5 errores en 5 minutos.
7. Todo el backend está definido como código en `template.yaml` (**AWS SAM / CloudFormation**) y se despliega con un comando.

### Servicios de AWS

| Servicio | Para qué lo usamos | Por qué |
|---|---|---|
| **AWS Lambda** (Python 3.12) | Toda la lógica: `estado.py`, `ask.py`, `tts.py`, `reporte.py`, `ics.py` | Sin servidores que mantener; cobra solo por uso |
| **Amazon API Gateway** (HTTP API) | 6 rutas: `/status`, `/ask`, `/tts`, `/reminder.ics`, `/upload-url`, `/report/analyze` | Más simple y barato que REST API; CORS administrado |
| **Amazon Polly** | Texto a voz en español (Lupe, `es-US`, motor standard) | Accesibilidad para baja visión y poca lectura |
| **Amazon S3** | Audios (`tts/`), fotos (`fotos/`) y audios subidos (`audios/`) | Lifecycle de **1 día**: nada se guarda más de lo necesario |
| **Amazon Rekognition** | `DetectLabels` sobre la foto del reporte | Etiquetas en español para el borrador y aviso de personas |
| **AWS Amplify Hosting** | Publica el frontend desde GitHub en cada push | HTTPS y CDN sin configurar servidores |
| **Amazon CloudWatch** | Logs y alarma de errores de la Lambda | Monitoreo básico desde el día uno |
| **AWS SAM / CloudFormation** | Infraestructura como código (`template.yaml`) | Reproducible y fácil de borrar al terminar |
| **AWS IAM** | Rol de la Lambda con permisos mínimos | Solo `polly:SynthesizeSpeech`, `rekognition:DetectLabels`, S3 del bucket y `bedrock:InvokeModel` del modelo elegido |
| **AWS Budgets** | Presupuesto de US$5 con alerta por correo | Control de costos |
| **Amazon Bedrock** | Diseñado para «Pregúntale a Villa» (Claude Haiku 4.5) | Ver la nota siguiente |

### Nota sobre Amazon Bedrock

«Pregúntale a Villa» se diseñó para responder con **Amazon Bedrock** (Claude Haiku 4.5, perfil `us.anthropic.claude-haiku-4-5-20251001-v1:0`): el modelo recibe solo el texto curado de la ordenanza y redacta respuestas en lectura fácil citando el artículo. La integración **está programada y probada** (API Converse, reintentos mínimos y respaldo automático), la Lambda tiene el permiso `bedrock:InvokeModel` y el formulario de casos de uso de Anthropic fue aprobado.

Sin embargo, la cuenta del hackatón está en el **plan gratuito de AWS**, donde la **cuota diaria de tokens de Bedrock es 0** para todos los modelos (Nova, Llama, Mistral y Claude), y esa cuota no se puede ampliar sin pasar al plan pagado. Por eso la versión publicada usa el **plan B local**: busca por palabras clave en la ordenanza y responde con la lectura fácil del artículo. Cada respuesta indica su origen (`"fuente": "local"` o `"bedrock"`). **Activar Bedrock no requiere cambiar código**: basta con `ASK_MODO=bedrock` en `template.yaml` y volver a desplegar.

## Decisiones de diseño

- **La hora la decide el servidor, no una IA.** `estado.py` es lógica pura (sin AWS) que calcula el estado en `America/Lima` (UTC−5). Se prueba con los bordes 16:59, 17:00, 19:59, 20:00, 23:59, 00:30, 01:59 y 02:00, y con pruebas de propiedades (Hypothesis). La franja del camión cruza la medianoche y se trata de forma explícita.
- **Una sola fuente de verdad:** `backend/data/ordenanza.json`, curado a mano desde el PDF de El Peruano y verificado por el equipo. Cada artículo tiene `texto`, `lectura_facil`, `palabras_clave` y si implica multa o prohibición.
- **Región us-east-2:** es la región principal de la cuenta del plan gratuito; las demás regiones están bloqueadas. Por eso Polly usa el motor standard (allí no hay voces neural).
- **Nada de Bedrock Knowledge Bases con OpenSearch:** cobra por hora aunque no se use. La ordenanza es corta: basta con darle el texto completo al modelo.

## Privacidad

- No pedimos nombre, DNI ni teléfono. No hay cuentas de usuario.
- Las fotos y los audios se guardan en S3 **solo 1 día** (lifecycle) y el bucket bloquea el acceso público: solo se entra con URL prefirmadas que vencen.
- Si Rekognition detecta personas en la foto, la página recomienda no adjuntarla en la denuncia.
- Los logs no guardan el contenido de las preguntas ni de las fotos.
- La denuncia la envía el propio vecino en el formulario del OEFA, que permite hacerlo de forma anónima.

## Costos

- **Gasto real al 14 de diciembre de 2026: US$0.03**, cubierto por los créditos del plan gratuito (quedan US$179.96; plan gratuito hasta el 11 de junio de 2027). No se pagó nada de bolsillo. La cuenta tiene un **AWS Budget de US$5** con alertas por correo.
- No hay recursos que cobren por hora: Lambda, API Gateway, S3, Polly y Rekognition cobran solo por uso.
- **Modelo de costos y payback** si la Municipalidad lo adopta: [`docs/FINANZAS.md`](docs/FINANZAS.md) y la hoja [`docs/finanzas/Villa_a_Tiempo_Payback.xlsx`](docs/finanzas/Villa_a_Tiempo_Payback.xlsx). Separa datos reales (precios oficiales de AWS, BCRP, INEI y el costo del recojo de VES según la Ordenanza 549-MVES) de los supuestos. Con 11,418 usuarios activos al mes, operar en AWS cuesta unos US$20.16 (S/ 69.98) al mes; la app se paga sola si ayuda a ahorrar el 0.087 % del costo del recojo, con un payback de 11.5 meses en el escenario base y 2.3 meses en el optimista.
- Referencia aproximada: escuchar 1000 respuestas (unos 300 000 caracteres) con Polly standard cuesta alrededor de US$1.20, y analizar 1000 fotos con Rekognition alrededor de US$1.
- **Al terminar el hackatón** (después del 17 de diciembre): `sam delete --stack-name villa-a-tiempo`, borrar la app de Amplify y revisar que no quede nada.

## Cómo usamos Kiro

Kiro fue la herramienta principal de desarrollo:

1. **Steering** (`.kiro/steering/`): `product.md` (reglas de dominio no negociables), `tech.md` (región, servicios, convenciones y restricciones de costo) y `structure.md` (estructura y contrato de la API). Kiro los lee en cada interacción.
2. **Spec** (`.kiro/specs/villa-a-tiempo/`): `requirements.md` en formato EARS, `design.md` con 8 propiedades de corrección y `tasks.md` con más de 100 tareas trazables a los requisitos, organizadas en olas.
3. **Ejecución por olas**, con pruebas en cada una: 162 pruebas con pytest y Hypothesis, sin mocks de red (los clientes de boto3 se inyectan como parámetros).
4. El equipo revisó cada ola antes de desplegarla con SAM. La verificación final está en [`docs/VERIFICACION.md`](docs/VERIFICACION.md) (162 pruebas unitarias y 45 pruebas contra la API en vivo).

Cuando se acabaron los créditos del plan gratuito de Kiro, los organizadores confirmaron que se podían usar otras herramientas de IA. Usamos **Claude Code** para revisiones, depuración de los despliegues, documentación y algunos ajustes finales.

### Capturas de Kiro

| | |
|---|---|
| ![Steering en Workspace y Kiro actualizando requirements.md](docs/kiro/01-steering-y-spec-requirements.webp) | ![Kiro actualizando design.md de la spec](docs/kiro/02-spec-design.webp) |
| **Steering** (product, structure y tech) cargado en el Workspace mientras Kiro ajusta `requirements.md`. | Kiro actualizando **`design.md`** de la spec `villa-a-tiempo`. |
| ![Lista de tareas de la ola 0 en Kiro](docs/kiro/03-tasks-ola-0.webp) | ![Ola 1: tareas de estado.py ejecutadas por un subagente de Kiro](docs/kiro/04-tasks-ola-1-subagente.webp) |
| **`tasks.md`**: ejecución de la ola 0 (esqueleto del proyecto) tarea por tarea. | **Ola 1** (`estado.py`): un subagente de Kiro implementa la tarea y corre las pruebas de los bordes horarios. |
| ![Terminal de Kiro con 162 pruebas pasadas](docs/kiro/05-pytest-162-passed.png) | |
| **Pruebas finales** (14 dic 2026): `python -m pytest backend/tests -q` → **162 passed**. | |

## Cómo correrlo

**Requisitos:** Python 3.12, AWS CLI y AWS SAM CLI.

```powershell
# Pruebas
python -m pip install -r backend/requirements-dev.txt
python -m pytest backend/tests -q

# Frontend en local (abre http://localhost:8765)
python -m http.server 8765 --directory frontend

# Despliegue del backend (us-east-2)
aws login
sam build
sam deploy
```

La URL del API está en `frontend/config.js`. Cada push a `main` publica el frontend en Amplify (`amplify.yml`). Si cambias `styles.css`, `app.js` o `config.js`, sube el número `?v=` en `frontend/index.html` para que los navegadores no usen la copia vieja.

### API

| Método | Ruta | Entrada | Salida |
|---|---|---|---|
| GET | `/status` | `now?` (ISO 8601, para la demo) | `puede_sacar`, `en_ruta_camion`, `mensaje`, `franja`, `servicio`, `proxima_apertura`, `articulo`, `vigencia`, `simulado` |
| POST | `/ask` | `{ "pregunta": "..." }` | `{ respuesta, articulos, fuente }` |
| POST | `/tts` | `{ "texto": "..." }` | `{ audio_url }` |
| GET | `/reminder.ics` | — | `text/calendar` con `RRULE:FREQ=DAILY` a las 17:00 (Lima) |
| POST | `/upload-url` | `{ "tipo": "foto" \| "audio" }` | `{ upload_url, s3_key }` |
| POST | `/report/analyze` | `{ tipo_problema, referencia, s3_key? }` | `{ borrador_reporte, etiquetas, aviso_privacidad, instrucciones_oefa, enlace_oefa }` |

### Estructura

```
backend/src/        app.py (ruteo), estado.py, ask.py, tts.py, reporte.py, ics.py
backend/data/       ordenanza.json (curado y revisado), horarios.json (sectores y zonas)
backend/tests/      pytest + Hypothesis
frontend/           index.html, styles.css, app.js, config.js
template.yaml       AWS SAM (us-east-2)
amplify.yml         publicación del frontend
docs/               plan, fuentes (PDF de la ordenanza), arquitectura
.kiro/              steering y spec de Kiro
```

## Fuentes

- Ordenanza N.° 542-MVES, Municipalidad de Villa El Salvador (29 de abril de 2026), publicada en El Peruano el 10 de mayo de 2026: [gob.pe](https://www.gob.pe/institucion/munivillaelsalvador/normas-legales/8117064-542-mves). Copia en `docs/fuentes/`.
- OEFA, Servicio Nacional de Denuncias Ambientales: [gob.pe/913](https://www.gob.pe/913-servicio-nacional-de-denuncias-ambientales).

## Equipo «Desvelados Yamtonio»

- **Antonio** ([@AntoniKun](https://github.com/AntoniKun)): backend en AWS, infraestructura, costos y documentación.
- **Leysi** ([@YAMWI](https://github.com/YAMWI)): frontend con Kiro, accesibilidad y video.
