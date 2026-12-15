# Finanzas: costos, supuestos y retorno (payback)

> Modelo económico de **Villa a Tiempo** si la Municipalidad de Villa El Salvador (VES) lo adoptara. Preparado el 14 de diciembre de 2026.
> Todos los números de este documento salen de la hoja de cálculo [`docs/finanzas/Villa_a_Tiempo_Payback.xlsx`](finanzas/Villa_a_Tiempo_Payback.xlsx), que tiene las fórmulas vivas: si cambian un supuesto, todo se recalcula.

## Cómo leer este documento

Cada dato lleva una etiqueta:

| Etiqueta | Significa |
|---|---|
| **[REAL]** | Dato oficial o verificable, con su fuente y enlace. |
| **[MEDIDO]** | Medido por el equipo en el código del proyecto o en la API publicada. |
| **[SUPUESTO]** | Estimación del equipo. Es razonable, pero hay que validarla con la Municipalidad. |
| **[CÁLCULO]** | Resultado de una fórmula sobre los datos anteriores. |

## Resumen

- **Operar la app en AWS cuesta unos US$20.16 al mes (S/ 69.98)** para 11,418 usuarios activos al mes. **[CÁLCULO]** con precios **[REAL]** y uso **[SUPUESTO]**.
- **Lo que más cuesta no es la nube, son las personas:** mantenimiento y difusión, S/ 1,300.00 al mes, más una inversión inicial de S/ 11,400.00. **[SUPUESTO]**
- **El servicio de recojo de basura de VES cuesta S/ 18,882,092.24 al año.** **[REAL]**
- **Punto de equilibrio:** la app se paga sola si ayuda a ahorrar el **0.087 %** del costo del recojo (S/ 1,369.98 al mes). Para recuperar además la inversión en 12 meses, el **0.147 %**. **[CÁLCULO]**
- **Payback:** escenario conservador: no se recupera; base: **11.5 meses**; optimista: **2.3 meses**. **[CÁLCULO]** sobre un % de ahorro **[SUPUESTO]**.
- **Gasto real de AWS del proyecto hasta hoy:** US$0.03, cubierto por los créditos del plan gratuito. **[REAL]**

## 1. Cómo funcionaría el dinero

- **El vecino no paga nada.** Villa a Tiempo es un servicio público gratuito.
- **La Municipalidad es quien paga y quien gana.** Paga la operación (AWS y personas) y ahorra dinero si hay menos basura sacada fuera de hora: menos recojos extra, menos «puntos críticos» que limpiar y menos consultas por teléfono o en ventanilla.
- **El equipo** cobra por implementar y mantener el sistema. Las reglas viven en archivos de datos (`backend/data/ordenanza.json` y `horarios.json`), así que el mismo sistema se puede ofrecer a otros distritos cambiando solo la ordenanza (sección 7).
- **Lo que no se cuenta como beneficio:** las multas. El objetivo es que la gente cumpla, no recaudar.

## 2. Datos reales usados [REAL]

| Dato | Valor | Fuente |
|---|---|---|
| Población de Villa El Salvador | 442,292 habitantes | INEI, proyección al 30-jun-2025 ([nota de prensa](https://www.gob.pe/institucion/inei/noticias/1092367-lima-supera-los-10-millones-400-mil-habitantes)) |
| Población y hogares de la provincia de Lima, 2025 | 10,167.0 y 2,624.6 miles | CPI, *Market Report: Proyecciones Poblacionales 2025*, Cuadro N.° 7B ([PDF](https://cpi.pe/wp-content/uploads/2025/11/CPI-Market-Report-Proyecciones-Poblacionales-2025.pdf)) |
| Costo anual del servicio de recojo de residuos de VES, 2026 | S/ 18,882,092.24 | Ordenanza N.° 549-MVES, informe técnico, cuadro «Costo del servicio de recojo de residuos sólidos»; ratificada por la MML y publicada en El Peruano el 14-nov-2026 ([PDF](https://cdn.www.gob.pe/uploads/document/file/10995862/8846930-ordenanza-n-549-mves-publicacion-en-el-peruano.pdf)) |
| Costo proyectado 2027 (+3.79 % por IPC) | S/ 19,597,723.54 | La misma ordenanza (no se usa en el cálculo; es referencia) |
| Tipo de cambio | S/ 3.471 por US$ | BCRP, serie PD04640PD «TC Sistema bancario SBS – Venta», 11-dic-2026, último dato publicado al 14-dic ([API BCRP](https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PD04640PD/json/2026-11-25/2026-12-14)) |
| Gasto real de AWS del proyecto en diciembre | US$0.03 | Consola de AWS del equipo, 14-dic-2026; se muestra en el [video, minuto 3:16](https://youtu.be/ulx8W-R1B2Q?t=196) |

**Precios oficiales de AWS** (región us-east-2, Ohio, archivos de AWS Price List; no se resta la capa gratuita, así que los costos son un techo):

| Servicio | Precio | Archivo oficial |
|---|---|---|
| AWS Lambda — solicitudes | US$0.0000002 por solicitud | [AWSLambda](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/20261210235912/us-east-2/index.json) |
| AWS Lambda — cómputo (x86) | US$0.0000166667 por GB-segundo | [AWSLambda](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/20261210235912/us-east-2/index.json) |
| Amazon API Gateway — HTTP API | US$0.000001 por solicitud | [AmazonApiGateway](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonApiGateway/20261210175445/us-east-2/index.json) |
| Amazon Polly — voz estándar | US$0.000004 por carácter | [AmazonPolly](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonPolly/20261022171403/us-east-2/index.json) |
| Amazon Rekognition — DetectLabels | US$0.001 por imagen | [AmazonRekognition](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonRekognition/20260911124504/us-east-2/index.json) |
| Amazon S3 — PUT | US$0.000005 por solicitud | [AmazonS3](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/20261214230727/us-east-2/index.json) |
| Amazon S3 — GET | US$0.0000004 por solicitud | [AmazonS3](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/20261214230727/us-east-2/index.json) |
| Amazon S3 — almacenamiento | US$0.023 por GB-mes | [AmazonS3](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/20261214230727/us-east-2/index.json) |
| Transferencia de datos a internet | US$0.09 por GB | [AWSDataTransfer](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/20261210232859/us-east-2/index.json) |
| AWS Amplify — datos servidos | US$0.15 por GB | [AWSAmplify](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSAmplify/20260911124522/us-east-2/index.json) |
| AWS Amplify — minuto de build | US$0.01 por minuto | [AWSAmplify](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSAmplify/20260911124522/us-east-2/index.json) |
| Amazon CloudWatch — ingesta de logs | US$0.5 por GB | [AmazonCloudWatch](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/20261211174547/us-east-2/index.json) |
| Amazon CloudWatch — alarma | US$0.1 por alarma al mes | [AmazonCloudWatch](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/20261211174547/us-east-2/index.json) |
| Amazon Bedrock, Claude Haiku 4.5 — entrada (perfil US) | US$1.1 por millón de tokens | [AmazonBedrockFoundationModels](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockFoundationModels/20261214105736/us-east-2/index.json) |
| Amazon Bedrock, Claude Haiku 4.5 — salida (perfil US) | US$5.5 por millón de tokens | [AmazonBedrockFoundationModels](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockFoundationModels/20261214105736/us-east-2/index.json) |

## 3. Datos medidos en el proyecto [MEDIDO]

| Dato | Valor | Dónde se midió |
|---|---|---|
| Memoria de la Lambda | 0.25 GB (256 MB) | `template.yaml`, `MemorySize: 256` |
| Peso de la página servida por Amplify | 50 KB por visita | `index.html` 16.1 KB + `styles.css` 19.1 KB + `app.js` 14.7 KB + `config.js` 0.1 KB |
| Largo de las respuestas de voz | 200 caracteres en promedio | API publicada: 102 («SÍ»), 167 («NO») y 420 (pregunta sobre quemar basura) |
| Llamadas a la API por acción | 1 por visita, 1 por «Escuchar», 1 por pregunta, 2 por reporte con foto, 1 por recordatorio | `frontend/app.js` (`/status`, `/tts`, `/ask`, `/upload-url` + `/report/analyze`, `/reminder.ics`) |
| Tokens por pregunta si se activa Bedrock | 1,500 de entrada y 200 de salida | `backend/src/ask.py`: el prompt tiene unos 5 100 caracteres (instrucciones + 15 artículos) ÷ ~3.5 caracteres por token; la respuesta se limita a 300 tokens y a 80 palabras |
| Alarmas de CloudWatch | 1 | `VillaAtiempo-LambdaErrors` |

## 4. Supuestos [SUPUESTO]

Son las palancas del modelo. En la hoja están en amarillo para cambiarlos.

| Supuesto | Valor | Por qué |
|---|---|---|
| Personas por hogar | 3.874 | Se aplica el promedio de la provincia de Lima (CPI) a VES, porque no hay un dato de hogares solo para VES en 2025. Da 114,177 hogares. |
| % de hogares que usan la app al mes | 10 % | Meta de adopción a un año. |
| Visitas por usuario al mes | 8 | Dos consultas por semana. |
| % de visitas que pulsan «Escuchar» | 25 % | Una de cada cuatro. |
| Preguntas a Villa por usuario al mes | 1 | — |
| Reportes con foto al mes | 300 | Para todo el distrito. |
| Descargas del recordatorio al mes | 500 | — |
| Duración facturada por llamada a la Lambda | 0.5 s | Conservador: la latencia total medida fue de 0.36 a 1.02 s e incluye la red. |
| Audio MP3 por respuesta / foto / logs por llamada | 80 KB / 3 MB / 1 KB | Estimados; la app no comprime las fotos. |
| Bedrock activado | No | Hoy `ASK_MODO: local`; se muestra aparte cuánto costaría activarlo. |
| Builds de Amplify al mes | 4 de 2 min | — |
| Tarifa por hora del equipo | S/ 40.00 | Cámbienla por su tarifa real. |
| Implementación inicial | 160 horas + campaña de S/ 5,000.00 | Adaptación con la Municipalidad, seguridad, accesibilidad, capacitación, afiches y perifoneo. |
| Operación mensual | 20 horas + difusión de S/ 500.00 | Actualizar la ordenanza, soporte y despliegues. |
| % del costo del recojo que se ahorra | 0.050 % / 0.150 % / 0.400 % | Conservador / base / optimista. **No existe un dato público** de cuánto cuesta la basura sacada fuera de hora; por eso se muestra el punto de equilibrio. |

## 5. Costo mensual de AWS [CÁLCULO]

Uso del mes: 11,418 usuarios activos, 91,342 visitas, 22,835 respuestas escuchadas, 11,418 preguntas, 300 reportes con foto y **126,695 llamadas a la API**.

| Servicio | Cantidad al mes | Precio | Costo al mes |
|---|---|---|---|
| API Gateway — solicitudes | 126,694.92 solicitudes | US$0.000001 | US$0.1267 |
| Lambda — solicitudes | 126,694.92 solicitudes | US$0.0000002 | US$0.0253 |
| Lambda — cómputo | 15,836.86 GB-segundo | US$0.0000166667 | US$0.2639 |
| Polly — voz | 4,567,087.96 caracteres | US$0.000004 | US$18.2684 |
| Rekognition — fotos | 300.00 imágenes | US$0.001 | US$0.3000 |
| S3 — PUT (audios y fotos) | 23,135.44 solicitudes | US$0.000005 | US$0.1157 |
| S3 — GET (reproducir audio y leer foto) | 23,135.44 solicitudes | US$0.0000004 | US$0.0093 |
| S3 — almacenamiento (se borra en 1 día) | 0.09 GB-mes | US$0.023 | US$0.0020 |
| Transferencia de audio a internet | 1.74 GB | US$0.09 | US$0.1568 |
| Amplify — página servida | 4.36 GB | US$0.15 | US$0.6533 |
| Amplify — builds | 8.00 minutos | US$0.01 | US$0.0800 |
| CloudWatch — logs | 0.12 GB | US$0.5 | US$0.0604 |
| CloudWatch — alarmas | 1.00 alarmas | US$0.1 | US$0.1000 |
| Bedrock — tokens de entrada (si se activa) | 0.00 millones de tokens | US$1.1 | US$0.0000 |
| Bedrock — tokens de salida (si se activa) | 0.00 millones de tokens | US$5.5 | US$0.0000 |
| **Total** | | | **US$20.16** = **S/ 69.98** al mes (S/ 839.78 al año) |

- Costo de AWS por usuario activo: **S/ 0.0061** al mes.
- Amazon Polly es el 91 % del total de AWS.
- **Si se activara Bedrock** para todas las preguntas: US$0.00275 por pregunta, es decir **US$31.40 más al mes**.

Fórmulas usadas:

```
hogares          = población VES ÷ (población Lima ÷ hogares Lima)
usuarios activos = hogares × % de adopción
visitas          = usuarios × visitas por usuario
escuchas         = visitas × % que pulsa Escuchar
llamadas API     = visitas + escuchas + preguntas + 2 × reportes + recordatorios
Lambda cómputo   = llamadas × 0.25 GB × duración (s)
Polly            = escuchas × caracteres por respuesta
S3 almacenamiento= (escuchas × KB de audio ÷ 1024² + reportes × MB de foto ÷ 1024) ÷ 30   (se borra en 1 día)
costo de cada fila = cantidad × precio oficial;  total S/ = total US$ × tipo de cambio
```

## 6. Payback para la Municipalidad [CÁLCULO]

```
costo total mensual = AWS (S/) + personas (S/)
ahorro mensual      = % ahorrado × (costo anual del recojo ÷ 12)
beneficio neto      = ahorro mensual − costo total mensual
payback (meses)     = inversión inicial ÷ beneficio neto      (solo si el beneficio neto es positivo)
punto de equilibrio = costo total mensual ÷ costo mensual del recojo
```

| Concepto | Valor |
|---|---|
| Costo mensual del recojo de residuos (S/ 18,882,092.24 ÷ 12) | S/ 1,573,507.69 |
| Costo mensual de AWS | S/ 69.98 |
| Costo mensual de personas | S/ 1,300.00 |
| **Costo total mensual** | **S/ 1,369.98** |
| Inversión inicial | S/ 11,400.00 |
| **Punto de equilibrio** (% del costo del recojo) | **0.087 %** |
| % para recuperar también la inversión en 12 meses | 0.147 % |

| Escenario | Conservador | Base | Optimista |
|---|---|---|---|
| % del costo del recojo que se ahorra **[SUPUESTO]** | 0.050 % | 0.150 % | 0.400 % |
| Ahorro mensual | S/ 786.75 | S/ 2,360.26 | S/ 6,294.03 |
| Beneficio neto mensual | −S/ 583.23 | S/ 990.28 | S/ 4,924.05 |
| **Payback** | **No se recupera** | **11.5 meses** | **2.3 meses** |
| Resultado del primer año (12 meses − inversión) | −S/ 18,398.73 | S/ 483.36 | S/ 47,688.59 |
| Mes en que el flujo acumulado deja de ser negativo | — | mes 12 | mes 3 |

**Flujo acumulado (S/)**, para comprobar el payback mes a mes:

| Mes | Conservador | Base | Optimista |
|---|---|---|---|
| 0 | −S/ 11,400 | −S/ 11,400 | −S/ 11,400 |
| 1 | −S/ 11,983 | −S/ 10,410 | −S/ 6,476 |
| 2 | −S/ 12,566 | −S/ 9,419 | −S/ 1,552 |
| 3 | −S/ 13,150 | −S/ 8,429 | S/ 3,372 |
| 6 | −S/ 14,899 | −S/ 5,458 | S/ 18,144 |
| 11 | −S/ 17,816 | −S/ 507 | S/ 42,765 |
| 12 | −S/ 18,399 | S/ 483 | S/ 47,689 |
| 18 | −S/ 21,898 | S/ 6,425 | S/ 77,233 |
| 24 | −S/ 25,397 | S/ 12,367 | S/ 106,777 |

Lectura: en el escenario conservador el ahorro no alcanza a cubrir la operación y no hay payback; en el escenario base la inversión se recupera en 11.5 meses (menos de un año); en el escenario optimista la inversión se recupera en 2.3 meses (menos de un año).

## 7. Payback para el equipo: llevarlo a otros distritos [CÁLCULO]

| Concepto | Valor |
|---|---|
| Precio mensual por municipalidad **[SUPUESTO]** | S/ 1,500.00 |
| Costo de AWS por distrito (mismo uso que VES) | S/ 69.98 |
| Mantenimiento por distrito **[SUPUESTO]** | 8 horas × S/ 40.00 |
| **Margen mensual por distrito** | **S/ 1,110.02** |
| Adaptación a un distrito nuevo **[SUPUESTO]** | 60 horas = S/ 2,400.00 |
| **Payback por distrito** | **2.2 meses** |
| Margen anual con 3 distritos | S/ 39,960.66 |

Lima tiene 43 distritos y cada uno tiene su propia ordenanza de residuos.

## 8. Cómo se verificó

1. Los precios se tomaron de los archivos oficiales de AWS Price List para us-east-2 (enlaces en la sección 2), no de páginas de marketing.
2. La hoja se recalculó en Microsoft Excel sin errores de fórmula.
3. Un script independiente rehízo todos los cálculos en Python sin leer las fórmulas de la hoja y comparó 49 resultados: **0 diferencias**.
4. La propia hoja calcula el payback de dos formas (fórmula y flujo mes a mes) y comprueba que coinciden.
5. Este documento se generó a partir de los valores de la hoja, sin copiar números a mano, y luego se volvió a comparar cada número con la hoja.

## 9. Limitaciones

- El % de ahorro es el supuesto que más mueve el resultado y no tiene un dato público. El primer paso con la Municipalidad sería medir cuánto gasta hoy en recojos extra y puntos críticos.
- No se resta la capa gratuita de AWS: los costos reales serían menores o iguales.
- Los precios son de diciembre de 2026 y pueden cambiar; los archivos oficiales tienen fecha en su enlace.
- El modelo no incluye impuestos (IGV), ni el costo de cerrar la cuenta del hackathon para moverla a una cuenta de la Municipalidad.
