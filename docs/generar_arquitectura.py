"""Genera docs/arquitectura.svg (atributos en línea, sin clases CSS)."""
import sys

AZUL, AMARILLO, LIMA, GRIS = "#051E66", "#FFCC00", "#7FFF00", "#8A93A8"
SUAVE, FONDO = "#3D4A6B", "#F8F8F8"
out = []
w = out.append


def caja(x, y, ancho, alto, titulo, lineas, aws=True, punteada=False):
    borde = GRIS if punteada else AZUL
    dash = ' stroke-dasharray="8 6"' if punteada else ""
    w(f'<rect x="{x}" y="{y}" width="{ancho}" height="{alto}" rx="18" fill="#FFFFFF" stroke="{borde}" stroke-width="2.5"{dash}/>')
    if aws and not punteada:
        w(f'<rect x="{x}" y="{y}" width="{ancho}" height="10" rx="5" fill="{AMARILLO}"/>')
    color_t = SUAVE if punteada else AZUL
    w(f'<text x="{x + 20}" y="{y + 46}" font-size="20" font-weight="700" fill="{color_t}">{titulo}</text>')
    for i, l in enumerate(lineas):
        w(f'<text x="{x + 20}" y="{y + 74 + i * 24}" font-size="15" fill="{SUAVE}">{l}</text>')


def flecha(d, doble=False, gris=False):
    color = GRIS if gris else AZUL
    m = "fg" if gris else "f"
    extra = f' marker-start="url(#{m})"' if doble else ""
    dash = ' stroke-dasharray="8 6"' if gris else ""
    w(f'<path d="{d}" stroke="{color}" stroke-width="2.5" fill="none" marker-end="url(#{m})"{extra}{dash}/>')


def etiqueta(x, y, texto, gris=False):
    color = GRIS if gris else AZUL
    estilo = ' font-style="italic"' if gris else ""
    w(f'<text x="{x}" y="{y}" font-size="14" font-weight="600" fill="{color}"{estilo}>{texto}</text>')


w('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000" '
  'font-family="Lexend, Segoe UI, Arial, sans-serif">')
w('<defs>')
for mid, col in (("f", AZUL), ("fg", GRIS)):
    w(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
      f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
w('</defs>')
w(f'<rect width="1600" height="1000" fill="{FONDO}"/>')
w(f'<rect x="0" y="0" width="1600" height="8" fill="{AMARILLO}"/>')
w(f'<text x="60" y="64" font-size="34" font-weight="700" fill="{AZUL}">Villa a Tiempo · Arquitectura en AWS (us-east-2)</text>')
w(f'<text x="60" y="94" font-size="18" fill="{SUAVE}">Asistente web por voz para cumplir la Ordenanza 542-MVES · '
  'Backend definido como código en template.yaml (AWS SAM)</text>')

# Zonas
w('<rect x="40" y="130" width="300" height="820" rx="22" fill="#F3F5FA" stroke="#DDE2EE" stroke-width="2"/>')
w(f'<text x="62" y="162" font-size="17" font-weight="700" fill="{AZUL}" letter-spacing="1">VECINO</text>')
w(f'<rect x="380" y="130" width="1180" height="820" rx="22" fill="#FFFBEA" stroke="{AMARILLO}" stroke-width="3"/>')
w(f'<text x="404" y="162" font-size="17" font-weight="700" fill="{AZUL}" letter-spacing="1">AWS · CUENTA DEL PROYECTO · us-east-2</text>')

# Cajas del vecino
caja(70, 190, 240, 170, "Celular o PC", ["Navegador, sin descargas", "Dicta la pregunta con", "Web Speech API"], aws=False)
caja(70, 560, 240, 140, "Formulario SINADA", ["OEFA · denuncias", "ambientales (puede", "ser anónima)"], aws=False)
caja(70, 770, 240, 130, "Calendario", ["Recordatorio diario", "a las 17:00 (Lima)"], aws=False)

# Cajas de AWS
caja(420, 190, 300, 130, "AWS Amplify Hosting", ["Frontend HTML/CSS/JS sin build", "Se publica solo con cada push", "a GitHub (main)"])
caja(420, 400, 300, 172, "Amazon API Gateway", ["HTTP API, 6 rutas", "/status /ask /tts /reminder.ics", "/upload-url /report/analyze", "CORS: solo el dominio de Amplify"])
caja(420, 640, 300, 120, "Amazon CloudWatch", ["Logs de la Lambda y alarma", "si hay 5 errores en 5 min"])
caja(800, 400, 330, 220, "AWS Lambda · Python 3.12", ["app.py: ruteo por path", "estado.py: hora de Lima (lógica pura)", "ask.py: busca en la ordenanza", "tts.py · reporte.py · ics.py", "ordenanza.json va en el paquete"])
caja(800, 650, 330, 136, "Amazon Bedrock", ["Claude Haiku 4.5 · listo en el código", "Desactivado: cuota 0 en el plan", "gratuito (ASK_MODO=local)"], punteada=True)
caja(1220, 190, 300, 120, "Amazon Polly", ["Voz Lupe (es-US), motor", "standard: texto → MP3"])
caja(1220, 400, 300, 172, "Amazon S3", ["tts/ · fotos/ · audios/", "Se borran solos en 1 día", "Sin acceso público:", "solo URL prefirmadas"])
caja(1220, 630, 300, 120, "Amazon Rekognition", ["DetectLabels: basura, humo…", "y aviso si hay personas"])

# Banda inferior
w('<rect x="420" y="820" width="1100" height="100" rx="18" fill="#FFFFFF" stroke="#DDE2EE" stroke-width="2"/>')
w(f'<rect x="440" y="846" width="12" height="48" rx="6" fill="{LIMA}"/>')
w(f'<text x="468" y="866" font-size="20" font-weight="700" fill="{AZUL}">AWS SAM + CloudFormation · AWS Budgets (US$5) · IAM de mínimo privilegio</text>')
w(f'<text x="468" y="894" font-size="15" fill="{SUAVE}">Infraestructura como código en template.yaml · Desarrollado con Kiro (steering y spec) y Claude Code · GitHub → Amplify</text>')

# Flechas del vecino
flecha("M310 245 C 360 245, 370 255, 420 255")
etiqueta(318, 232, "1. abre")
flecha("M290 360 C 290 450, 340 475, 420 475", doble=True)
etiqueta(304, 432, "2. JSON")
flecha("M310 335 C 350 362, 380 368, 420 368 L 1170 368 C 1200 368, 1215 380, 1222 400", doble=True)
etiqueta(560, 360, "3. sube la foto y descarga el audio directo de S3 (URL prefirmada)")
flecha("M150 360 L 150 560")
etiqueta(160, 515, "4. pega el texto")
flecha("M70 300 C 52 300, 52 312, 52 330 L 52 815 C 52 832, 58 835, 70 835")
etiqueta(78, 745, "5. agrega el recordatorio (.ics)")

# Flechas dentro de AWS
flecha("M720 475 L 800 475")
flecha("M1130 430 C 1180 430, 1175 250, 1220 250", doble=True)
etiqueta(1136, 232, "texto ⇄ MP3")
flecha("M1130 475 L 1220 475")
etiqueta(1136, 462, "guarda MP3")
etiqueta(1140, 496, "firma URL")
flecha("M1130 570 C 1180 570, 1180 690, 1220 690")
flecha("M1370 572 L 1370 630")
etiqueta(1380, 606, "Rekognition lee la foto")
flecha("M800 580 C 760 600, 760 690, 720 700")
etiqueta(726, 626, "logs")
flecha("M965 620 L 965 650", gris=True)
etiqueta(975, 641, "opcional", gris=True)

w('</svg>')
open(sys.argv[1], "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("ok")
