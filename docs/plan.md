# Plan — Villa a Tiempo (Hackatón AWS desde cero, 11–14 dic 2026)

## Contexto

En muchas esquinas de Villa El Salvador (VES) se forman puntos de basura todos los días. Las calles no tienen letreros con el horario, los vecinos lo desconocen o lo olvidan, los perros rompen las bolsas y las multas anunciadas no cambian la conducta. **Villa a Tiempo** es para el vecino que quiere cumplir y no tiene cómo saber cuándo. Le dice si ya puede sacar sus residuos, cuándo abre la próxima franja y le deja un recordatorio en su calendario. Además genera un cartel con QR para pegar en la esquina. Quien bota basura al paso queda fuera del alcance: para eso la app enlaza a Reporta Residuos del OEFA.

- **Vertical:** Impacto social. Confirmar el jueves 11 que el tema anunciado lo permite.
- **Restricción:** el proyecto se construye con **Kiro**. Claude Code es solo apoyo.
- **Participación:** individual. Tiempo efectivo: unos 3,5 días.

## Lo que dice la ordenanza (verificado en El Peruano)

Ordenanza N.° 542-MVES. Se apoya en el Plan de Rutas aprobado por la RGM N.° 306-2025-GM/MVES.

- **Art. 14.** La franja para sacar residuos es de **17:00 a 20:00**. El camión recoge en un único horario, de **20:00 a 02:00**. La tabla por sector y grupo **solo está en el PDF**, no en el HTML. También prevé un **servicio adicional** en zonas con problemas, según la disponibilidad de unidades. Eso probablemente explica que hayas visto al camión a las 12:00 o a las 14:00.
- **Art. 15.** La frecuencia es diaria, de lunes a domingo.
- **Art. 16.** Las juntas vecinales vigilan el cumplimiento de horarios y rutas. Esto respalda el cartel y el futuro reporte de vecinos.
- **Art. 18.** Prohíbe sacar los residuos fuera del horario y anuncia multa. Los códigos de infracción también están en el PDF.

**Implicación:** la franja de 17:00 a 20:00 rige para todos los vecinos. La tabla del PDF aporta el detalle por sector y grupo (microruta y ventana del camión). La app funciona aunque la tabla no esté completa: un grupo sin verificar muestra la franja general y avisa de la cobertura.

## Alcance

**MVP (obligatorio)**
1. Elegir sector y grupo. Empieza con 2 sectores y 10 grupos transcritos del PDF; el resto aparece como «sin verificar».
2. Estado en vivo:
   - Antes de las 17:00: «Aún no. Abre hoy a las 17:00».
   - Entre 17:00 y 20:00: «Puedes sacar tus residuos hasta las 20:00».
   - Desde las 20:00: «La próxima franja abre mañana a las 17:00».
3. Las dos franjas siempre visibles: horario para sacar los residuos y horario del camión. Lleva la leyenda «Horario oficial programado (Ord. 542-MVES, art. 14). La hora real del camión puede variar.»
4. Fuente por fila: ordenanza, artículo, página del PDF y URL.
5. Descarga de un `.ics` **recurrente diario** con aviso a las 16:45.
6. Enlace a Reporta Residuos (OEFA).
7. Reloj de demo: parámetro `ahora` para simular la hora. La respuesta lo marca como `simulado: true`. Es de solo lectura, así que no implica riesgo.

**Extra 1 (alto impacto, poco costo):** cartel imprimible por grupo, en formato A4, con la franja, el QR que abre la app con ese grupo elegido y la cita de la ordenanza.

**Extra 2 (solo si sobra el sábado):** botón «¿Ya pasó el camión?» que guarda reportes en DynamoDB y muestra «visto hoy a las 14:10». Se presenta como vigilancia ciudadana (art. 16).

**Fuera de alcance:** cuentas de usuario, notificaciones por WhatsApp o push, todos los sectores de VES y aplicación móvil nativa.

## Arquitectura

```
Vecino (celular)
   │
Amplify Hosting ── HTML/CSS/JS estático (index, cartel)
   │ fetch
API Gateway HTTP API
   │
Lambda Python 3.13 ── horarios.json (versionado, va dentro del paquete)
   │
CloudWatch: logs, métricas de errores y latencia, alarma de errores
```

- La **IaC** se hace con **AWS SAM** (`template.yaml`): API, Lambda y alarma. La clase del 11 cubre IaC, monitoreo y costos, y esto lo demuestra.
- El **frontend** es estático sin framework. Se carga rápido en el celular y no tiene paso de build.
- **Costo:** capa gratuita, entre 0 y 0,20 USD. Hay que crear un **AWS Budget de 1 USD con alerta por correo** antes de desplegar.
- **Por qué hay Lambda y no solo un JSON** (respuesta para el jurado): la hora oficial de Lima la calcula el servidor, así que no depende del reloj del celular. Hay una sola fuente de verdad para la app, el `.ics` y el cartel, el monitoreo es real y se puede crecer hacia los reportes.

## Estructura del repo

```
.kiro/steering/        product.md, tech.md, structure.md  (contexto que Kiro lee siempre)
.kiro/specs/villa-a-tiempo/  requirements.md, design.md, tasks.md  (los genera Kiro desde este plan)
backend/
  src/app.py           handler de Lambda y ruteo por path
  src/franja.py        lógica pura del estado de la franja (sin AWS)
  src/ics.py           generación del .ics
  data/horarios.json   datos transcritos
  tests/               pytest
template.yaml          SAM
frontend/
  index.html, app.js, styles.css
  cartel.html, cartel.js, vendor/qrcode.min.js
docs/fuentes/          enlace y capturas de las páginas del PDF usadas
README.md              problema, demo, arquitectura, costos, cómo desplegar
CLAUDE.md              una línea: «Lee .kiro/steering/*.md»
```

## Datos — `horarios.json`

> **Actualización (10 dic):** ya está transcrita la tabla completa: 13 sectores y 193 zonas, todas con el mismo horario. El modelo real es sector → zonas, no sector → grupo. El esquema vigente es el de `backend/data/horarios.json` y los detalles están en `docs/fuentes/README.md`. El esquema de abajo es el boceto original.

```json
{
  "version": "2026-12-11",
  "fuente": {"norma": "Ordenanza N.° 542-MVES", "articulo": 14,
             "url": "https://busquedas.elperuano.pe/dispositivo/NL/2513686-1"},
  "general": {"disposicion": ["17:00","20:00"], "camion": ["20:00","02:00"], "frecuencia": "diaria"},
  "sectores": [
    {"id": "I", "nombre": "Sector I", "grupos": [
      {"id": "01", "verificado": true, "disposicion": ["17:00","20:00"],
       "camion": ["20:00","02:00"], "pagina_pdf": 3, "nota": null}
    ]}
  ]
}
```

La regla es que solo se marca `verificado: true` lo que está transcrito con su página del PDF.

## API

| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/sectores` | sectores y grupos con su indicador `verificado` |
| GET | `/franja?sector=I&grupo=01[&ahora=2026-12-14T20:15]` | `estado` (antes / dentro / despues), `mensaje`, `disposicion`, `camion`, `proxima_apertura`, `cierra_en_min`, `verificado`, `fuente`, `simulado` |
| GET | `/ics?sector=I&grupo=01` | `text/calendar` con `RRULE:FREQ=DAILY`, `DTSTART` a las 17:00 en America/Lima y `VALARM -PT15M` |

**Lógica de `franja.py`:** es una función pura, `calcular(ahora_lima, grupo) -> dict`. Lima está en UTC−5 y no tiene horario de verano. Se usa `zoneinfo("America/Lima")`, con respaldo a un desfase fijo de −5 si el runtime no trae `tzdata`. La ventana del camión cruza la medianoche (de 20:00 a 02:00), así que hay que tratarla aparte.

## Pantallas (móvil primero)

```
┌──────────────────────────┐
│ Villa a Tiempo           │
│ [Sector I ▾] [Grupo 01 ▾]│
│                          │
│  ✅ Puedes sacar tus      │
│     residuos hasta 20:00 │
│     (cierra en 2 h 30)   │
│                          │
│ Sacar residuos: 17–20 h  │
│ Pasa el camión: 20–02 h  │
│ Horario programado ·     │
│ Ord. 542-MVES art. 14 ↗  │
│                          │
│ [📅 Agregar recordatorio]│
│ [🖨 Cartel para mi esquina]│
│ ¿Basura botada? Reporta ↗│
└──────────────────────────┘
```

Si el grupo no está verificado, aparece el aviso «Grupo sin verificar: mostramos el horario general del distrito».

## Cronograma

| Día | Trabajo |
|---|---|
| **Mié 10 (hoy)** | Instalar Kiro. Preparar la cuenta de AWS con MFA, un usuario IAM para el CLI y el Budget de 1 USD. Instalar AWS CLI y SAM CLI. **Descargar el PDF de la ordenanza y transcribir 2 sectores y 10 grupos** con su página (esto no depende del tema). Crear el repo con `.kiro/steering/`. |
| **Jue 11** | Clase de arranque: confirmar reglas, entregables y el formato del video. Ajustar la idea al tema si hace falta. En Kiro, generar la spec desde este plan. `franja.py` con tests. |
| **Vie 12** | `app.py`, `/sectores` y `/franja`. `sam deploy`. Frontend `index.html` conectado a la API. Desplegar en Amplify. |
| **Sáb 13** | `.ics`, cartel con QR, alarma de CloudWatch y pulido móvil. Si va bien, el Extra 2 (DynamoDB). |
| **Dom 14** | Congelar el código a mediodía. README con arquitectura y costos. Grabar el video de la demo. Entregar con margen. |

**Recortes si se complica** (en este orden): sacar el Extra 2, luego el contador «cierra en», luego reducir a un sector. **Nunca se recortan** la respuesta de la franja, la fuente ni el calendario.

## Demo (unos 2 minutos)

1. **Problema (20 s):** una foto de una esquina de tu zona con basura acumulada. «No hay ni un letrero con el horario.»
2. **Wow:** Sector I, Grupo 01. Con el reloj a las 17:30 aparece «Puedes sacar hasta las 20:00». Al pasarlo a las 20:15 cambia a «La próxima franja abre mañana a las 17:00». Descargas el `.ics` y lo abres en el calendario: se repite todos los días.
3. **Cartel:** el A4 con el QR. El celular escanea el QR y la app abre con ese grupo.
4. **Confianza:** muestras la fila real de la ordenanza y su página, y la leyenda «horario programado».
5. **AWS (20 s):** el diagrama, la plantilla SAM, un dashboard de CloudWatch y el costo de 0,0x USD.
6. **Límite honesto:** «Para quien bota la basura al paso, enlazamos a OEFA.»

## Verificación

- `pytest backend/tests`: casos en 16:59, 17:00, 19:59, 20:00, 23:59 y 00:30 (dentro de la ventana del camión que cruza la medianoche), además de un grupo sin verificar y un sector inexistente (debe dar 404).
- `sam local start-api`, y `curl` a `/franja` con distintos valores de `ahora`.
- Tras `sam deploy`, `curl` a la URL real y comprobar que la latencia y las invocaciones aparecen en CloudWatch.
- Abrir el `.ics` en Google Calendar y en el calendario del celular, y comprobar que se repite y avisa a las 16:45.
- Imprimir o ver en PDF el cartel y escanear el QR con el celular.
- Probar en un celular real con datos móviles, no solo en la PC.

## Pendientes del usuario

- Conseguir el PDF oficial de la ordenanza: la tabla por sector y grupo y los códigos de multa.
- Tomar la foto de una esquina real para el pitch.
- Decidir si se intenta el Extra 2 (reportes de vecinos) según cómo llegue el sábado.
