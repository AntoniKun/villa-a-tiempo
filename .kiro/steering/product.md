# Producto: Villa a Tiempo

Asistente web por voz para que los vecinos de Villa El Salvador (Lima) cumplan la nueva ordenanza de residuos y reporten problemas. Responde «¿puedo sacar mi basura ahora?», contesta preguntas sobre la ordenanza en lectura fácil y con voz, deja un recordatorio `.ics` y guía paso a paso un reporte que termina en Reporta Residuos del OEFA. No requiere descargar nada.

Pitch: «El OEFA ya tiene dónde reportar. Lo que falta es que el vecino sepa las reglas y pueda usar esa herramienta. Villa a Tiempo es el puente: sin descargas, por voz y para cualquier persona.»

**Usuario:** vecinos de VES, sobre todo adultos mayores, personas con baja visión y con poca experiencia digital.

Hackatón «AWS desde cero» (Código Facilito + AWS), **Reto 3: Impacto Social** (guiar a un usuario paso a paso a realizar una tarea). Equipo **Desvelados Yamtonio**: Antonio y Leysi. Cierre: 14 dic 2026, 23:59 UTC−6 (15 dic, 00:59 en Lima). Plan original: `docs/plan.md` (con la lista de cambios finales). Contexto inicial (histórico): `docs/historial/contexto-inicial.md`. Estado final: `README.md`.

## Reglas de dominio (no negociables)

- Fuente única: **Ordenanza N.° 542-MVES** (MVES, 29 abr 2026; El Peruano, 10 may 2026). PDF en `docs/fuentes/`.
- Franja para sacar residuos: **17:00–20:00**. Camión: **20:00–02:00** (art. 14). Frecuencia diaria, lunes a domingo (art. 15). Mismo horario en todo el distrito.
- Nunca confundir las dos franjas: mostrar siempre ambas, por separado y con etiqueta.
- Presentar el servicio como **horario oficial programado**: la hora real del camión puede variar (el art. 14 prevé un servicio adicional).
- **Vigencia:** 2026 es periodo de sensibilización; la ordenanza rige **desde enero de 2027**. Decirlo siempre que se hable de multas u obligaciones.
- El estado «¿puedo sacar ahora?» lo calcula el servidor de forma determinística en **America/Lima** (UTC−5, sin horario de verano). El LLM nunca decide la hora; a lo sumo redacta.
- Las respuestas sobre la ordenanza se basan **solo** en `backend/data/ordenanza.json` y citan el artículo «(art. N)». Si no está ahí: «No lo dice la ordenanza; consulta con la Municipalidad de VES». No inventar montos de multa.
- Multas nuevas que sí figuran: 03-149 romper bolsas (10 % UIT), 03-150 mercados sin centro de acopio (100 % UIT), 03-151 incinerar en vía pública (50 % UIT), 03-152 abandono de vehículo (100 % UIT). El código por sacar fuera de hora está en la Ordenanza 422-MVES (no verificado): no dar monto.
- **No competir con el OEFA**: el reporte guiado prepara el texto y deriva al **Servicio Nacional de Denuncias Ambientales (SINADA) del OEFA**, formulario en línea: https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias/#/bienvenida (ficha: https://www.gob.pe/913-servicio-nacional-de-denuncias-ambientales). Se puede denunciar de forma anónima; también por la línea gratuita 0800-10058. El antiguo enlace https://www.oefa.gob.pe/reportaresiduos/ ya redirige a la página general del OEFA (verificado el 13 dic 2026): no usarlo.
- Aviso visible: «Proyecto de hackathon. No es un servicio oficial de la Municipalidad ni del OEFA».

## Privacidad (regla del hackatón)

- Solo datos públicos o de prueba. No pedir nombre, DNI ni teléfono.
- Fotos y audios temporales en S3 con lifecycle de 1 día. En la demo, fotos propias sin personas identificables.

## Alcance

- **MVP, en orden de prioridad:**
  1. Estado ahora (`/status`), con ambas franjas, artículo y aviso de vigencia. Parámetro `now` para la demo (respuesta con `simulado: true`).
  2. «Pregúntale a Villa» (`/ask`, Bedrock con plan B local por palabras clave): preguntas libres, lectura fácil, ~80 palabras, cita de artículo.
  3. Voz (`/tts`, Polly): botón «Escuchar» en cada respuesta.
  4. Recordatorio `.ics` diario a las 17:00 (America/Lima).
  5. Reporte guiado: tipo de problema → foto (opcional, Rekognition) → referencia del lugar → texto listo → enlace al OEFA con instrucciones.
  6. Accesibilidad: micrófono grande, alto contraste, letra grande, lectura fácil, teclado, `aria-label`, nunca solo color.
- **Recortables** (se quitan en este orden): Transcribe (plan B: Web Speech API del navegador) → Rekognition → DynamoDB → Location.
- **Fuera de alcance:** cuentas de usuario, WhatsApp/push, app nativa, mapa propio (se enlaza el del OEFA).

Textos de la interfaz en español peruano, claros, cortos y en lectura fácil.
