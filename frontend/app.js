// Villa a Tiempo — lógica de la interfaz
// API_URL viene de config.js, cargado antes que este archivo.

/* ============================================================
   Utilidades DOM
   ============================================================ */
function $(id) { return document.getElementById(id); }
function mostrar(el) { el.classList.remove('oculto'); }
function ocultar(el) { el.classList.add('oculto'); }

function irA(id) {
  const el = $(id);
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

async function llamarApi(ruta, opciones) {
  const resp = await fetch(API_URL + ruta, opciones);
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || 'Error ' + resp.status);
  }
  return resp.json();
}

const MSG_SIN_CONEXION = 'No pudimos conectar. Revisa tu internet e inténtalo otra vez.';

/* ============================================================
   Tamaño de letra (A− / A+)
   ============================================================ */
const TAMANOS = [100, 115, 130];
let idxTamano = +(localStorage.getItem('vat-tamano') || 0);

function aplicarTamano() {
  document.documentElement.style.fontSize = TAMANOS[idxTamano] + '%';
}

function iniciarTamano() {
  aplicarTamano();
  $('btn-tamano-menos').addEventListener('click', () => {
    if (idxTamano > 0) { idxTamano--; aplicarTamano(); localStorage.setItem('vat-tamano', idxTamano); }
  });
  $('btn-tamano-mas').addEventListener('click', () => {
    if (idxTamano < TAMANOS.length - 1) { idxTamano++; aplicarTamano(); localStorage.setItem('vat-tamano', idxTamano); }
  });
}

/* ============================================================
   1. Estado horario — GET /status
   ============================================================ */
async function cargarEstado() {
  const contenedor = $('estado-resultado');
  const params = new URLSearchParams(window.location.search);
  const nowParam = params.get('now');
  const qs = nowParam ? '?now=' + encodeURIComponent(nowParam) : '';

  try {
    const datos = await llamarApi('/status' + qs, { method: 'GET' });

    let clase, icono, titulo;
    if (datos.puede_sacar) {
      clase = 'estado-si';
      icono = '<span class="material-symbols-rounded estado-icono" aria-hidden="true">check_circle</span>';
      titulo = 'SÍ';
    } else if (datos.en_ruta_camion) {
      clase = 'estado-camion';
      icono = '<span class="material-symbols-rounded estado-icono" aria-hidden="true">local_shipping</span>';
      titulo = 'NO, LA FRANJA YA CERRÓ';
    } else {
      clase = 'estado-no';
      icono = '<span class="material-symbols-rounded estado-icono" aria-hidden="true">cancel</span>';
      titulo = 'NO';
    }

    contenedor.innerHTML = `
      <div class="estado-bloque ${clase}" role="status">
        <span class="estado-icono" aria-hidden="true">${icono}</span>
        <div>
          <div class="estado-titulo">${titulo}</div>
          <p class="estado-mensaje">${datos.mensaje || ''}</p>
        </div>
      </div>`;

    contenedor.dataset.mensajeTts = datos.mensaje || titulo;

    // Vigencia
    const vigEl = $('estado-vigencia');
    if (datos.vigencia) {
      vigEl.innerHTML = '<span class="material-symbols-rounded" aria-hidden="true" style="font-size:1.1em">info</span> ' + datos.vigencia;
      mostrar(vigEl);
    } else {
      ocultar(vigEl);
    }

    // Enlace .ics
    const enlaceIcs = $('enlace-ics');
    if (enlaceIcs) enlaceIcs.href = API_URL + '/reminder.ics';

  } catch (_e) {
    contenedor.innerHTML = `<p class="error-msg">${MSG_SIN_CONEXION}</p>`;
  }
}

/* ============================================================
   2. TTS — POST /tts
   ============================================================ */
async function escuchar(texto, audioEl, boton) {
  if (!texto) return;
  const original = boton.innerHTML;
  boton.disabled = true;
  boton.innerHTML = boton.innerHTML.replace(/>\s*\S.*$/, '> Cargando…');
  try {
    const datos = await llamarApi('/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ texto }),
    });
    audioEl.src = datos.audio_url;
    audioEl.play();
  } catch (_e) {
    alert(MSG_SIN_CONEXION);
  } finally {
    boton.disabled = false;
    boton.innerHTML = original;
  }
}

/* ============================================================
   3. Pregúntale a Villa — POST /ask
   ============================================================ */
async function enviarPregunta() {
  const campo    = $('campo-pregunta');
  const pregunta = campo.value.trim();
  if (!pregunta) { campo.focus(); return; }

  const respuestaBox = $('respuesta-ask');
  const textoEl      = $('texto-respuesta');
  const artsEl       = $('respuesta-arts');
  const btn          = $('btn-preguntar');

  btn.disabled = true;
  btn.textContent = '⏳ Consultando…';
  textoEl.textContent = '';
  artsEl.innerHTML = '';
  mostrar(respuestaBox);

  try {
    const datos = await llamarApi('/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pregunta }),
    });
    textoEl.textContent = datos.respuesta || 'Sin respuesta.';
    respuestaBox.dataset.mensajeTts = datos.respuesta || '';

    // Insignias de artículos
    if (datos.articulos && datos.articulos.length) {
      artsEl.innerHTML = datos.articulos
        .map(n => `<span class="badge-art">art. ${n}</span>`)
        .join('');
    }
  } catch (_e) {
    textoEl.textContent = MSG_SIN_CONEXION;
  } finally {
    btn.disabled = false;
    btn.textContent = 'Preguntar';
  }
}

/* ============================================================
   4. Web Speech API — micrófono
   ============================================================ */
function avisoMicrofono(texto) {
  const msg = $('msg-microfono');
  if (!msg) return;
  if (texto) { msg.textContent = texto; mostrar(msg); }
  else { msg.textContent = ''; ocultar(msg); }
}

function iniciarMicrofono() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const btn = $('btn-microfono');
  if (!btn) return;

  // El botón se ve siempre, para que la pantalla sea igual para todos.
  // Si el navegador no permite dictar, explicamos qué hacer.
  if (!SR) {
    btn.addEventListener('click', () => {
      avisoMicrofono('Este navegador no permite dictar. Escribe tu pregunta o abre la página en Google Chrome.');
      $('campo-pregunta').focus();
    });
    return;
  }

  const rec = new SR();
  rec.lang = 'es-PE';
  rec.continuous = false;
  rec.interimResults = false;
  let activo = false;

  btn.addEventListener('click', () => {
    if (activo) { rec.stop(); return; }
    avisoMicrofono('');
    try { rec.start(); }
    catch (e) { avisoMicrofono('No pudimos usar el micrófono. Escribe tu pregunta.'); }
  });

  rec.onstart = () => {
    activo = true;
    btn.innerHTML = '<span class="material-symbols-rounded" aria-hidden="true">mic</span> Grabando…';
    btn.setAttribute('aria-label', 'Grabando… Presiona para detener');
  };
  rec.onresult = e => {
    $('campo-pregunta').value = e.results[0][0].transcript;
    enviarPregunta();
  };
  rec.onerror = e => {
    if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {
      avisoMicrofono('Para dictar, permite el uso del micrófono en tu navegador. También puedes escribir tu pregunta.');
    } else if (e.error === 'no-speech') {
      avisoMicrofono('No te escuchamos. Aprieta «Hablar» y di tu pregunta.');
    } else {
      avisoMicrofono('No pudimos usar el micrófono. Escribe tu pregunta.');
    }
  };
  rec.onend = () => {
    activo = false;
    btn.innerHTML = '<span class="material-symbols-rounded" aria-hidden="true">mic</span> Hablar';
    btn.setAttribute('aria-label', 'Dictar pregunta por micrófono');
  };
}

/* ============================================================
   5. Reporte guiado — 4 pasos
   ============================================================ */
const estadoReporte = { tipo: '', s3Key: null, referencia: '', foto: null };

function irAPaso(n, conScroll = true) {
  [1, 2, 3, 4].forEach(i => {
    const el = $('paso-' + i);
    if (el) { if (i === n) mostrar(el); else ocultar(el); }
  });

  // Puntos de progreso
  [1, 2, 3, 4].forEach(i => {
    const pt = $('punto-' + i);
    if (!pt) return;
    pt.classList.remove('activo', 'hecho');
    if (i < n) pt.classList.add('hecho');
    else if (i === n) pt.classList.add('activo');
  });

  const texPaso = $('texto-paso');
  if (texPaso) texPaso.textContent = `Paso ${n} de 4`;

  if (conScroll) irA('seccion-reporte');
}

// Paso 1
function iniciarPaso1() {
  document.querySelectorAll('.btn-opcion').forEach(btn => {
    btn.addEventListener('click', () => {
      estadoReporte.tipo  = btn.dataset.tipo;
      estadoReporte.s3Key = null;
      irAPaso(2);
    });
  });
}

// Paso 2
function iniciarPaso2() {
  const campoFoto  = $('campo-foto');          // galería
  const campoCam   = $('campo-foto-camara');   // cámara
  const preview    = $('preview-foto');
  const imgPrev    = $('img-preview');
  const nombreFoto = $('nombre-foto');
  const btnCon     = $('btn-con-foto');
  const btnSin     = $('btn-sin-foto');

  $('btn-tomar-foto').addEventListener('click', () => campoCam.click());
  $('btn-galeria-foto').addEventListener('click', () => campoFoto.click());

  const alElegir = campo => {
    if (campo.files.length > 0) {
      estadoReporte.foto = campo.files[0];
      nombreFoto.textContent = 'Foto lista: ' + estadoReporte.foto.name;
      imgPrev.src = URL.createObjectURL(estadoReporte.foto);
      mostrar(preview);
      mostrar(btnCon);
    }
  };
  campoFoto.addEventListener('change', () => alElegir(campoFoto));
  campoCam.addEventListener('change', () => alElegir(campoCam));

  btnSin.addEventListener('click', () => {
    estadoReporte.s3Key = null;
    irAPaso(3);
  });

  btnCon.addEventListener('click', async () => {
    btnCon.disabled = true;
    btnCon.textContent = '⏳ Subiendo…';
    try {
      await subirFoto(estadoReporte.foto);
    } catch (_e) {
      nombreFoto.textContent = 'No se pudo subir la foto. Continuamos sin ella.';
      estadoReporte.s3Key = null;
    }
    btnCon.disabled = false;
    btnCon.textContent = 'Continuar con foto →';
    irAPaso(3);
  });
}

async function subirFoto(archivo) {
  const datos = await llamarApi('/upload-url', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ tipo: 'foto' }),
  });
  const r = await fetch(datos.upload_url, {
    method: 'PUT',
    body: archivo,
    headers: { 'Content-Type': archivo.type || 'image/jpeg' },
  });
  if (!r.ok) throw new Error('upload fail');
  estadoReporte.s3Key = datos.s3_key;
}

// Paso 3
function iniciarPaso3() {
  $('btn-siguiente-paso3').addEventListener('click', () => {
    const ref = $('campo-referencia').value.trim();
    if (!ref) { $('campo-referencia').focus(); return; }
    estadoReporte.referencia = ref;
    generarBorrador();
  });
}

// Paso 4
async function generarBorrador() {
  irAPaso(4);
  const area = $('texto-reporte');
  area.value = '⏳ Preparando tu reporte…';
  ocultar($('aviso-personas'));

  try {
    const payload = {
      tipo_problema: estadoReporte.tipo,
      referencia:    estadoReporte.referencia,
    };
    if (estadoReporte.s3Key) payload.s3_key = estadoReporte.s3Key;

    const datos = await llamarApi('/report/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    area.value = datos.borrador_reporte;

    // Aviso de privacidad si hay personas detectadas
    if (datos.aviso_privacidad) mostrar($('aviso-personas'));

    // Instrucciones dinámicas
    if (datos.instrucciones_oefa && datos.instrucciones_oefa.length) {
      const lista = $('lista-instrucciones-oefa');
      if (lista) {
        lista.innerHTML = datos.instrucciones_oefa
          .map(p => `<li>${p.replace(/^\d+\.\s*/, '')}</li>`)
          .join('');
      }
    }
    if (datos.enlace_oefa) {
      const enlace = $('enlace-oefa');
      if (enlace) enlace.href = datos.enlace_oefa;
    }
  } catch (_e) {
    area.value = armarBorradorLocal();
  }
}

function armarBorradorLocal() {
  const lineas = [
    'Problema: ' + estadoReporte.tipo,
    'Ubicación: ' + estadoReporte.referencia,
    'Distrito: Villa El Salvador, Lima',
  ];
  if (estadoReporte.s3Key) lineas.push('Tengo una foto del problema para adjuntar.');
  return lineas.join('\n');
}

function iniciarPaso4() {
  $('btn-copiar').addEventListener('click', async () => {
    const texto = $('texto-reporte').value;
    try {
      await navigator.clipboard.writeText(texto);
    } catch (_) {
      $('texto-reporte').select();
      document.execCommand('copy');
    }
    const msg = $('msg-copiado');
    mostrar(msg);
    setTimeout(() => ocultar(msg), 3000);
  });

  $('btn-nuevo-reporte').addEventListener('click', () => {
    estadoReporte.tipo = '';
    estadoReporte.s3Key = null;
    estadoReporte.referencia = '';
    $('campo-referencia').value = '';
    $('campo-foto').value = '';
    $('campo-foto-camara').value = '';
    estadoReporte.foto = null;
    ocultar($('preview-foto'));
    ocultar($('btn-con-foto'));
    ocultar($('msg-copiado'));
    ocultar($('aviso-personas'));
    irAPaso(1, false);
  });
}

/* ============================================================
   Inicialización
   ============================================================ */
document.addEventListener('DOMContentLoaded', () => {
  iniciarTamano();

  // Estado
  cargarEstado();
  setInterval(cargarEstado, 60000);

  $('btn-escuchar-estado').addEventListener('click', () => {
    const txt = ($('estado-resultado').dataset.mensajeTts || '').trim();
    if (txt) escuchar(txt, $('audio-estado'), $('btn-escuchar-estado'));
  });

  // Pregunta
  $('btn-preguntar').addEventListener('click', enviarPregunta);
  $('campo-pregunta').addEventListener('keydown', e => {
    if (e.key === 'Enter') enviarPregunta();
  });
  document.querySelectorAll('.btn-ejemplo').forEach(btn => {
    btn.addEventListener('click', () => {
      $('campo-pregunta').value = btn.dataset.pregunta;
      enviarPregunta();
    });
  });

  $('btn-escuchar-respuesta').addEventListener('click', () => {
    const txt = ($('respuesta-ask').dataset.mensajeTts || '').trim();
    if (txt) escuchar(txt, $('audio-respuesta'), $('btn-escuchar-respuesta'));
  });

  iniciarMicrofono();

  // Reporte
  iniciarPaso1();
  iniciarPaso2();
  iniciarPaso3();
  iniciarPaso4();
  irAPaso(1, false);
});
