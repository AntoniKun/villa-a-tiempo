// Villa a Tiempo — lógica de la interfaz (Wave 8)
// API_URL viene de config.js, cargado antes que este archivo.

/* ============================================================
   Utilidades
   ============================================================ */

function $(id) { return document.getElementById(id); }

function mostrar(el) { el.classList.remove('oculto'); }
function ocultar(el) { el.classList.add('oculto'); }

async function llamarApi(ruta, opciones) {
  const url = API_URL + ruta;
  const resp = await fetch(url, opciones);
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || `Error ${resp.status}`);
  }
  return resp.json();
}

/* ============================================================
   1. Estado horario — GET /status
   ============================================================ */

async function cargarEstado() {
  const contenedor = $('estado-resultado');

  // Parámetro ?now=... para la demo del video
  const params = new URLSearchParams(window.location.search);
  const nowParam = params.get('now');
  const qs = nowParam ? '?now=' + encodeURIComponent(nowParam) : '';

  try {
    const datos = await llamarApi('/status' + qs, { method: 'GET' });

    const icono   = datos.puede_sacar ? '✅' : '🚫';
    const titulo  = datos.puede_sacar
      ? 'Sí, puedes sacar tu basura ahora'
      : 'No puedes sacar tu basura ahora';
    const clase   = datos.puede_sacar ? 'estado-si' : 'estado-no';

    const vigenciaTxt = datos.vigencia
      ? `<p class="estado-vigencia">ℹ️ ${datos.vigencia}</p>`
      : '';

    contenedor.innerHTML = `
      <div class="estado-caja ${clase}" role="status">
        <span class="estado-icono" aria-hidden="true">${icono}</span>
        <strong class="estado-texto">${titulo}</strong>
        <p class="estado-mensaje">${datos.mensaje || ''}</p>
      </div>
      ${vigenciaTxt}`;

    // Guardamos el mensaje para el botón "Escuchar"
    contenedor.dataset.mensajeTts = datos.mensaje || titulo;

    // Actualizamos el enlace del .ics con la URL base correcta
    const enlaceIcs = $('enlace-ics');
    if (enlaceIcs) enlaceIcs.href = API_URL + '/reminder.ics';

  } catch (_e) {
    contenedor.innerHTML = `<p class="error-msg">No pudimos conectar. Revisa tu internet e inténtalo otra vez.</p>`;
  }
}

/* ============================================================
   2. TTS — POST /tts
   ============================================================ */

async function escuchar(texto, audioEl, boton) {
  if (!texto) return;
  const textoOriginal = boton.textContent;
  boton.disabled = true;
  boton.textContent = '⏳ Cargando…';
  try {
    const datos = await llamarApi('/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ texto }),
    });
    audioEl.src = datos.audio_url;
    audioEl.play();
  } catch (_e) {
    alert('No pudimos conectar. Revisa tu internet e inténtalo otra vez.');
  } finally {
    boton.disabled = false;
    boton.textContent = textoOriginal;
  }
}

/* ============================================================
   3. Pregúntale a Villa — POST /ask
   ============================================================ */

async function enviarPregunta() {
  const campo    = $('campo-pregunta');
  const pregunta = campo.value.trim();
  if (!pregunta) {
    campo.focus();
    return;
  }

  const respuestaBox  = $('respuesta-ask');
  const textoEl       = $('texto-respuesta');
  const btnPreguntar  = $('btn-preguntar');

  btnPreguntar.disabled = true;
  btnPreguntar.textContent = '⏳ Consultando…';
  textoEl.textContent = '';
  mostrar(respuestaBox);

  try {
    const datos = await llamarApi('/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pregunta }),
    });
    textoEl.textContent = datos.respuesta || 'Sin respuesta.';
    respuestaBox.dataset.mensajeTts = datos.respuesta || '';
  } catch (_e) {
    textoEl.textContent = 'No pudimos conectar. Revisa tu internet e inténtalo otra vez.';
  } finally {
    btnPreguntar.disabled = false;
    btnPreguntar.textContent = 'Preguntar';
  }
}

/* ============================================================
   4. Web Speech API — micrófono
   ============================================================ */

function iniciarMicrofono() {
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  const btn = $('btn-microfono');

  if (!SpeechRecognition) {
    btn.style.display = 'none';
    return;
  }

  const rec = new SpeechRecognition();
  rec.lang  = 'es-PE';
  rec.continuous    = false;
  rec.interimResults = false;

  let escuchando = false;

  btn.addEventListener('click', () => {
    if (escuchando) {
      rec.stop();
      return;
    }
    rec.start();
  });

  rec.onstart = () => {
    escuchando = true;
    btn.textContent = '🔴';
    btn.setAttribute('aria-label', 'Grabando… Presiona para detener');
  };

  rec.onresult = (e) => {
    const transcripcion = e.results[0][0].transcript;
    $('campo-pregunta').value = transcripcion;
    enviarPregunta();
  };

  rec.onend = () => {
    escuchando = false;
    btn.textContent = '🎙️';
    btn.setAttribute('aria-label', 'Dictar pregunta por micrófono');
  };

  rec.onerror = () => {
    escuchando = false;
    btn.textContent = '🎙️';
    btn.setAttribute('aria-label', 'Dictar pregunta por micrófono');
  };
}

/* ============================================================
   5. Reporte guiado — 4 pasos
   ============================================================ */

const estadoReporte = {
  tipo:       '',
  s3Key:      null,
  referencia: '',
};

function irAPaso(numPaso, conScroll = true) {
  [1, 2, 3, 4].forEach(n => {
    const el = $('paso-' + n);
    if (el) {
      if (n === numPaso) mostrar(el);
      else ocultar(el);
    }
  });
  if (conScroll) {
    $('seccion-reporte').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

// ── Paso 1: elegir tipo ──────────────────────────────────────────────────────
function iniciarPaso1() {
  document.querySelectorAll('.btn-opcion').forEach(btn => {
    btn.addEventListener('click', () => {
      estadoReporte.tipo   = btn.dataset.tipo;
      estadoReporte.s3Key  = null;
      irAPaso(2);
    });
  });
}

// ── Paso 2: foto opcional ────────────────────────────────────────────────────
function iniciarPaso2() {
  const campoFoto  = $('campo-foto');
  const nombreFoto = $('nombre-foto');
  const btnConFoto = $('btn-con-foto');
  const btnSinFoto = $('btn-sin-foto');

  campoFoto.addEventListener('change', () => {
    if (campoFoto.files.length > 0) {
      nombreFoto.textContent = '📎 ' + campoFoto.files[0].name;
      mostrar(btnConFoto);
    } else {
      nombreFoto.textContent = '';
      ocultar(btnConFoto);
    }
  });

  btnSinFoto.addEventListener('click', () => {
    estadoReporte.s3Key = null;
    irAPaso(3);
  });

  btnConFoto.addEventListener('click', async () => {
    btnConFoto.disabled  = true;
    btnConFoto.textContent = '⏳ Subiendo…';
    try {
      await subirFoto(campoFoto.files[0]);
    } catch (e) {
      // Si falla la subida, continuamos sin foto y mostramos aviso amable
      nombreFoto.textContent = '⚠️ No se pudo subir la foto, continuamos sin ella.';
      estadoReporte.s3Key = null;
    }
    btnConFoto.disabled  = false;
    btnConFoto.textContent = 'Continuar con foto →';
    irAPaso(3);
  });
}

async function subirFoto(archivo) {
  // Pide URL prefirmada
  const datos = await llamarApi('/upload-url', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ tipo: 'foto' }),
  });
  // Sube directamente al bucket
  const resp = await fetch(datos.upload_url, {
    method: 'PUT',
    body: archivo,
    headers: { 'Content-Type': archivo.type || 'image/jpeg' },
  });
  if (!resp.ok) throw new Error('Error al subir foto');
  estadoReporte.s3Key = datos.s3_key;
}

// ── Paso 3: referencia ───────────────────────────────────────────────────────
function iniciarPaso3() {
  $('btn-siguiente-paso3').addEventListener('click', () => {
    const ref = $('campo-referencia').value.trim();
    if (!ref) {
      $('campo-referencia').focus();
      return;
    }
    estadoReporte.referencia = ref;
    generarBorrador();
  });
}

// ── Paso 4: texto listo ──────────────────────────────────────────────────────
async function generarBorrador() {
  irAPaso(4);
  const areaTexto = $('texto-reporte');
  areaTexto.value = '⏳ Preparando tu reporte…';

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
    areaTexto.value = datos.borrador_reporte;

    // Actualizar instrucciones y enlace desde la respuesta del servidor
    if (datos.instrucciones_oefa && datos.instrucciones_oefa.length) {
      const lista = $('lista-instrucciones-oefa');
      if (lista) {
        lista.innerHTML = datos.instrucciones_oefa
          .map(paso => `<li>${paso.replace(/^\d+\.\s*/, '')}</li>`)
          .join('');
      }
    }
    if (datos.enlace_oefa) {
      const enlace = $('enlace-oefa');
      if (enlace) enlace.href = datos.enlace_oefa;
    }
  } catch (_e) {
    // Si la API no está disponible, armamos el texto localmente
    areaTexto.value = armarBorradorLocal();
  }
}

function armarBorradorLocal() {
  const lineas = [
    `Problema: ${estadoReporte.tipo}`,
    `Ubicación: ${estadoReporte.referencia}`,
    'Distrito: Villa El Salvador, Lima',
  ];
  if (estadoReporte.s3Key) lineas.push('Se adjunta foto como evidencia.');
  return lineas.join('\n');
}

function iniciarPaso4() {
  $('btn-copiar').addEventListener('click', async () => {
    const texto = $('texto-reporte').value;
    try {
      await navigator.clipboard.writeText(texto);
    } catch (_) {
      // Fallback para navegadores sin clipboard API
      $('texto-reporte').select();
      document.execCommand('copy');
    }
    const msg = $('msg-copiado');
    mostrar(msg);
    setTimeout(() => ocultar(msg), 3000);
  });

  $('btn-nuevo-reporte').addEventListener('click', () => {
    estadoReporte.tipo       = '';
    estadoReporte.s3Key      = null;
    estadoReporte.referencia = '';
    $('campo-referencia').value = '';
    $('campo-foto').value        = '';
    $('nombre-foto').textContent  = '';
    ocultar($('btn-con-foto'));
    ocultar($('msg-copiado'));
    irAPaso(1);
  });
}

/* ============================================================
   Inicialización
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  // 1. Estado horario (carga inicial + refresco cada 60 s)
  cargarEstado();
  setInterval(cargarEstado, 60000);

  // 2. Botón "Escuchar" del estado
  $('btn-escuchar-estado').addEventListener('click', () => {
    const texto = ($('estado-resultado').dataset.mensajeTts || '').trim();
    if (texto) escuchar(texto, $('audio-estado'), $('btn-escuchar-estado'));
  });

  // 3. Pregúntale a Villa
  $('btn-preguntar').addEventListener('click', enviarPregunta);
  $('campo-pregunta').addEventListener('keydown', e => {
    if (e.key === 'Enter') enviarPregunta();
  });

  // Botones de ejemplo
  document.querySelectorAll('.btn-ejemplo').forEach(btn => {
    btn.addEventListener('click', () => {
      $('campo-pregunta').value = btn.dataset.pregunta;
      enviarPregunta();
    });
  });

  // 4. Escuchar respuesta
  $('btn-escuchar-respuesta').addEventListener('click', () => {
    const texto = ($('respuesta-ask').dataset.mensajeTts || '').trim();
    if (texto) escuchar(texto, $('audio-respuesta'), $('btn-escuchar-respuesta'));
  });

  // 5. Micrófono
  iniciarMicrofono();

  // 6. Reporte guiado
  iniciarPaso1();
  iniciarPaso2();
  iniciarPaso3();
  iniciarPaso4();
  irAPaso(1, false); // Empieza en paso 1
});
