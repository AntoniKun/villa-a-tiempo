# Verificación final (Ola 9)

Fecha: 13 de diciembre de 2026. Entorno: producción (API en us-east-2 y frontend en https://villa-a-tiempo.amplify.app).

## Resumen

| Área | Resultado |
|---|---|
| Pruebas unitarias y de propiedades (`pytest backend/tests`) | **162 passed** |
| Pruebas en vivo contra la API desplegada (`scripts/prueba_api_en_vivo.py`) | **45 de 45 OK** |
| CloudWatch: errores de la Lambda en las últimas 24 h | **0 errores** en 524 invocaciones; alarma en estado **OK** |
| CloudWatch: datos personales en los logs | **Ninguno**: solo se registra el método y la ruta (`Solicitud: GET /status`) |
| S3: lifecycle | `tts/`, `fotos/` y `audios/` expiran en **1 día** |
| S3: acceso público | Bloqueado (las 4 opciones de Block Public Access); sin política de bucket; acceso sin firma → **403** |
| S3: cifrado y CORS | AES-256 por defecto; CORS solo para GET y PUT desde Amplify y `localhost:8765` |
| Accesibilidad (página publicada) | `lang="es"`, títulos h1 → h2 → h3 en orden, **0 textos con contraste bajo AA**, 19 controles con nombre accesible, botones de 44 px o más, foco visible, uso completo con teclado (Tab y Enter) |

## Detalle de las pruebas en vivo

- **`/status`**: los 8 bordes horarios en hora de Lima (16:59, 17:00, 19:59, 20:00, 23:59, 00:30, 01:59 y 02:00), campos completos, vigencia 2027, ambas franjas, `now` inválido → 400 y `now` sin zona tomado como hora de Lima.
- **`/ask`**: 6 preguntas típicas responden con el artículo correcto (13, 14, 8, 15, segundo y 18) en menos de 0,5 s; la respuesta sobre quemar basura cita «(art. 13)», la multa del 50 % y la vigencia; una pregunta fuera de tema deriva a la Municipalidad; la multa por sacar la basura fuera de hora **no inventa un monto**; entradas inválidas → 400.
- **`/tts`**: genera el MP3 en menos de 1 s, se descarga como `audio/mpeg` desde una URL prefirmada regional; texto vacío → 400.
- **`/reminder.ics`**: `text/calendar`, se descarga como archivo, `RRULE:FREQ=DAILY` a las 17:00 con `VTIMEZONE` de Lima (UTC−5) y líneas CRLF (RFC 5545).
- **Reporte con foto**: URL prefirmada, subida PUT a S3, `/report/analyze` con Rekognition, enlace vigente al formulario SINADA y 6 instrucciones con la línea 0800-10058; tipos y campos inválidos → 400.
- **CORS y rutas**: el preflight desde Amplify se acepta y desde otro sitio no; ruta inexistente → 404; Amplify sirve la página y `config.js` apunta a la API real.

## Pendiente

- **24.2 Bedrock en vivo**: no aplica mientras la cuenta tenga cuota 0 en el plan gratuito (ver la nota del README).
- ~~24.3 Importar el `.ics` en Google Calendar~~: **probado por el equipo en un celular el 13 dic: funciona** (recordatorio diario a las 17:00).

## Recomendaciones menores (no bloquean la entrega)

- El grupo de logs de la Lambda no tiene retención configurada (los logs no caducan). No guardan datos personales, pero conviene fijar 7 días o borrarlos al hacer `sam delete`.
- El foco del campo de pregunta se marca con borde azul y una sombra suave; se podría reforzar para baja visión.
- Quedan dos emojis en mensajes de la foto en `app.js` (📎 y ⚠️).
