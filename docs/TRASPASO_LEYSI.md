# Traspaso a Leysi: dónde nos quedamos y cómo seguir

> **Para Leysi:** lee las secciones 1 a 4 antes de abrir Kiro. Son unos 15 minutos y evitan gastar créditos de más.
> **Para el Claude de Leysi:** este archivo es tu contexto principal. Léelo completo, luego `CLAUDE.md`, `.kiro/steering/*.md` y `.kiro/specs/villa-a-tiempo/tasks.md`. Las reglas de la sección 2 son obligatorias.

Última actualización: domingo 13 dic 2026, ~14:00 (hora de Lima). Autor: Antonio, con apoyo de Claude Code.

---

## 1. Resumen en 30 segundos

- **Proyecto:** Villa a Tiempo, un asistente web por voz para cumplir la Ordenanza 542-MVES (residuos, Villa El Salvador). Hackatón «AWS desde cero», Reto 3.
- **Entrega:** lunes 14 dic 2026. Meta interna: **todo listo antes de las 21:00 (Lima)**. Cierre oficial: 15 dic 00:59 (Lima).
- **Regla del hackatón:** el código del producto lo escribe **Kiro**. Claude solo revisa, depura y escribe documentación.
- **Estado:** la spec de Kiro está aprobada y las **olas 0 y 1 están hechas** (esqueleto y `estado.py` con 112 tests en verde). Siguen las olas 2 a 9.
- **Problema:** a la cuenta de Kiro de Antonio **no le quedan créditos** (48,3/50 del plan Free). **Las olas siguientes las ejecuta Leysi con su propia cuenta de Kiro.** Sus 50 créditos alcanzan **si se usan bien** (sección 5).
- **Reparto:** Leysi ejecuta las olas con Kiro y hace push. Antonio despliega en AWS (`sam deploy`, Amplify) desde su PC, porque las credenciales de AWS están solo ahí. Leysi **no necesita AWS**.

---

## 2. Reglas que no se rompen

1. **Solo con tu propia cuenta de Kiro**, en tu PC. No compartimos contraseñas ni creamos cuentas extra para conseguir créditos: va contra los términos de Kiro y AWS y podría descalificarnos.
2. **Una ola por mensaje** en el chat de Kiro. **Nunca** usar «Run all tasks» ni «Start task» en cada subtarea, y **nunca** pedirle que regenere la spec.
3. **No tocar** `backend/data/horarios.json`: es un dato revisado a mano. Kiro ya lo vació una vez y se restauró desde git. Si un diff lo modifica, **rechaza ese cambio**.
4. `backend/data/ordenanza.json` tiene hoy **2 artículos ficticios** de prueba. El contenido real se cura aparte desde el PDF (`docs/fuentes/`). Kiro **no debe inventar** artículos, textos ni montos de multa.
5. Kiro **no ejecuta nada de AWS**: ni `sam build`, `sam deploy`, `aws ...` ni Amplify. Esas tareas las hace Antonio (sección 6).
6. Antes de empezar: `git pull`. Al terminar cada ola: tests en verde, commit y `git push`. **Una sola persona trabaja con Kiro a la vez**, para no generar conflictos.
7. Reglas de dominio (detalle en `.kiro/steering/product.md`):
   - Franja para sacar basura: **17:00–20:00**. Camión: **20:00–02:00** (art. 14). Mostrar siempre **las dos**, por separado.
   - El camión es «horario oficial programado; la hora real puede variar».
   - La ordenanza **rige desde enero de 2027** (2026 es sensibilización). Decirlo siempre que se hable de multas.
   - El reporte **no compite con el OEFA**: prepara el texto y deriva al formulario de denuncias ambientales (SINADA) del OEFA: https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias/#/bienvenida (el antiguo enlace de Reporta Residuos ya no funciona).
   - Aviso visible: «Proyecto de hackathon. No es un servicio oficial de la Municipalidad ni del OEFA».
   - Privacidad: no pedir nombre, DNI ni teléfono.

---

## 3. Decisiones técnicas ya tomadas (no cambiarlas)

| Tema | Decisión | Por qué |
|---|---|---|
| Región AWS | **us-east-2** (Ohio) | Es la home region de la cuenta (plan gratuito tipo «Proyecto»); las demás regiones están bloqueadas. |
| Bedrock (`/ask`) | **Bloqueado**: cuota diaria de tokens = 0 en el plan gratuito, para todos los modelos. | Se probó con Nova, Llama, Mistral y Claude Haiku 4.5 (formulario de Anthropic ya enviado). |
| `/ask` | **Plan B local** por palabras clave sobre `ordenanza.json`, `ASK_MODO=local` por defecto, campo `fuente: "local"`. El código de Bedrock queda listo por si se libera la cuota. | Garantiza que la demo funcione. |
| Polly (`/tts`) | Motor **standard**, voz **Lupe** (`es-US`). | En us-east-2 no hay voces neural. |
| Credenciales AWS | `aws login` en la PC de Antonio (rol temporal). Sin usuario IAM ni llaves. | Nada secreto en el repo. |
| Imports Python | Paquete `src`: `from src.estado import calcular_estado`. `Handler: src.app.lambda_handler`, `CodeUri: backend/`. | Si no, Lambda falla con `ModuleNotFoundError`. |
| JSON de datos | `Path(__file__).resolve().parent.parent / "data" / "ordenanza.json"` | Funciona igual en Lambda y en pytest. |
| Sin Docker | Nada de `sam local`. Se prueba con pytest y se despliega directo. | No hay Docker instalado. |
| Shell | Windows PowerShell 5.1: **no acepta `&&`**. Hay que usar `;` o comandos separados. | Kiro a veces intenta `&&` y falla; no es grave, reintenta. |

---

## 4. Puesta a punto de la PC de Leysi (antes de gastar un solo crédito)

Haz cada paso y marca la casilla. Si algo falla, **detente** y avisa a Antonio por WhatsApp.

### 4.1 Instalar herramientas

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id Amazon.Kiro -e
```

Cierra y vuelve a abrir PowerShell. Comprueba:

```powershell
git --version
python --version
```

- [ ] `git --version` muestra una versión.
- [ ] `python --version` muestra **Python 3.12.x**.

### 4.2 Aceptar la invitación de GitHub

- [ ] Abre https://github.com/AntoniKun/villa-a-tiempo/invitations (o el correo de GitHub) y pulsa **Accept invitation**. Sin esto no podrás hacer `push`.

### 4.3 Clonar el repo e identificarte en git

```powershell
mkdir C:\dev
cd C:\dev
git clone https://github.com/AntoniKun/villa-a-tiempo.git
cd villa-a-tiempo
git config user.name "Leysi"
git config user.email "TU_CORREO_DE_GITHUB"
```

- [ ] Existe la carpeta `C:\dev\villa-a-tiempo` con `backend`, `docs`, `frontend` y `.kiro`.

### 4.4 Comprobar que el proyecto corre ANTES de usar Kiro

```powershell
python -m pip install -r backend/requirements-dev.txt
python -m pytest backend/tests -q
```

- [ ] La última línea dice **`112 passed`** (puede salir `1 warning`; es normal).

Si no dice 112 passed, **no sigas**: copia el error y mándalo.

### 4.5 Prueba de conexión con GitHub (push de prueba)

Esto comprueba que **puedes subir cambios y que Antonio los ve**. Agrega tu fila en la tabla de la **sección 9** de este mismo archivo (al final), guarda y luego:

```powershell
git add docs/TRASPASO_LEYSI.md
git commit -m "Leysi: prueba de conexión con el repo"
git push
```

- [ ] La primera vez se abre una ventana de **Git Credential Manager** → **Sign in with your browser** → entra con **tu** cuenta de GitHub → **Authorize**.
- [ ] `git push` termina sin error (verás algo como `main -> main`).
- [ ] Antonio confirma que ve tu commit en https://github.com/AntoniKun/villa-a-tiempo/commits/main

### 4.6 Abrir el proyecto en Kiro

1. Abre Kiro → **File → Open Folder** → `C:\dev\villa-a-tiempo`.
2. Inicia sesión con **tu** cuenta (Google, GitHub o AWS Builder ID).
3. Recarga la ventana: `Ctrl+Shift+P` → **Developer: Reload Window**.
4. En el panel de Kiro (ícono del fantasma):
   - [ ] **Agent Steering & Skills → Workspace** muestra `product`, `structure` y `tech`.
   - [ ] **Specs** muestra `villa-a-tiempo` con Requirements, Design y Tasks.
   - [ ] En `tasks.md`, las tareas **1.1 a 3.6 están marcadas `[x]`**.
5. Abajo, en la barra de estado, anota tus créditos: **Kiro Free X / 50**.
6. Si aparece un aviso de Python que propone crear un entorno virtual, pulsa la **X** (no lo crees).

Si los 3 steering no aparecen en «Workspace», recarga la ventana otra vez: nos pasó al principio y se arregló así.

---

## 5. Cómo trabajar con Kiro sin desperdiciar créditos

- Usa el **chat de Kiro** (panel derecho) con **un solo mensaje por ola**. Copia los mensajes de la sección 7 **tal cual**.
- Selector de abajo: deja **Spec** y **Accept file changes** (o **Supervised** si quieres aprobar cada archivo).
- Si el selector de modelo (**Auto**) ofrece uno más barato, úsalo en olas simples (2, 3, 5).
- Si aparece «You're using credits faster than your rate limit allows. Retrying in 5 min», **no hagas nada**: espera, se reintenta solo y no gasta de más.
- Antes de pedirle arreglos a Kiro, **pásale el error a Claude** para que lo diagnostique y escriba un mensaje corto y preciso para Kiro. Cada mensaje vago a Kiro cuesta créditos.
- **Presupuesto estimado:** ~3 a 5 créditos por ola. Si tras una ola te quedan **menos de 8**, avisa antes de seguir.

### Rutina por ola

```powershell
git pull
```

1. Pega en Kiro el mensaje de la ola (sección 7) y espera a que termine.
2. Revisa en **View changes** que no haya tocado `horarios.json` ni inventado contenido en `ordenanza.json`.
3. Corre:

```powershell
python -m pytest backend/tests -q
```

4. Si todo está en verde:

```powershell
git add -A
git commit -m "Ola N con Kiro: <resumen corto>"
git push
```

5. Avisa a Antonio: «Ola N subida, X passed, me quedan Y créditos».

---

## 6. Qué hace Antonio (no Leysi ni Kiro)

- Desplegar con `sam build` y `sam deploy` desde su PC (tiene `aws login`).
- Probar la API con `curl` después de cada despliegue.
- Conectar **Amplify Hosting** al repo y pasar la URL real del API para `frontend/config.js`.
- Actualizar CORS con el dominio de Amplify.
- Curar `ordenanza.json` real desde el PDF, con apoyo de Claude, y verificarlo con Leysi.

Las tareas de `tasks.md` que dicen «Ejecutar `sam ...`», «curl», «Conectar Amplify» o «Verificar en CloudWatch» son de Antonio: **Kiro no las ejecuta**. Leysi las deja sin marcar.

---

## 7. Mensajes listos para Kiro (uno por ola, en este orden)

> Pega cada bloque completo en el chat de Kiro. Espera a que termine, corre pytest, haz push y recién después pasa al siguiente.

### Ola A — Olas 2 y 3 (`ics.py` + router con `/status` y `/reminder.ics`)

```
Implementa en un solo paso la Wave 2 (tareas 4.1 a 5.3) y la Wave 3 (tareas 6.1 a 7.6) de .kiro/specs/villa-a-tiempo/tasks.md. Márcalas como completadas.
Agrega además estos ajustes:
1) En app.py, si el parámetro `now` llega sin zona horaria, interprétalo como hora de America/Lima (no UTC). Agrega un test.
2) En estado.py, el mensaje entre 20:00 y 01:59:59 debe empezar con «Ya no puedes sacar la basura; la franja cerró a las 20:00.» y luego decir que el camión pasa de 20:00 a 02:00 según el horario oficial programado y que la hora real puede variar (art. 14). Ajusta los tests si hace falta.
3) En estado.py, cambia «Recuerda usar bolsas bien cerradas.» por «Usa una bolsa negra bien cerrada (art. 9).» y borra la variable `proxima` que no se usa.
No ejecutes nada de AWS ni sam. No modifiques backend/data/horarios.json ni backend/data/ordenanza.json.
Al final corre: python -m pytest backend/tests -q
```

### Ola B — Wave 3.5, solo la tarea 7.7 (`template.yaml` mínimo)

```
Implementa solo la tarea 7.7 de tasks.md (template.yaml mínimo con la función y el HttpApi con CorsConfiguration para GET /status y GET /reminder.ics, Handler src.app.lambda_handler, CodeUri backend/, ASK_MODO local, región us-east-2). Márcala como completada.
No ejecutes sam build, sam deploy, curl ni ningún comando de AWS: las tareas 7.8 a 7.11 las hace Antonio a mano. No modifiques backend/data/.
Al final corre: python -m pytest backend/tests -q
```

→ **Después de esta ola, Antonio despliega** y comparte la URL del API. Se puede seguir con la ola C mientras tanto.

### Ola C — Wave 4 (`/ask` con plan B local)

```
Implementa la Wave 4 completa de tasks.md (tareas 8.1 a 11.5) y márcalas como completadas.
Recuerda: ASK_MODO por defecto "local"; el plan B usa palabras_clave, normaliza tildes, quita stopwords en español y añade la vigencia cuando es_multa_o_prohibicion es true; la respuesta siempre incluye `fuente`.
Los tests deben usar un ordenanza.json de prueba propio (fixture en backend/tests), no depender del contenido real de backend/data/ordenanza.json, porque ese archivo se reemplazará por el texto curado.
No ejecutes nada de AWS. No modifiques backend/data/.
Al final corre: python -m pytest backend/tests -q
```

### Ola D — Wave 5 (`/tts` con Polly)

```
Implementa la Wave 5 de tasks.md (tareas 12.1 a 14.3, incluida la 13.3 que solo edita template.yaml) y márcalas como completadas, excepto cualquier paso de deploy.
Polly: Engine "standard", VoiceId "Lupe", LanguageCode "es-US", OutputFormat "mp3". El cliente S3 se crea con region_name="us-east-2" y signature_version "s3v4" para que las URL prefirmadas funcionen.
No ejecutes nada de AWS. No modifiques backend/data/.
Al final corre: python -m pytest backend/tests -q
```

### Ola E — Wave 8 (frontend accesible), sin las tareas 22.3 y 22.4

```
Implementa la Wave 8 de tasks.md (tareas 20.1 a 22.2) y márcalas como completadas. Las tareas 22.3 y 22.4 (Amplify y dominio) las hace Antonio: déjalas sin marcar.
Requisitos clave: HTML/CSS/JS sin framework ni build; móvil primero; letra grande (mínimo 18px), alto contraste, botones de 44x44 px, foco visible, aria-label en todos los botones, nunca solo color; las dos franjas siempre visibles y separadas («Puedes sacar: 17:00–20:00» y «Camión: 20:00–02:00»); aviso de hackathon visible; botón «Escuchar» que llama a /tts; micrófono con Web Speech API si existe; enlace al .ics; reporte guiado en 4 pasos (tipo → foto opcional → referencia → texto listo con botón «Copiar texto», instrucciones numeradas para Reporta Residuos y botón al enlace del OEFA).
Si el frontend llama a /upload-url o /report/analyze y esas rutas aún no existen, que muestre un mensaje amable y permita seguir sin foto.
Textos en español peruano, cortos y en lectura fácil. No modifiques backend/.
```

### Ola F — Wave 6 (reporte guiado: `/upload-url` y `/report/analyze`)

```
Implementa la Wave 6 de tasks.md (tareas 15.1 a 18.4) y márcalas como completadas.
instrucciones_oefa: lista numerada corta en lectura fácil para usar Reporta Residuos (https://www.oefa.gob.pe/reportaresiduos/). REKOGNITION_ENABLED es "false" por defecto. El cliente S3 usa region_name="us-east-2" y signature_version "s3v4".
No ejecutes nada de AWS. No modifiques backend/data/.
Al final corre: python -m pytest backend/tests -q
```

### Ola G — Wave 7 (`template.yaml` completo)

```
Implementa las tareas 19.1 a 19.5 de tasks.md (template.yaml completo: todas las rutas, bucket con lifecycle de 1 día y CORS, IAM mínima con los dos ARN de Bedrock, alarma con Dimensions FunctionName) y márcalas como completadas. La 19.6 (sam deploy) la hace Antonio: déjala sin marcar.
No ejecutes sam ni nada de AWS. No modifiques backend/data/.
Al final corre: python -m pytest backend/tests -q
```

La **Wave 9** (verificación final) la hacen Antonio y Claude con `curl`, el navegador y el celular; **no gasta créditos**.

### Si se acaban los créditos a mitad de camino

Lo mínimo para una demo es: **Ola A + Ola B + Ola C + Ola E**. Con eso funcionan `/status`, `/reminder.ics`, `/ask` (plan B) y una pantalla accesible. `/tts` (Ola D) es lo siguiente en valor. El reporte (Ola F) puede quedar solo en el frontend (texto + copiar + enlace OEFA) sin foto.

---

## 8. Guía para el Claude de Leysi

**Rol:** apoyo, no autor. Kiro escribe el código del producto. Tú:
- Explicas a Leysi qué hacer, paso a paso y en español sencillo.
- Revisas los diffs de Kiro contra las reglas de la sección 2 y la spec (`.kiro/specs/villa-a-tiempo/`).
- Diagnosticas errores de pytest o de git y redactas **mensajes cortos y precisos para Kiro** que gasten pocos créditos.
- **No escribes código del producto** (backend o frontend), salvo que Leysi lo pida explícitamente y entienda la regla del hackatón.
- **No ejecutas nada de AWS** y no pides ni manejas credenciales.

**Contexto que debes leer, en este orden:**
1. Este archivo.
2. `CLAUDE.md` y `.kiro/steering/product.md`, `tech.md`, `structure.md`.
3. `.kiro/specs/villa-a-tiempo/tasks.md` (qué está `[x]` y qué falta), luego `design.md` solo en la parte que toque la ola actual.
4. `docs/plan.md` si necesitas el porqué del alcance.

**Al revisar cada ola, comprueba:**
- `python -m pytest backend/tests -q` en verde y el número de tests **sube** (nunca baja).
- `git diff --stat` no incluye `backend/data/horarios.json`.
- Los imports usan `from src.<módulo> import ...`.
- Ningún texto inventa artículos o montos de multa; las respuestas citan «(art. N)» y mencionan la vigencia 2027 al hablar de multas.
- Región `us-east-2`, Polly `standard`/`Lupe`, `ASK_MODO` `local` por defecto.
- El frontend muestra las dos franjas separadas y el aviso de hackathon.

**Errores conocidos:**
- `El token '&&' no es un separador de instrucciones válido`: es PowerShell 5.1. Usar `;` o comandos separados.
- Aviso de «crear entorno virtual» de Python: cerrar, no crear.
- Límite de velocidad de Kiro: esperar 5 min.
- Steering que no aparece en Kiro: Developer: Reload Window.

---

## 9. Registro de traspaso (prueba de conexión con el repo)

Agrega una fila aquí como prueba de push (paso 4.5) y cada vez que termines una ola.

| Fecha y hora (Lima) | Quién | Qué hizo | Tests | Créditos de Kiro restantes |
|---|---|---|---|---|
| 13 dic, 14:00 | Antonio | Spec + olas 0 y 1; este documento | 112 passed | 1,7 / 50 |
| 13 dic, 14:07 | Leysi | Puesta a punto (sección 4) y prueba de conexión con el repo | 112 passed | 50 / 50 |
| 13 dic, 15:05 | Leysi | Ola A: ics.py, router /status y /reminder.ics (Kiro adelantó ask, tts y reporte, sin marcar) | 156 passed | ~41 / 50 |
| 13 dic, 15:20 | Leysi | Ola B: template.yaml mínimo (sin StageName, etapa $default). Listo para `sam deploy` de Antonio | 156 passed | 40 / 50 |
| 13 dic, 15:33 | Leysi | Ola C: /ask plan B (tareas 8.1–11.5), ruta POST /ask en template.yaml, cita del Artículo Segundo (mal nombrada como disposición; se corrige en la Ola D), artículos citados por Bedrock. Antonio debe redesplegar | 159 passed | 36,9 / 50 |
| 13 dic, 15:45 | Antonio | Primer deploy (stack villa-a-tiempo, us-east-2). API: https://x0x4c3lzh2.execute-api.us-east-2.amazonaws.com — /status, /reminder.ics y CORS probados con curl; `frontend/config.js` ya tiene la URL | 156 passed | — |
| 13 dic, 16:10 | Antonio | Redeploy con POST /ask en línea (plan B local). Probado: quemar → art. 13, horario → art. 14, desmonte → art. 8, fuera de tema → deriva a la Municipalidad. Pendiente: la cita del Artículo Segundo sale como «Segunda Disposición Complementaria» (incorrecto) | 159 passed | 36,9 / 50 (compañera) |
| 13 dic, 16:20 | Leysi | Ola D: /tts con Polly (tareas 12.1–14.3), MediaBucket con lifecycle de 1 día, ruta POST /tts, cliente S3 con s3v4. Cita corregida a «(artículo segundo de la Ordenanza 542-MVES)», verificada en el PDF. Antonio debe redesplegar | 159 passed | 32,7 / 50 |
| 13 dic, 16:50 | Antonio | Redeploy Ola D: bucket S3 de media (lifecycle 1 día en tts/, fotos/, audios/; acceso público bloqueado) y POST /tts en línea; MP3 de Lupe probado. Arreglo en template.yaml: CloudFormation no acepta `Filter:` en las reglas de lifecycle, se usa `Prefix:` directo. Cita del artículo segundo verificada en vivo | 159 passed | 32,7 / 50 (compañera) |
| 13 dic, 15:57 | Leysi | Ola E: frontend accesible (tareas 20.1–22.2): estado con las dos franjas, Pregúntale a Villa con micrófono, Escuchar, .ics y reporte guiado en 4 pasos con texto local si /report/analyze no está. Probado en el navegador contra la API real. Corregidos el salto al reporte al cargar y el estado repetido. Listo para Amplify (22.3–22.4, Antonio) | 159 passed | ~27,8 / 50 |
| 13 dic, 16:25 | Leysi | Ola F + Ola G: reporte guiado (15.1–18.4) con destino SINADA del OEFA en reporte.py y en la página (instrucciones, botón, anónimo y 0800-10058); template.yaml completo (19.1–19.5): POST /upload-url y /report/analyze, REKOGNITION_ENABLED false, permisos de Rekognition y Bedrock, alarma de errores. Extras en la página: aviso de vigencia, 3 preguntas de ejemplo, refresco del estado cada minuto y `?now=` para la demo. Probado en local contra la API. Antonio debe redesplegar (19.6). Falta en ordenanza.json art. 16: cambiar «Reporta Residuos» por el formulario SINADA (lo hace Antonio) | 159 passed | 22,76 / 50 |
| 13 dic, 17:10 | Antonio | Amplify conectado: https://villa-a-tiempo.amplify.app (se redespliega solo con cada push a main). CORS del API y del bucket restringido a ese dominio y a http://localhost:8765. Para probar en local: `python -m http.server 8765 --directory frontend` y abrir http://localhost:8765 (abrir index.html con doble clic ya no funciona por CORS) | 159 passed | 27,85 / 50 (compañera) |
| 13 dic, 18:10 | Antonio | Deploy de olas F y G: /upload-url y /report/analyze en línea, alarma VillaAtiempo-LambdaErrors creada. Probado: subir foto (PUT 200 y CORS de S3 desde Amplify), borrador con pasos SINADA, 400 en entradas inválidas. Rekognition funciona en la cuenta (sigue apagado). Art. 16 de ordenanza.json apunta al formulario de denuncias del OEFA | 159 passed | 20,9 / 50 (compañera) |
| 13 dic, 16:35 | Leysi | Arreglo de Rekognition con Kiro: analizar() usaba «fotos» como nombre de bucket (DetectLabels fallaba en silencio). Ahora recibe bucket=BUCKET_NAME y Name=s3_key completo; etiquetas traducidas al español y sin duplicados. Antonio debe redesplegar | 159 passed | 18,2 / 50 |
| 13 dic, 17:02 | Leysi | Rediseño accesible del frontend con Kiro (botones A−/A+, barra inferior, chips de preguntas, vista previa de foto, Atkinson Hyperlegible) y aviso de privacidad si Rekognition detecta personas (`aviso_privacidad`). Borrador: «Tengo una foto del problema para adjuntar.». Título nocturno «NO, LA FRANJA YA CERRÓ» y nota «(art. 14: horario programado, puede variar)». Probado en móvil contra la API. Antonio debe redesplegar (cambió reporte.py) | 162 passed | por anotar |
| 13 dic, 16:40 | Antonio | Deploy con Rekognition activo (f96f25b + aee2c81). Flujo con foto: PUT 200, /report/analyze 200 en <1 s y sin avisos «Rekognition no disponible» en CloudWatch. Falta probar con una foto real de basura. Pendiente menor: el borrador aún dice «Se adjunta foto como evidencia.» | 159 passed | 18,2 / 50 (compañera) |
| 13 dic, 17:30 | Antonio | Redeploy del rediseño (646d17f): aviso_privacidad en vivo y borrador con «Tengo una foto del problema para adjuntar». Página revisada en tamaño celular: estados SÍ y «NO, LA FRANJA YA CERRÓ» con los colores de VES. Si alguien ve el diseño viejo, es caché del navegador: recargar con Ctrl+F5 o borrar caché | 162 passed | 10,8 / 50 (compañera) |
| 13 dic, 17:32 | Leysi | Tipografía Lexend e íconos Material Symbols Rounded en vez de emojis (21 íconos, todos con aria-hidden). Probado en móvil: fuentes cargan, sin emojis restantes, estados SÍ / NO / «NO, LA FRANJA YA CERRÓ», Escuchar, preguntas y mosaicos del reporte funcionan. Solo frontend: no requiere sam deploy | 162 passed | por anotar |
| 13 dic, 18:20 | Antonio | Revisado el commit 5ddcdd3 (Lexend + Material Symbols): se ve bien. Los navegadores que ya visitaron la página seguían usando el CSS y el JS viejos (caché), así que en index.html los enlaces llevan ahora `?v=20261213b`. **Regla:** cada vez que cambien styles.css, app.js o config.js, suban ese número (por ejemplo `?v=20261214a`). Quedan 2 emojis en mensajes de app.js (📎 y ⚠️ de la foto) | 162 passed | 4,1 / 50 (compañera) |
| 13 dic, 17:38 | Leysi | Botón del micrófono como píldora «Hablar» (64 px de alto, sin desbordar en móvil) y campo de pregunta con min-width: 0. Versión subida a `?v=20261213c`. Probado en móvil (375 px): el CSS nuevo carga y el botón y el campo no se solapan | 162 passed | ~4 / 50 |
| 13 dic, 18:45 | Antonio | Los organizadores confirmaron en Discord que, si se acaban los créditos de Kiro, se pueden usar otras IA para seguir; lo que se evalúa es el uso de servicios de AWS. CLAUDE.md actualizado. Botón «Hablar» (5c3d562) revisado: funciona; se oculta a propósito en navegadores sin dictado por voz (Firefox y otros) | 162 passed | ~4 / 50 (compañera) |
| 13 dic, 19:00 | Antonio (con Claude) | Botón «Hablar» siempre visible: si el navegador no permite dictar, muestra «Este navegador no permite dictar. Escribe tu pregunta o abre la página en Google Chrome.»; también avisa si se niega el permiso del micrófono o no se oye nada. Versión de assets: ?v=20261213d | 162 passed | ~4 / 50 (compañera) |
