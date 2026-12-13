# Villa a Tiempo — Contexto completo para Claude Code

> **📌 Documento histórico.** Es el contexto inicial del proyecto, escrito antes del plan aprobado ([`../plan.md`](../plan.md)). Se conserva por la investigación del problema, pero **varios datos ya no están vigentes** (por ejemplo, el enlace de Reporta Residuos, la región us-east-1 en algunas partes o Bedrock como pieza central). Lo vigente está en el [README](../../README.md).

> Documento de traspaso. Reúne todo lo decidido sobre el hackathon, el problema, la idea y el plan.
> Úsalo como `CLAUDE.md` (o pégalo al inicio de la sesión) para que Claude Code arme y ejecute el plan de implementación.
> Equipo: **Desvelados Yamtonio** — Antonio (AntoniKun) y Leysi (Yamwin). Primera hackathon de ambos.

---

## 1. El hackathon (reglas que NO se pueden romper)

- **Evento:** Hackathon AWS desde cero – Powered by AWS (Código Facilito + AWS). Virtual.
- **Inicio:** 11 dic 2026, 17:00 (UTC-6).
- **Cierre de entrega:** **14 dic 2026, 23:59 (UTC-6) = lunes 15 dic, 00:59 hora de Lima.** Meta interna: todo listo el **domingo 14 a las 21:00 (hora de Lima)**.
- **Ganadores:** 17 dic, en vivo por YouTube.
- **Reto elegido:** 🟥 **RETO 3: Impacto Social**.
  - Enunciado: «Construir una solución que facilite una actividad digital de tu elección, **guiando a un usuario paso a paso** a realizar una tarea» (comprender instrucciones, completar un formulario, traducir información, etc.). Orientado a personas con discapacidad o con barreras lingüísticas, tecnológicas, económicas o contextuales.
- **Requisitos obligatorios para todos los retos:**
  1. Entregable = **aplicación web funcional publicada en AWS con URL pública**.
  2. Usar **al menos un servicio de AWS**.
  3. Solo **datos públicos o de prueba**. Nunca exponer información personal de personas reales.
  4. Proyecto **original**, desarrollado entre el 11 y el 14 de diciembre.
- **Entregables:**
  1. Repositorio **público** en GitHub con README.
  2. Enlace de la demo en línea (página web funcional).
  3. **Video de máximo 5 minutos** (si se pasa, queda DESCALIFICADO): objetivo, componentes principales, demo funcional y **cómo se usaron los servicios de AWS**. Un solo video por equipo. Se puede mostrar código sin información sensible.
- **Criterios de evaluación:**
  - **Uso de servicios de AWS: 35 %** (se evidencia en la arquitectura y las herramientas).
  - Impacto tecnológico: 25 % (necesidad real).
  - Innovación: 25 % (ventaja frente a lo existente; suman el diagrama de arquitectura y los casos de uso).
  - Software funcional y entregables: 15 %.
- **Herramienta:** la página oficial dice «construye tu proyecto con la ayuda de **Kiro**» (IDE con IA de AWS). Conviene mencionarlo o usarlo en alguna parte (por ejemplo, specs o partes del código) y contarlo en el video/README.
- **Mentores:** escribir `@mentor` en el chat del equipo en codigofacilito.com.
- **Equipo en la plataforma:** soporte aprobó el cambio a «Desvelados Yamtonio» (puede tardar 24 h en verse). En la **entrega final deben figurar ambos integrantes**.
- Bases: https://docs.google.com/document/d/1a_VtJGOy73gJfVEM7DVsCtPIGcwXSRHJuL03NWt0dEY/edit · Página: https://codigofacilito.com/aws/hackathon

---

## 2. El problema (verificado con fuente oficial)

**Fuente principal:** Ordenanza N.° 542-MVES, Municipalidad de Villa El Salvador, del 29 abr 2026, publicada en El Peruano el 10 may 2026.
- Ficha: https://www.gob.pe/institucion/munivillaelsalvador/normas-legales/8117064-542-mves
- PDF El Peruano: https://cdn.www.gob.pe/uploads/document/file/9949095/8117064-ordenanza-n-542-mves-publicacion-en-el-peruano.PDF?v=1778532751
- PDF municipal: https://cdn.www.gob.pe/uploads/document/file/9949094/8117064-ordenanza-n-542-mves.pdf?v=1778532751

### Datos clave de la ordenanza
| Tema | Qué dice | Artículo |
|---|---|---|
| Franja para sacar residuos | **05:00 p. m. – 08:00 p. m.** | Art. 14 |
| Horario del camión | **08:00 p. m. – 02:00 a. m.** (único horario) | Art. 14 |
| Cobertura | **Mismo horario para los 13 sectores** (I–XI, XIII, XIV; no hay XII en la tabla) | Art. 14 |
| Frecuencia | **Diaria, de lunes a domingo** | Art. 15 |
| Cómo entregar | **Bolsa negra bien cerrada**, en puntos de acopio o donde se estacione el camión según la microruta; mantener limpia la vereda | Art. 9 |
| Separación | Separar orgánicos e inorgánicos (Programa Municipal **Recicla VES**) | Art. 4 b |
| Prohibido | Sacar residuos fuera de horario o botarlos en la vía pública → **multa** | Art. 18 |
| Prohibido | Quemar residuos (vía pública, vivienda, terrenos) | Art. 13 |
| Desmonte | Gestionarlo con una EO-RS o con el servicio especial municipal (TUSNE) | Art. 8 |
| No entregar | A recicladores informales no registrados | Art. 7 |
| Vigilancia | Juntas vecinales verifican horarios y rutas | Art. 16 |
| Multas nuevas | 03-149 romper bolsas (10 % UIT); 03-151 incinerar en vía pública (50 % UIT); 03-150 mercados sin centro de acopio (100 % UIT); 03-152 abandono de vehículo (100 % UIT) | Disp. Compl. |
| **Vigencia** | 2026 es periodo de sensibilización; **entra en vigor al vencer ese plazo, o sea desde enero de 2027** | Art. Segundo |

### Hallazgos que definieron el enfoque
1. **El horario es igual en todo el distrito.** Una app que «busca tu sector y grupo» no aporta valor (descartado).
2. **En 3 semanas (enero 2027) empiezan las multas y casi nadie conoce las reglas.** La información está en un PDF legal de 10 páginas.
3. **Ya existe la app «Reporta Residuos» del OEFA** (desde 2021): reporta puntos críticos con foto, video y geolocalización, y tiene un mapa público de alertas.
   - Página: https://www.oefa.gob.pe/reportaresiduos/
   - Nota Minam: https://www.gob.pe/institucion/minam/noticias/502998-aplicacion-digital-reporta-residuos-del-oefa-permitira-identificar-puntos-criticos-de-acumulacion-de-basura-en-la-via-publica
   - **Hueco comprobado (captura propia de Google Play):** «Esta app no está disponible para tu dispositivo porque se creó para una versión anterior de Android» en un Samsung S25 Ultra. Además tiene **solo 7 opiniones**. Requiere descarga, no explica la ordenanza, no tiene voz ni está pensada para adultos mayores.
   - **Postura:** NO competir con el OEFA, **complementarlo** (ser el puente).

---

## 3. La solución

### Nombre y pitch
**Villa a Tiempo — asistente por voz para cumplir la nueva ordenanza de residuos de VES y reportar problemas.**

> «El OEFA ya tiene dónde reportar. Lo que falta es que el vecino sepa las reglas y pueda usar esa herramienta. Villa a Tiempo es el puente: sin descargas, por voz y para cualquier persona.»

### Usuario
Vecinos de Villa El Salvador, sobre todo **adultos mayores**, personas con **baja visión** y con **poca experiencia digital**.

### Funcionalidades del MVP (en orden de prioridad)
1. **Estado ahora (determinístico, sin IA):** «¿Puedo sacar mi basura ahora?». Calcula con la hora de `America/Lima`: dentro de la franja → «Sí, hasta las 8:00 p. m.»; fuera → «La próxima franja abre hoy/mañana a las 5:00 p. m.». Siempre muestra las dos franjas (sacar vs. camión) para no confundirlas. Debe aclarar que la ordenanza rige desde enero de 2027.
2. **Pregúntale a Villa (Bedrock):** preguntas libres por texto o voz («¿me pueden multar?», «¿qué hago con el desmonte?», «¿puedo quemar basura?»). Responde en **lectura fácil**, cita el **artículo** y **solo con el contenido de la ordenanza** (si no está, lo dice y deriva a la municipalidad).
3. **Respuesta en voz (Polly):** botón «Escuchar» en cada respuesta, con voz neural en español.
4. **Recordatorio `.ics`:** evento diario recurrente a las 17:00 (`RRULE:FREQ=DAILY`, `TZID=America/Lima`), descargable con un toque.
5. **Reporte guiado paso a paso** (último paso del flujo): tipo de problema (camión no pasó / punto crítico / quema / desmonte) → foto (Rekognition detecta basura, desmonte o humo) → referencia del lugar → genera un **texto de reporte listo** → botón que lleva a **Reporta Residuos del OEFA** con instrucciones. No duplica el sistema del Estado.
6. **Accesibilidad:** botón de micrófono grande, alto contraste, tipografía grande, modo lectura fácil, navegación por teclado, `aria-labels`, sin depender solo del color.

### Momento wow de la demo
Una vecina presiona el micrófono y pregunta: *«Son las 9 de la noche, ¿todavía puedo sacar mi basura?»*. La app responde en voz alta: *«No. Desde enero la franja es de 5 a 8 de la noche y podrían multarte (artículo 18). Mañana desde las 5 puedes sacarla. ¿Te pongo un recordatorio?»*. Un toque agrega el recordatorio. Luego toma la foto de basura en una esquina y en 3 toques el reporte queda listo para el OEFA.
Recurso de la demo: un **reloj simulado** (parámetro `?now=2026-12-12T21:00`) para mostrar el cambio de estado en vivo.

---

## 4. Arquitectura AWS

```
[Navegador / celular]
      │  HTTPS
      ▼
AWS Amplify Hosting (frontend estático)
      │
      ▼
Amazon API Gateway (HTTP API)
      │
      ▼
AWS Lambda (Python 3.12) ──► Amazon Bedrock (LLM; respuestas basadas en la ordenanza)
      │                 ├──► Amazon Polly (texto → voz, MP3)
      │                 ├──► Amazon Transcribe (voz → texto)   [opcional]
      │                 ├──► Amazon Rekognition (DetectLabels en la foto) [opcional]
      │                 └──► Amazon DynamoDB (reportes de PRUEBA) [opcional]
      ▼
Amazon S3 (PDF de la ordenanza, ordenanza.json, audios y fotos temporales con lifecycle de 1 día)
Amazon CloudWatch (logs, métricas y alarma de errores)
AWS Budgets (alerta de costo de 5 USD)
IaC: AWS SAM o CDK (la clase de arranque recomendó infraestructura como código: suma puntos)
```

| Servicio | Uso | Prioridad |
|---|---|---|
| Amplify Hosting | App web pública (requisito) | **Obligatorio** |
| API Gateway (HTTP) | Endpoints REST | **Obligatorio** |
| Lambda (Python) | Lógica, hora de Lima, orquestación | **Obligatorio** |
| S3 | Ordenanza, JSON, audios y fotos temporales | **Obligatorio** |
| Bedrock | Respuestas en lectura fácil con cita | **Obligatorio** |
| Polly | Voz | **Obligatorio** |
| CloudWatch | Logs y métricas | **Obligatorio** (gratis) |
| Rekognition | Analizar la foto del reporte | Recortable |
| Transcribe | Pregunta por voz | Recortable (plan B: Web Speech API del navegador) |
| DynamoDB | Guardar reportes de prueba e historial | Recortable |
| Location Service | Mapa o dirección | **Fuera del MVP** (enlazar el mapa público del OEFA) |

### ⚠️ Decisiones de costo
- **No usar Bedrock Knowledge Bases con OpenSearch Serverless**: cobra por hora aunque no se use (puede costar decenas de USD en 3 días). La ordenanza es corta: basta con **meter el texto curado (JSON por artículo) en el prompt** («context stuffing»). Si se quiere RAG, usar una alternativa de costo bajo y medirlo antes.
- Región única: **us-east-2** (home region de la cuenta; otras regiones están denegadas). Activar el acceso a modelos de Bedrock en la consola antes de programar.
- Bedrock: usar un modelo económico y rápido (familia Amazon Nova Lite/Micro o Claude Haiku), con `max_tokens` bajo.
- Polly: voces neurales en español (por ejemplo `es-US` Lupe o Pedro, o `es-MX` Mia). Cachear en S3 los audios de respuestas frecuentes.
- Lifecycle en S3 de 1 día para audios y fotos. Alarma de AWS Budgets de 5 USD.
- Costo estimado del MVP: unos pocos USD.

---

## 5. Diseño técnico sugerido

### Datos: `data/ordenanza.json` (curado a mano desde el PDF)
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
    {"num": "9", "titulo": "Viviendas generadoras", "texto": "…", "lectura_facil": "…"},
    {"num": "14", "titulo": "Horario", "texto": "…", "lectura_facil": "…"},
    {"num": "18", "titulo": "Prohibiciones", "texto": "…", "lectura_facil": "…"}
  ],
  "sectores": ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XIII","XIV"]
}
```

### Endpoints (API Gateway → Lambda)
| Método | Ruta | Entrada | Salida |
|---|---|---|---|
| GET | `/status` | `now?` (ISO, para la demo) | `{puede_sacar, mensaje, franja, servicio, proxima_apertura, articulo:"14"}` |
| POST | `/ask` | `{pregunta, now?}` | `{respuesta, articulos:[…], audio_url?}` |
| POST | `/tts` | `{texto}` | `{audio_url}` (MP3 en S3 con URL prefirmada) |
| GET | `/reminder.ics` | — | archivo `.ics` (diario, 17:00, America/Lima) |
| POST | `/upload-url` | `{tipo:"foto"\|"audio"}` | URL prefirmada de S3 |
| POST | `/report/analyze` | `{s3_key, tipo_problema, referencia}` | `{etiquetas, borrador_reporte, enlace_oefa}` |
| POST | `/transcribe` | `{s3_key}` | `{texto}` (opcional) |

### Reglas del prompt de Bedrock (guardrails)
- Responder **solo** con el contenido de `ordenanza.json`. Si la respuesta no está ahí: «No lo dice la ordenanza; consulta con la Municipalidad de VES».
- Español peruano sencillo, oraciones cortas (lectura fácil), máximo unas 80 palabras.
- Siempre citar «(art. N)» y recordar que rige desde enero de 2027 cuando hable de multas.
- **El estado «¿puedo sacar ahora?» lo calcula Lambda, no el LLM.** El LLM solo lo redacta.
- No inventar montos de multa que no estén en la ordenanza.

### Frontend
- Estático (HTML, CSS y JS vanilla, o React con Vite), desplegado en Amplify Hosting desde el repositorio de GitHub.
- Pantallas: Inicio (estado ahora + micrófono grande) → Respuesta (texto + Escuchar + Recordatorio) → Reportar (asistente de 4 pasos) → Acerca de (fuente oficial y aviso de datos de prueba).
- Aviso visible: «Proyecto de hackathon. No es un servicio oficial de la Municipalidad ni del OEFA».

### Privacidad (regla del hackathon)
- No pedir nombre, DNI ni teléfono. Fotos y audios temporales (lifecycle de 1 día). En la demo, usar solo fotos propias o de prueba **sin personas identificables**.

---

## 6. Plan de implementación (sáb 12 → dom 14, hora de Lima)

### Sábado 12
- [ ] **Setup:** cuenta AWS, región us-east-2, Budget de 5 USD, acceso a modelos de Bedrock, credenciales con `aws login`.
- [ ] Repositorio público `villa-a-tiempo` en GitHub con ambos como colaboradores; estructura `frontend/`, `backend/`, `data/`, `docs/`.
- [ ] Curar `ordenanza.json` desde el PDF (arts. 4, 7, 8, 9, 13, 14, 15, 16, 18 y la disposición complementaria).
- [ ] Backend con SAM: Lambda `/status` (lógica de hora y pruebas unitarias de bordes: 16:59, 17:00, 19:59, 20:00, 01:00) + `/reminder.ics`.
- [ ] Lambda `/ask` con Bedrock + `/tts` con Polly.
- [ ] Frontend base con la pantalla de inicio conectada a `/status`.
- [ ] **Primer deploy en Amplify antes de dormir** (aunque sea feo, tener la URL pública temprano).

### Domingo 14 (mañana)
- [ ] Flujo de reporte guiado: `/upload-url` + Rekognition + borrador + enlace al OEFA.
- [ ] Voz de entrada: Transcribe o, como plan B, la Web Speech API.
- [ ] Accesibilidad: contraste, tamaños, aria, lectura fácil. Probarlo en el celular.
- [ ] CloudWatch: revisar logs y crear una alarma de errores en Lambda.

### Domingo 14 (tarde)
- [ ] Diagrama de arquitectura (PNG en `docs/`).
- [ ] README: problema + fuentes, demo, arquitectura, servicios de AWS y por qué, cómo correrlo, costos, privacidad, uso de Kiro o Claude Code, integrantes.
- [ ] Grabar el video (≤ 4:45 para tener margen).
- [ ] **Entregar antes de las 21:00 (hora de Lima).** Cierre oficial: lunes 15 a las 00:59 (hora de Lima).

### Orden de recorte si falta tiempo
Se quedan siempre: **status + Bedrock + Polly + .ics + reporte guiado (aunque sea sin foto)**.
Se quitan en este orden: Transcribe → Rekognition → DynamoDB → Location.

---

## 7. Guion del video (≤ 5 min)
1. **0:00–0:30 Problema:** desde enero de 2027 hay multas en VES; las reglas están en un PDF legal; la app del OEFA ni siquiera se instala en un celular nuevo (mostrar la captura).
2. **0:30–1:00 Solución y usuario:** Villa a Tiempo, web, por voz, accesible.
3. **1:00–3:00 Demo:** el momento wow (reloj simulado a las 21:00 → respuesta en voz → recordatorio → reporte guiado con foto).
4. **3:00–4:15 AWS:** diagrama y servicio por servicio (Amplify, API Gateway, Lambda, Bedrock, Polly, Rekognition, S3, CloudWatch, SAM/IaC) y control de costos.
5. **4:15–4:45 Impacto y próximos pasos:** otros distritos, quechua, WhatsApp, alianza con la Municipalidad o el OEFA.

---

## 8. División de tareas
- **Antonio:** backend en AWS (SAM, Lambda, Bedrock, Polly, Rekognition, DynamoDB), IAM y costos, diagrama y README.
- **Leysi:** frontend accesible en Amplify, flujo del reporte guiado, textos en lectura fácil, guion y grabación del video.
- **Ambos:** curar `ordenanza.json`, probar en celulares reales y hacer el commit final con ambos nombres.

---

## 9. Riesgos y cómo mitigarlos
| Riesgo | Mitigación |
|---|---|
| Que el jurado lo vea como «solo información» | Destacar la voz, la guía paso a paso y el reporte en la demo |
| Confundir la hora de sacar la basura con la hora del camión | Mostrar siempre las dos franjas, con etiquetas claras |
| Alucinaciones del LLM | Contexto cerrado, citas obligatorias y estado calculado en Lambda |
| Costos inesperados | Nada de OpenSearch Serverless, Budget de 5 USD, lifecycle en S3 y apagar todo después del 17 |
| Que la ordenanza aún no esté vigente | Decirlo explícitamente: «prepárate antes de enero de 2027» (es parte del pitch) |
| Que no dé el tiempo | Deploy temprano el sábado y respetar el orden de recorte |
| Video de más de 5 min | Guion cronometrado y grabarlo con 4:45 como límite |

---

## 10. Prompt sugerido para arrancar en Claude Code
```
Lee VILLA_A_TIEMPO_CONTEXTO.md completo. Somos 2 principiantes en AWS y tenemos hasta el domingo 14/12 a las 21:00 (hora de Lima).
1) Propón la estructura del repositorio y un plan de implementación por tareas pequeñas y verificables, siguiendo la sección 6 y el orden de recorte.
2) Empieza por: template SAM (us-east-2) con API Gateway HTTP + Lambda Python 3.12 para /status y /reminder.ics, con pruebas unitarias de los bordes horarios en America/Lima.
3) Luego /ask (Bedrock, contexto cerrado desde data/ordenanza.json) y /tts (Polly + S3 con URL prefirmada).
No uses Knowledge Bases con OpenSearch Serverless. Minimiza costos. Pregúntame antes de ejecutar cualquier comando que cree recursos en AWS.
```
