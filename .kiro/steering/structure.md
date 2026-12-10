# Estructura

```
backend/src/app.py        handler de Lambda: /sectores, /franja, /ics
backend/src/franja.py     cálculo del estado de la franja (lógica pura)
backend/src/ics.py        generación del calendario .ics
backend/data/horarios.json
backend/tests/            pytest
template.yaml             SAM
frontend/                 index.html, app.js, styles.css, cartel.html, cartel.js, vendor/
docs/plan.md              plan aprobado (fuente de verdad del alcance)
docs/fuentes/             enlaces y capturas de la ordenanza
```

Las specs de Kiro van en `.kiro/specs/villa-a-tiempo/`.
