# Estructura

```
backend/src/app.py            handler de Lambda y ruteo por path
backend/src/estado.py         /status: estado de la franja (lógica pura)
backend/src/ics.py            /reminder.ics: calendario recurrente diario
backend/src/ask.py            /ask: Bedrock con contexto cerrado + plan B local
backend/src/tts.py            /tts: Polly → MP3 en S3 con URL prefirmada
backend/src/reporte.py        /upload-url y /report/analyze (Rekognition opcional)
backend/data/ordenanza.json   artículos curados (texto + lectura fácil)
backend/data/horarios.json    sector → zonas (dato de apoyo)
backend/tests/                pytest
template.yaml                 SAM (us-east-2)
frontend/                     index.html, app.js, styles.css (Amplify)
docs/plan.md                  plan original aprobado (12 dic) con la lista de cambios finales
docs/historial/               contexto inicial del proyecto (histórico)
docs/VERIFICACION.md          verificación final (pruebas unitarias y en vivo)
docs/fuentes/                 PDF y hallazgos de la ordenanza
docs/arquitectura.png         diagrama para README y video
README.md                     problema, demo, arquitectura, servicios AWS, costos, privacidad, uso de Kiro, integrantes
```

## API

| Método | Ruta | Entrada | Salida |
|---|---|---|---|
| GET | `/status` | `now?` (ISO, demo) | `puede_sacar`, `mensaje`, `franja`, `servicio`, `proxima_apertura`, `articulo`, `vigencia`, `simulado` |
| POST | `/ask` | `{pregunta, now?}` | `{respuesta, articulos, fuente, audio_url?}` |
| POST | `/tts` | `{texto}` | `{audio_url}` |
| GET | `/reminder.ics` | — | `text/calendar`, `RRULE:FREQ=DAILY`, 17:00 America/Lima |
| POST | `/upload-url` | `{tipo: "foto" \| "audio"}` | URL prefirmada de S3 |
| POST | `/report/analyze` | `{s3_key?, tipo_problema, referencia}` | `{etiquetas, borrador_reporte, enlace_oefa}` |
| POST | `/transcribe` | `{s3_key}` | `{texto}` (opcional) |

Las specs de Kiro van en `.kiro/specs/villa-a-tiempo/`.
