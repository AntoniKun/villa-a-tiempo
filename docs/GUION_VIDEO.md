# Guion del video: Villa a Tiempo

**Duración objetivo: 4:30** (máximo permitido: 5:00; si pasa de 5:00 descalifican). Dejamos 30 segundos de margen.
**Quién habla:** A = Antonio, L = Leysi. Si prefieren, una sola voz lee todo.
**Ritmo:** unas 145 palabras por minuto, tranquilo y claro, como le hablarían a un vecino.

---

## Antes de grabar (lista de control)

- [ ] **Desactivar el modo oscuro forzado** del navegador del celular (Samsung Internet: Configuración → Diseño y menú; Chrome: `chrome://flags` → «Auto Dark Mode for Web Contents» en Default). Si no, los colores salen oscuros.
- [ ] **Abrir la página dos veces** en el celular antes de grabar, para que no salga la versión vieja guardada en caché.
- [ ] Tener a mano los enlaces de la demo con hora simulada:
  - Franja abierta: `https://villa-a-tiempo.amplify.app/?now=2026-12-14T18:30:00-05:00`
  - Franja cerrada: `https://villa-a-tiempo.amplify.app/?now=2026-12-14T21:00:00-05:00`
- [ ] **Foto propia** de basura o desmonte en una calle de VES, **sin personas ni placas legibles**.
- [ ] Grabar la pantalla del celular en vertical (grabador de pantalla del teléfono) y la de la PC con OBS o la Xbox Game Bar (`Win + G`).
- [ ] **Ocultar datos personales** en las capturas: el correo de la cuenta de Kiro, el número de cuenta de AWS (sale en la URL y arriba a la derecha de la consola) y los nombres de usuario de AWS. Basta con recortar o difuminar.
- [ ] Silenciar notificaciones del celular y de la PC (modo «No molestar»).
- [ ] Ensayar una vez con cronómetro.

---

## Escaleta (resumen)

| # | Tiempo | Bloque | En pantalla |
|---|---|---|---|
| 1 | 0:00 – 0:20 | Gancho | Calle de VES de noche, bolsas en la vereda |
| 2 | 0:20 – 0:55 | El problema | PDF de la ordenanza, tabla de horarios |
| 3 | 0:55 – 1:05 | La solución | Logo, nombre y URL |
| 4 | 1:05 – 2:55 | Demo en el celular | Grabación de pantalla del celular |
| 5 | 2:55 – 3:50 | Arquitectura en AWS | Diagrama y consola de AWS |
| 6 | 3:50 – 4:15 | Cómo lo construimos con Kiro | Kiro: steering, spec, tareas, pruebas |
| 7 | 4:15 – 4:30 | Cierre | Página, URL y equipo |

---

## Guion detallado

### 1. Gancho (0:00 – 0:20)

**Pantalla:** toma real de una calle de Villa El Salvador de noche, con bolsas en la vereda (sin personas). Texto sobre la imagen: «Villa El Salvador · 9:00 p. m.».

**A:** «En Villa El Salvador hay un horario nuevo para sacar la basura. ¿Lo conoces? La mayoría de vecinos no. Y desde enero de 2027, estas reglas serán obligatorias.»

### 2. El problema (0:20 – 0:55)

**Pantalla:** el PDF de la Ordenanza 542-MVES en El Peruano (página 4, la tabla) y luego una tarjeta simple con las dos franjas.

**L:** «La Ordenanza 542 dice que la basura se saca de cinco a ocho de la noche, y que el camión pasa de ocho de la noche a dos de la mañana, todos los días. Este año es de sensibilización: desde enero de 2027 las reglas serán obligatorias, y quien no las cumpla podrá recibir una multa. Pero todo eso está en un PDF legal. Los adultos mayores, las personas con baja visión o con poca experiencia digital no lo van a leer. Y si quieren denunciar un punto de basura ante el OEFA, no saben cómo hacerlo.»

### 3. La solución (0:55 – 1:05)

**Pantalla:** la página abierta en el celular, con la URL visible.

**A:** «Por eso creamos Villa a Tiempo: un asistente web, sin descargas, que se usa con la voz. El OEFA ya tiene dónde reportar; nosotros somos el puente para que cualquier vecino pueda usarlo.»

### 4. Demo en el celular (1:05 – 2:55)

**4a. ¿Puedo sacar mi basura ahora? (1:05 – 1:35)**
**Pantalla:** abrir el enlace de la franja abierta (18:30). Se ve «SÍ». Tocar «Escuchar» y dejar que suene unos segundos. Luego abrir el enlace de las 21:00: se ve «NO, LA FRANJA YA CERRÓ». Tocar A+ para agrandar la letra.

**L:** «Lo primero: ¿puedo sacar mi basura ahora? La respuesta es directa: sí o no, con la hora de Lima. Siempre muestra las dos franjas por separado y avisa que la ordenanza rige desde 2027. Si no puedes leer bien, la app te lo dice en voz alta, y puedes agrandar la letra.»

**4b. Pregúntale a Villa (1:35 – 2:10)**
**Pantalla:** tocar «Hablar» y decir: «¿Puedo quemar basura?». Aparece la respuesta: primero lo que sí se debe hacer, luego el artículo 13 y la multa explicada (qué es la UIT). Tocar «Escuchar». Después escribir una pregunta que no está en la ordenanza, por ejemplo «¿cuánto cuesta un pasaje a Cusco?», y mostrar que responde «No lo dice la ordenanza; consulta con la Municipalidad de VES».

**A:** «También puedes preguntar con tus palabras. La respuesta sale en lectura fácil y cita el artículo de la ordenanza. Y si la ordenanza no lo dice, no inventa: te manda a la Municipalidad.»

**4c. Recordatorio (2:10 – 2:20)**
**Pantalla:** tocar «Recordatorio diario» y mostrar el evento de las 17:00 en Google Calendar, repitiéndose todos los días.

**L:** «Con un toque agregas un recordatorio diario a las cinco de la tarde en tu calendario.»

**4d. Reporte guiado (2:20 – 2:55)**
**Pantalla:** «Reportar un problema» → «Basura acumulada» → tomar la foto propia → escribir la referencia («Jr. Los Álamos, frente al parque») → aparece el texto con «Elementos detectados en la foto: basura» → «Copiar texto» → «Abrir formulario del OEFA» (se ve el formulario oficial del SINADA).

**A:** «Y si ves un punto de basura, la app te guía en cuatro pasos: qué problema es, una foto, dónde está, y te deja el texto listo. Con inteligencia artificial reconoce lo que hay en la foto, y si detecta personas te recomienda no adjuntarla, para cuidar su privacidad. Al final copias el texto y lo pegas en el formulario oficial de denuncias del OEFA, que puede ser anónimo.»

### 5. Arquitectura en AWS (2:55 – 3:50)

**Pantalla:** `docs/arquitectura.png` a pantalla completa. Luego, cortes rápidos de 2 o 3 segundos cada uno, con los datos personales ocultos: la Lambda, la API en API Gateway, el bucket de S3 con la regla de 1 día, la alarma de CloudWatch, la app en Amplify y el `template.yaml`.

**L:** «Todo corre en AWS, en la región de Ohio. El frontend está en Amplify y se publica solo desde GitHub. La página habla con API Gateway y una función Lambda en Python, que calcula la hora de Lima sin inteligencia artificial: la hora nunca la decide un modelo. Amazon Polly convierte las respuestas en voz, Rekognition analiza las fotos, y S3 guarda audios y fotos solo por un día. CloudWatch vigila errores, y toda la infraestructura está como código en una plantilla de AWS SAM.»

**A:** «Para las preguntas, la app está preparada para Amazon Bedrock. Como nuestra cuenta es del plan gratuito, y ahí Bedrock no tiene cuota de uso, hoy responde con un buscador sobre la ordenanza. Activarlo es cambiar una sola variable. Y el costo hasta hoy: cero dólares, con un presupuesto de alerta de cinco.»

### 6. Cómo lo construimos con Kiro (3:50 – 4:15)

**Pantalla:** Kiro con el panel de steering (product, tech y structure), luego la spec (requirements, design y tasks con las tareas marcadas) y una terminal con `162 passed`.

**L:** «Lo construimos con Kiro. Primero escribimos el steering con las reglas de la ordenanza, después Kiro generó la especificación: requisitos, diseño y más de cien tareas, que fuimos ejecutando por olas, con 162 pruebas automáticas. Cuando se acabaron los créditos, nos apoyamos en Claude Code.»

### 7. Cierre (4:15 – 4:30)

**Pantalla:** la página en el celular con la URL grande: `villa-a-tiempo.amplify.app`, y los nombres del equipo.

**A:** «Villa a Tiempo: para que nadie en Villa El Salvador se quede sin saber cuándo sacar su basura. Somos Desvelados Yamtonio. Gracias.»

---

## Si el video se pasa de tiempo (recortes en orden)

1. El ejemplo de la pregunta fuera de tema (4b): ahorra unos 8 segundos.
2. El recordatorio en Google Calendar (4c): deja solo la frase, unos 6 segundos.
3. Los cortes de la consola de AWS (bloque 5): deja solo el diagrama, unos 10 segundos.

**Nunca recortar:** el estado SÍ y NO, la pregunta con cita del artículo, el reporte con foto, el diagrama de AWS y Kiro.

## Si el mentor confirma créditos de Bedrock

Cambiar el párrafo de Bedrock del bloque 5 por: «Para las preguntas usamos Amazon Bedrock con Claude Haiku, que responde solo con el texto de la ordenanza y siempre cita el artículo.» Y en la demo 4b se verá `fuente: bedrock`.
