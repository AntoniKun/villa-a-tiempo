# Plan — Villa a Tiempo (Hackatón AWS desde cero, 11–14 dic 2026)

> **📌 Plan original (12 dic 2026), conservado como historia del proyecto.** El resultado final y vigente está en el [README](../README.md) y la verificación en [`VERIFICACION.md`](VERIFICACION.md). Lo que cambió durante el desarrollo:
>
> 1. **Región us-east-2** en vez de us-east-1: es la región principal de la cuenta del plan gratuito y las demás están bloqueadas.
> 2. **Bedrock quedó en el diseño, pero desactivado:** la cuota diaria de tokens del plan gratuito es 0. `/ask` responde con un **plan B local** sobre `ordenanza.json` (se activa Bedrock con `ASK_MODO=bedrock`).
> 3. **Polly con motor standard** (voz Lupe): en us-east-2 no hay voces neural.
> 4. **Reporta Residuos → formulario SINADA del OEFA:** el enlace de Reporta Residuos dejó de llevar a esa herramienta; el reporte deriva al Servicio Nacional de Denuncias Ambientales (puede ser anónimo, línea 0800-10058).
> 5. **Voz de entrada con Web Speech API** del navegador en vez de Transcribe.
> 6. **Sin DynamoDB ni Location; Rekognition sí se incluyó**, con etiquetas en español y aviso de privacidad si la foto tiene personas.

> **Versión 2 (12 dic 2026).** Reemplaza el plan del 10 dic (selector de sector y grupo). Origen del cambio: [`historial/contexto-inicial.md`](historial/contexto-inicial.md). Equipo **Desvelados Yamtonio**: Antonio y Leysi.

## Por qué cambió el enfoque

1. **El horario es igual en todo el distrito** (art. 14): elegir sector y grupo no aporta.
2. **La ordenanza rige desde enero de 2027** (2026 es sensibilización): en semanas empiezan las multas y las reglas están en un PDF legal.
3. **Reporta Residuos del OEFA ya existe**, pero no se instala en celulares nuevos (captura propia en un Samsung S25 Ultra), tiene 7 opiniones, no explica la ordenanza y no tiene voz. Postura: **complementarlo, no competir**.
4. El **Reto 3** pide guiar a un usuario paso a paso, con foco en barreras tecnológicas y de accesibilidad.
5. **Uso de AWS pesa 35 %** de la nota: Bedrock, Polly y S3 lo evidencian mucho más que una Lambda sola.

## Reglas del hackatón

- Entregable: **web funcional publicada en AWS con URL pública**; al menos un servicio de AWS; solo datos públicos o de prueba; proyecto original hecho entre el 11 y el 14.
- Entregables: **repo público en GitHub con README**, enlace de la demo y **video de máximo 5 minutos** (si se pasa, descalificado). En la entrega final deben figurar ambos integrantes.
- Criterios: uso de AWS 35 %, impacto 25 %, innovación 25 %, funcional y entregables 15 %.
- Construir con ayuda de **Kiro** y contarlo en el README y el video. En este repo, Kiro genera el código del producto; Claude Code apoya con revisiones, depuración y documentación.
- **Cierre:** 14 dic 2026, 23:59 UTC−6 = **15 dic, 00:59 en Lima**. ⚠️ El 14 dic 2026 es **lunes** (el contexto original lo llama domingo): confirmarlo en las bases. Meta interna: **entregar el lunes 14 antes de las 21:00 (Lima)**, con una versión entregable ya el domingo 13 por la noche.

## La solución

**Villa a Tiempo**: asistente web por voz para cumplir la nueva ordenanza de residuos de VES y reportar problemas. Usuario: vecinos, sobre todo adultos mayores, personas con baja visión y con poca experiencia digital.

### MVP (en orden de prioridad)

1. **Estado ahora** (`/status`, determinístico): dentro de 17:00–20:00 → «Sí, hasta las 8:00 p. m.»; fuera → «La próxima franja abre hoy/mañana a las 5:00 p. m.». Siempre las dos franjas (sacar vs. camión) y el aviso «rige desde enero de 2027».
2. **Pregúntale a Villa** (`/ask`, Bedrock; plan B local por palabras clave mientras la cuenta no tenga cuota de Bedrock): «¿me pueden multar?», «¿qué hago con el desmonte?», «¿puedo quemar basura?». Lectura fácil, cita del artículo, solo con el contenido de la ordenanza.
3. **Escuchar** (`/tts`, Polly): voz en español en cada respuesta (motor standard, Lupe: en us-east-2 no hay voces neural).
4. **Recordatorio `.ics`**: diario a las 17:00 (`RRULE:FREQ=DAILY`, `TZID=America/Lima`).
5. **Reporte guiado**: tipo de problema (camión no pasó / punto crítico / quema / desmonte) → foto (Rekognition detecta basura, desmonte o humo) → referencia del lugar → texto de reporte listo → botón a Reporta Residuos con instrucciones.
6. **Accesibilidad**: micrófono grande, alto contraste, letra grande, lectura fácil, teclado, `aria-label`, sin depender solo del color.

**Orden de recorte:** Transcribe (plan B: Web Speech API) → Rekognition → DynamoDB → Location. **Nunca se recortan:** status, `/ask` (con Bedrock o con su plan B local), Polly, `.ics` y reporte guiado (aunque sea sin foto).

**Fuera de alcance:** cuentas, WhatsApp/push, app nativa, mapa propio.

## Lo que dice la ordenanza (542-MVES)

| Tema | Qué dice | Artículo |
|---|---|---|
| Franja para sacar | 17:00–20:00 | 14 |
| Camión | 20:00–02:00, horario único; servicio adicional en zonas con problemas | 14 |
| Cobertura | 13 sectores (I–XI, XIII, XIV; no hay XII) | 14 |
| Frecuencia | Diaria, lunes a domingo | 15 |
| Cómo entregar | Bolsa negra bien cerrada, en puntos de acopio o donde se estacione el camión; vereda limpia | 9 |
| Separación | Orgánicos e inorgánicos (Recicla VES) | 4 b |
| Prohibido | Sacar fuera de horario o botar en la vía pública → multa | 18 |
| Prohibido | Quemar residuos | 13 |
| Desmonte | EO-RS o servicio especial municipal (TUSNE) | 8 |
| No entregar | A recicladores informales no registrados | 7 |
| Vigilancia | Juntas vecinales | 16 |
| Multas nuevas | 03-149 romper bolsas (10 % UIT); 03-150 mercados sin acopio (100 %); 03-151 incinerar (50 %); 03-152 abandono de vehículo (100 %) | Disp. compl. |
| Vigencia | Desde enero de 2027 | Art. segundo |

Detalle y fuentes: `docs/fuentes/README.md`. La multa por sacar fuera de hora está en la Ordenanza 422-MVES (sin verificar: no dar monto).

## Arquitectura

```
Navegador / celular
   │ HTTPS
Amplify Hosting (frontend estático)
   │ fetch
API Gateway HTTP API
   │
Lambda Python 3.12 ──► Bedrock (respuestas con contexto cerrado)
   │               ├──► Polly (texto → MP3)
   │               ├──► Rekognition (DetectLabels)      [recortable]
   │               ├──► Transcribe (voz → texto)        [recortable]
   │               └──► DynamoDB (reportes de prueba)   [recortable]
   ▼
S3 (audios y fotos temporales, lifecycle 1 día)
CloudWatch (logs, métricas, alarma de errores)
AWS Budgets (alerta de US$5) · IaC con AWS SAM · región us-east-2 (home region de la cuenta)
```

**Costo:** pocos USD. Sin Knowledge Bases ni OpenSearch Serverless (cobran por hora). Modelo económico con `max_tokens` bajo. Cachear en S3 audios de respuestas frecuentes.

**Por qué el estado lo calcula Lambda y no el LLM:** la hora oficial de Lima sale del servidor (no del reloj del celular), es determinística, se prueba con pytest y evita alucinaciones. El LLM solo redacta y explica.

Estructura del repo y API: `.kiro/steering/structure.md`.

## Datos — `backend/data/ordenanza.json`

Curado a mano desde el PDF (arts. 4, 7, 8, 9, 13, 14, 15, 16, 18 y disposición complementaria):

```json
{
  "norma": "Ordenanza N.° 542-MVES",
  "fuente_url": "https://www.gob.pe/institucion/munivillaelsalvador/normas-legales/8117064-542-mves",
  "vigencia": "Desde enero de 2027 (2026 es periodo de sensibilización)",
  "franja_sacar": {"inicio": "17:00", "fin": "20:00"},
  "servicio_camion": {"inicio": "20:00", "fin": "02:00"},
  "frecuencia": "diaria",
  "zona_horaria": "America/Lima",
  "articulos": [
    {"num": "14", "titulo": "Horario", "texto": "…", "lectura_facil": "…"}
  ],
  "sectores": ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XIII","XIV"]
}
```

`horarios.json` (13 sectores, 193 zonas, ya revisado) queda como apoyo, por ejemplo para responder «¿mi zona está en la ordenanza?».

## Pantallas (móvil primero)

Inicio (estado ahora + micrófono grande) → Respuesta (texto + Escuchar + Recordatorio) → Reportar (asistente de 4 pasos) → Acerca de (fuente oficial y aviso «Proyecto de hackathon. No es un servicio oficial de la Municipalidad ni del OEFA»).

## Cronograma (hora de Lima)

| Día | Trabajo |
|---|---|
| **Sáb 12** | Setup de AWS: us-east-2 (home region), Budget de US$5, acceso a modelos de Bedrock, credenciales con `aws login`. Repo público con ambos como colaboradores. Actualizar steering (hecho) y generar la spec en Kiro. Curar `ordenanza.json`. `/status` con tests de bordes + `/reminder.ics`. **Primer deploy (SAM + Amplify) antes de dormir.** |
| **Dom 13** | `/ask` (Bedrock) y `/tts` (Polly + S3). Frontend: inicio conectado a `/status`, respuesta con Escuchar. Reporte guiado (`/upload-url`, Rekognition, borrador, enlace OEFA). Alarma de CloudWatch. **Versión entregable por la noche.** |
| **Lun 14** | Voz de entrada (Transcribe o Web Speech API). Accesibilidad y prueba en celulares reales. Diagrama en `docs/`. README. Grabar el video (≤ 4:45). **Entregar antes de las 21:00.** |

## División de tareas

- **Antonio:** backend en AWS (SAM, Lambda, Bedrock, Polly, Rekognition, DynamoDB), IAM y costos, diagrama y README.
- **Leysi:** frontend accesible en Amplify, flujo del reporte guiado, textos en lectura fácil, guion y grabación del video.
- **Ambos:** curar `ordenanza.json`, probar en celulares reales, commit final con ambos nombres.

## Demo y video (≤ 5 min)

1. **0:00–0:30 Problema:** desde enero de 2027 hay multas; las reglas están en un PDF legal; la app del OEFA no se instala en un celular nuevo (captura).
2. **0:30–1:00 Solución y usuario.**
3. **1:00–3:00 Demo (momento wow):** reloj simulado `?now=…T21:00`. La vecina pregunta por voz «¿todavía puedo sacar mi basura?» y la app responde en voz: «No. Desde enero la franja es de 5 a 8 de la noche y podrían multarte (artículo 18). Mañana desde las 5 puedes sacarla. ¿Te pongo un recordatorio?». Un toque al `.ics`. Foto de una esquina y reporte listo para el OEFA en 3 toques.
4. **3:00–4:15 AWS:** diagrama y servicio por servicio, SAM, CloudWatch y control de costos.
5. **4:15–4:45 Impacto y próximos pasos:** otros distritos, quechua, WhatsApp, alianza con la Municipalidad o el OEFA.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Que se vea como «solo información» | Destacar voz, guía paso a paso y reporte |
| Confundir franja y camión | Siempre ambas, con etiquetas claras |
| Alucinaciones del LLM | Contexto cerrado, cita obligatoria, estado calculado en Lambda |
| Costos inesperados | Sin OpenSearch Serverless, Budget de US$5, lifecycle en S3, apagar todo después del 17 |
| La ordenanza aún no rige | Decirlo: «prepárate antes de enero de 2027» |
| Falta de tiempo | Deploy temprano y orden de recorte |
| Video de más de 5 min | Guion cronometrado, grabar con 4:45 como límite |

## Verificación

- `pytest backend/tests`: bordes 16:59, 17:00, 19:59, 20:00, 23:59, 00:30, 01:59 y 02:00.
- `sam local start-api` y `curl` a `/status?now=…` con varias horas.
- `/ask` con preguntas dentro y fuera de la ordenanza (la segunda debe derivar a la Municipalidad, sin inventar).
- Tras `sam deploy`: `curl` a la URL real; invocaciones y errores visibles en CloudWatch; costo en Billing.
- `.ics` abierto en Google Calendar y en el celular: se repite y avisa.
- Prueba en celular real con datos móviles, lector de pantalla y zoom.

## Pendientes

- Confirmar en las bases el día y la hora exactos del cierre.
- Captura de Reporta Residuos en Google Play para el video.
- Foto de una esquina real, sin personas identificables.
- Revisar la Ordenanza 422-MVES (multa por sacar fuera de hora).
