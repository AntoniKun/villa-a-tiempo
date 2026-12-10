# Producto: Villa a Tiempo

Web móvil para vecinos de Villa El Salvador (Lima). El vecino elige su sector y grupo y la app le dice si ya puede sacar sus residuos, cuándo abre la próxima franja y le da un recordatorio `.ics`. También genera un cartel A4 con QR para la esquina.

Hackatón «AWS desde cero» (Código Facilito), vertical **Impacto social**. Participación individual. Entrega: domingo 14 dic 2026. Plan completo: `docs/plan.md`.

## Reglas de dominio (no negociables)

- Fuente: **Ordenanza N.° 542-MVES, art. 14**. Franja para sacar residuos: **17:00–20:00**. Camión: **20:00–02:00**. Frecuencia diaria (art. 15).
- Nunca confundir las dos franjas: mostrar siempre ambas por separado.
- Presentar el servicio como **horario oficial programado**; la hora real del camión puede variar.
- Solo `verificado: true` si la fila está transcrita del PDF oficial con su página. Un grupo sin verificar muestra el horario general y lo dice explícitamente.
- Todo cálculo de hora se hace en **America/Lima** (UTC−5, sin horario de verano), en el servidor.
- Incluir el enlace a Reporta Residuos (OEFA) para la basura botada en la vía pública.

## Alcance

- MVP: selector de sector/grupo, estado de la franja, ambas franjas, fuente por fila, `.ics` recurrente diario, enlace OEFA, parámetro `ahora` para la demo (respuesta con `simulado: true`).
- Extra: cartel imprimible con QR. Opcional: reporte «¿ya pasó el camión?» (DynamoDB).
- Fuera de alcance: cuentas de usuario, WhatsApp/push, todos los sectores, app nativa.

Textos de la interfaz en español peruano, claros y cortos.
