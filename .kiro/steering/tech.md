# Tecnología

- **Backend:** AWS Lambda en Python 3.13, detrás de API Gateway **HTTP API**. Sin frameworks web; ruteo por path en `app.py`.
- **IaC:** AWS SAM (`template.yaml`). Todo recurso de AWS se define ahí, nada a mano en la consola (salvo Amplify y el Budget).
- **Datos:** `backend/data/horarios.json` versionado y empaquetado con la Lambda. Sin base de datos en el MVP.
- **Frontend:** HTML/CSS/JS estático sin framework ni build, móvil primero. Hosting en AWS Amplify.
- **Monitoreo:** CloudWatch Logs y una alarma de errores de la Lambda.
- **Costo objetivo:** capa gratuita (US$0–0,20). Hay un AWS Budget de US$1 con alerta.

## Convenciones

- `franja.py` es lógica pura (sin boto3 ni AWS): recibe la hora de Lima y el grupo, devuelve un dict. Así se prueba con pytest sin mocks.
- Zona horaria: `zoneinfo.ZoneInfo("America/Lima")`; si el runtime no trae tzdata, usar un desfase fijo de UTC−5.
- La ventana del camión cruza la medianoche (20:00–02:00): tratarla explícitamente.
- Respuestas JSON con CORS habilitado para el dominio de Amplify.

## Comandos

- Tests: `pytest backend/tests`
- Local: `sam build && sam local start-api`
- Desplegar: `sam deploy` (la primera vez, `sam deploy --guided`)
