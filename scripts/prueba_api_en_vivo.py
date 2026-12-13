"""Pruebas de humo contra la API desplegada de Villa a Tiempo."""
import json, sys, time, urllib.request, urllib.error, zlib, struct

API = "https://x0x4c3lzh2.execute-api.us-east-2.amazonaws.com"
ORIGEN = "https://villa-a-tiempo.amplify.app"
ok = fallas = 0


def pedir(metodo, ruta, cuerpo=None, cabeceras=None, url=None):
    datos = json.dumps(cuerpo).encode() if isinstance(cuerpo, (dict, list)) else cuerpo
    h = {"Origin": ORIGEN}
    if isinstance(cuerpo, (dict, list)):
        h["Content-Type"] = "application/json"
    h.update(cabeceras or {})
    req = urllib.request.Request(url or API + ruta, data=datos, method=metodo, headers=h)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read(), time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read(), time.time() - t0


def chequear(nombre, condicion, detalle=""):
    global ok, fallas
    if condicion:
        ok += 1
        print(f"  OK    {nombre}")
    else:
        fallas += 1
        print(f"  FALLA {nombre}  {detalle}")


print("== /status: bordes horarios (hora de Lima)")
casos = {
    "16:59": (False, False), "17:00": (True, False), "19:59": (True, False), "20:00": (False, True),
    "23:59": (False, True), "00:30": (False, True), "01:59": (False, True), "02:00": (False, False),
}
for hora, (puede, camion) in casos.items():
    s, h, b, t = pedir("GET", f"/status?now=2026-12-14T{hora}:00-05:00")
    d = json.loads(b)
    chequear(f"{hora} -> puede_sacar={puede}, camion={camion}",
             s == 200 and d["puede_sacar"] is puede and d["en_ruta_camion"] is camion and d["simulado"] is True,
             f"{s} {d.get('puede_sacar')} {d.get('en_ruta_camion')}")
s, h, b, t = pedir("GET", "/status")
d = json.loads(b)
chequear("sin now: campos completos y simulado=false",
         s == 200 and d["simulado"] is False and all(k in d for k in
         ["mensaje", "franja", "servicio", "proxima_apertura", "articulo", "vigencia"]))
chequear("vigencia menciona 2027", "2027" in d["vigencia"])
chequear("franja 17:00-20:00 y servicio 20:00-02:00",
         d["franja"] == {"inicio": "17:00", "fin": "20:00"} and d["servicio"] == {"inicio": "20:00", "fin": "02:00"})
s, *_ = pedir("GET", "/status?now=hola")
chequear("now inválido -> 400", s == 400, s)
s, h, b, t = pedir("GET", "/status?now=2026-12-14T21:00:00")
chequear("now sin zona se toma como Lima (21:00 -> camión)", json.loads(b)["en_ruta_camion"] is True)

print("== /ask")
preguntas = {
    "¿Puedo quemar basura?": "13", "¿A qué hora saco la basura?": "14", "¿Qué hago con el desmonte?": "8",
    "¿Pasa el camión los domingos?": "15", "¿Desde cuándo rige la ordenanza?": "Segundo", "¿Me pueden multar?": "18",
}
for q, art in preguntas.items():
    s, h, b, t = pedir("POST", "/ask", {"pregunta": q})
    d = json.loads(b)
    chequear(f"{q} -> art. {art} ({t:.1f}s)", s == 200 and d["articulos"] == [art] and d["fuente"] == "local", d.get("articulos"))
s, h, b, t = pedir("POST", "/ask", {"pregunta": "¿Puedo quemar basura?"})
d = json.loads(b)
chequear("quemar: cita (art. 13), multa 50 % y vigencia", "(art. 13)" in d["respuesta"] and "50 %" in d["respuesta"] and "2027" in d["respuesta"])
s, h, b, t = pedir("POST", "/ask", {"pregunta": "¿Cuánto cuesta un pasaje a Cusco?"})
chequear("fuera de tema -> deriva a la Municipalidad", "No lo dice la ordenanza" in json.loads(b)["respuesta"])
s, h, b, t = pedir("POST", "/ask", {"pregunta": "¿Cuánto es la multa por sacar la basura fuera de hora?"})
chequear("multa fuera de hora: no inventa monto", "no dice el monto" in json.loads(b)["respuesta"])
s, *_ = pedir("POST", "/ask", {})
chequear("sin pregunta -> 400", s == 400, s)
s, *_ = pedir("POST", "/ask", b"{no es json", {"Content-Type": "application/json"})
chequear("JSON inválido -> 400", s == 400, s)

print("== /tts")
s, h, b, t = pedir("POST", "/tts", {"texto": "Puedes sacar tu basura de cinco a ocho de la noche."})
d = json.loads(b)
chequear(f"genera audio_url ({t:.1f}s)", s == 200 and "audio_url" in d, s)
s2, h2, b2, _ = pedir("GET", "", url=d["audio_url"], cabeceras={"Origin": ORIGEN})
chequear("el MP3 se descarga (audio/mpeg)", s2 == 200 and h2.get("Content-Type") == "audio/mpeg" and len(b2) > 5000, (s2, h2.get("Content-Type"), len(b2)))
chequear("URL prefirmada regional (us-east-2)", ".s3.us-east-2.amazonaws.com/tts/" in d["audio_url"])
s, *_ = pedir("POST", "/tts", {"texto": "  "})
chequear("texto vacío -> 400", s == 400, s)

print("== /reminder.ics")
s, h, b, t = pedir("GET", "/reminder.ics")
txt = b.decode("utf-8")
chequear("200 y text/calendar", s == 200 and h.get("Content-Type", "").startswith("text/calendar"))
chequear("se descarga como archivo", "attachment" in {k.lower(): v for k, v in h.items()}.get("content-disposition", ""))
chequear("RRULE diaria a las 17:00 Lima", "RRULE:FREQ=DAILY" in txt and "DTSTART;TZID=America/Lima:" in txt and "T170000" in txt)
chequear("líneas CRLF (RFC 5545)", "\r\n" in txt and "BEGIN:VCALENDAR" in txt and "END:VCALENDAR" in txt)
chequear("VTIMEZONE de Lima UTC-5", "TZID:America/Lima" in txt and "TZOFFSETTO:-0500" in txt)

print("== reporte con foto")
w_, h_ = 32, 24
raw = b"".join(b"\x00" + bytes([90, 90, 90]) * w_ for _ in range(h_))
ch = lambda tp, dt: struct.pack(">I", len(dt)) + tp + dt + struct.pack(">I", zlib.crc32(tp + dt) & 0xffffffff)
png = b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w_, h_, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")
s, h, b, t = pedir("POST", "/upload-url", {"tipo": "foto"})
d = json.loads(b)
chequear("upload-url foto", s == 200 and d["s3_key"].startswith("fotos/"))
s2, *_ = pedir("PUT", "", png, {"Content-Type": "image/png"}, url=d["upload_url"])
chequear("PUT de la foto a S3", s2 == 200, s2)
s3, h3, b3, t3 = pedir("POST", "/report/analyze", {"tipo_problema": "Basura acumulada", "referencia": "Prueba automática", "s3_key": d["s3_key"]})
r = json.loads(b3)
chequear(f"report/analyze con foto ({t3:.1f}s)", s3 == 200 and "borrador_reporte" in r and "aviso_privacidad" in r)
chequear("enlace SINADA vigente", r.get("enlace_oefa", "").startswith("https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias"))
chequear("6 instrucciones con 0800-10058", len(r.get("instrucciones_oefa", [])) == 6 and "0800-10058" in " ".join(r["instrucciones_oefa"]))
s, *_ = pedir("POST", "/upload-url", {"tipo": "video"})
chequear("tipo video -> 400", s == 400, s)
s, *_ = pedir("POST", "/report/analyze", {"tipo_problema": "x"})
chequear("sin referencia -> 400", s == 400, s)

print("== CORS y rutas")
s, h, *_ = pedir("OPTIONS", "/ask", cabeceras={"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
chequear("preflight desde Amplify permitido", s in (200, 204) and h.get("access-control-allow-origin") == ORIGEN, (s, h.get("access-control-allow-origin")))
s, h, *_ = pedir("OPTIONS", "/ask", cabeceras={"Origin": "https://sitio-ajeno.com", "Access-Control-Request-Method": "POST"})
chequear("preflight desde otro sitio NO permitido", "access-control-allow-origin" not in {k.lower() for k in h})
s, *_ = pedir("GET", "/no-existe")
chequear("ruta inexistente -> 404", s == 404, s)
s, h, b, t = pedir("GET", "", url="https://villa-a-tiempo.amplify.app/")
chequear("Amplify sirve la página", s == 200 and b"Villa a Tiempo" in b)
chequear("la página apunta a la API real", API.encode() in pedir("GET", "", url="https://villa-a-tiempo.amplify.app/config.js")[2])

print(f"\nResultado: {ok} OK, {fallas} fallas")
sys.exit(1 if fallas else 0)
