/**
 * SPA — Modelado y Simulación UADE 3.1.025
 */

const PLOTLY_CONFIG = {
  responsive: true,
  displayModeBar: true,
  modeBarButtonsToRemove: ['lasso2d', 'select2d', 'toggleSpikelines'],
  displaylogo: false,
  toImageButtonOptions: { format: 'png', scale: 2 },
};

/** Mapa chip JSON → id de sección para enunciado/proc */
const CHIP_SECTION = {
  raices_biseccion: 'raices', raices_puntofijo: 'raices',
  raices_aitken: 'raices', raices_newton: 'raices',
  interpolacion_lagrange: 'interpolacion', interpolacion_df: 'interpolacion',
  interpolacion_tabla: 'interpolacion',
  integracion: 'integracion',
  montecarlo: 'montecarlo', montecarlo_pi: 'montecarlo',
  montecarlo_rechazo: 'montecarlo', montecarlo_doble: 'montecarlo',
  edo: 'edo',
  sistemas_lineales: 'sistemas',
  no_lineales: 'nolineales',
  bifurcaciones: 'bifurcaciones',
};

/** Mapa chip JSON → id de formulario */
const CHIP_FORMS = {
  raices_biseccion: 'form-biseccion',
  raices_puntofijo: 'form-punto-fijo',
  raices_aitken: 'form-aitken',
  raices_newton: 'form-newton',
  interpolacion_lagrange: 'form-lagrange',
  interpolacion_df: 'form-diferencias',
  interpolacion_tabla: 'form-deriv-tabla',
  integracion: 'form-integracion',
  montecarlo: 'form-mc-int',
  edo: 'form-edo',
  sistemas_lineales: 'form-sistemas',
  no_lineales: 'form-nl-eq',
  bifurcaciones: 'form-bif-1d',
};

/** Al cargar chip: activar sección/tab */
const CHIP_NAV = {
  interpolacion_lagrange: ['sec-interpolacion', 'tab-i-lg'],
  interpolacion_df: ['sec-interpolacion', 'tab-i-df'],
  interpolacion_tabla: ['sec-interpolacion', 'tab-i-dt'],
};

function num(v, d = 0) {
  if (v === undefined || v === null || String(v).trim() === '') return d;
  const x = parseFloat(String(v).replace(',', '.'));
  return Number.isFinite(x) ? x : d;
}

function intOpt(v) {
  const s = String(v ?? '').trim();
  if (!s) return null;
  const n = parseInt(s, 10);
  return Number.isFinite(n) ? n : null;
}

async function callAPI(endpoint, payload) {
  const res = await fetch(`/api/${endpoint}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return res.json();
}

function renderPlot(divId, fig) {
  const el = document.getElementById(divId);
  if (!el || !fig || !fig.data) return;
  const layout = Object.assign({}, fig.layout, { autosize: true });
  Plotly.react(el, fig.data, layout, PLOTLY_CONFIG).then(() => {
    Plotly.Plots.resize(el);
  });
}

window.addEventListener('resize', () => {
  document.querySelectorAll('.chart-inner').forEach(el => {
    if (el._fullLayout) Plotly.Plots.resize(el);
  });
});

function renderTable(tableId, rows) {
  const tbl = document.getElementById(tableId);
  if (!tbl || !rows || !rows.length) {
    if (tbl) tbl.innerHTML = '';
    return;
  }
  const cols = Object.keys(rows[0]);
  const th = `<thead><tr>${cols.map((c) => `<th>${escapeHtml(c)}</th>`).join('')}</tr></thead>`;
  const tb = rows
    .map(
      (row) =>
        `<tr>${cols.map((c) => `<td>${row[c] !== undefined && row[c] !== null ? escapeHtml(String(row[c])) : ''}</td>`).join('')}</tr>`
    )
    .join('');
  tbl.innerHTML = th + `<tbody>${tb}</tbody>`;
}

function escapeHtml(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function renderPasos(sectionKey, pasos) {
  const panel = document.getElementById(`proc-${sectionKey}`);
  const stepsEl = document.getElementById(`proc-steps-${sectionKey}`);
  if (!panel || !stepsEl || !pasos || !pasos.length) {
    if (panel) panel.style.display = 'none';
    return;
  }
  stepsEl.innerHTML = '';
  pasos.forEach((p) => {
    const d = document.createElement('div');
    if (p === '') {
      d.className = 'proc-step spacer';
    } else if (p.startsWith('━━━')) {
      d.className = 'proc-step header';
      d.textContent = p;
    } else if (p.startsWith('✓') || p.startsWith('Raíz:') || p.startsWith('Converge')) {
      d.className = 'proc-step convergencia';
      d.textContent = p;
    } else if (/^n=\s*\d+/.test(p) || /^t=/.test(p)) {
      d.className = 'proc-step iter';
      d.textContent = p;
    } else {
      d.className = 'proc-step';
      d.textContent = p;
    }
    stepsEl.appendChild(d);
  });
  panel.style.display = 'block';
}

function showErr(id, msg) {
  const e = document.getElementById(id);
  if (!e) return;
  if (msg) {
    e.style.display = 'block';
    e.textContent = msg;
  } else e.style.display = 'none';
}

function switchSection(secId) {
  document.querySelectorAll('.nav-link').forEach((l) => l.classList.remove('active'));
  document.querySelectorAll('.section').forEach((s) => s.classList.remove('active'));
  const link = document.querySelector(`.nav-link[data-section="${secId}"]`);
  if (link) link.classList.add('active');
  const sec = document.getElementById(`sec-${secId}`);
  if (sec) sec.classList.add('active');
}

function activateTabInSection(sectionEl, tabContentId) {
  sectionEl.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
  sectionEl.querySelectorAll('.tab-content').forEach((c) => c.classList.remove('active'));
  const btn = sectionEl.querySelector(`.tab-btn[data-tab="${tabContentId}"]`);
  const pane = sectionEl.querySelector(`#${tabContentId}`);
  if (btn) btn.classList.add('active');
  if (pane) pane.classList.add('active');
}

// ── Navegación ──
document.querySelectorAll('.nav-link').forEach((link) => {
  link.addEventListener('click', (ev) => {
    ev.preventDefault();
    const target = link.dataset.section;
    document.querySelectorAll('.nav-link').forEach((l) => l.classList.remove('active'));
    document.querySelectorAll('.section').forEach((s) => s.classList.remove('active'));
    link.classList.add('active');
    const sec = document.getElementById(`sec-${target}`);
    if (sec) sec.classList.add('active');
  });
});

// ── Tabs (cada botón está en la misma section que los .tab-content) ──
document.querySelectorAll('.tabs .tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    const sec = btn.closest('.section');
    if (!sec) return;
    const tid = btn.dataset.tab;
    sec.querySelectorAll('.tabs .tab-btn').forEach((b) => b.classList.remove('active'));
    sec.querySelectorAll('.panel-left .tab-content').forEach((c) => c.classList.remove('active'));
    btn.classList.add('active');
    const pane = sec.querySelector(`#${tid}`);
    if (pane) pane.classList.add('active');
  });
});

// ── Chips ejercicios ──
async function cargarEjercicios() {
  try {
    const res = await fetch('/api/ejercicios');
    const data = await res.json();
    Object.entries(data).forEach(([key, ejercicios]) => {
      const container = document.getElementById(`chips-${key}`);
      if (!container) return;
      ejercicios.forEach((ej) => {
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'chip';
        chip.textContent = ej.label;
        chip.addEventListener('click', () => cargarEjercicio(key, ej));
        container.appendChild(chip);
      });
    });
  } catch (e) {
    console.warn('ejercicios', e);
  }
}

function cargarEjercicio(chipKey, ej) {
  const params = ej.params || {};

  // Mostrar enunciado si está disponible
  const secKey = CHIP_SECTION[chipKey] || chipKey;
  if (ej.enunciado) {
    const enuncEl = document.getElementById(`enunc-${secKey}`);
    if (enuncEl) {
      enuncEl.innerHTML = `<div class="enunciado-title">Enunciado TP</div>${escapeHtml(ej.enunciado)}`;
      enuncEl.style.display = 'block';
    }
  }

  if (chipKey === 'montecarlo_pi') {
    switchSection('montecarlo');
    const sec = document.getElementById('sec-montecarlo');
    activateTabInSection(sec, 'tab-mc-pi');
    const form = document.getElementById('form-mc-pi');
    if (form) Object.entries(params).forEach(([name, val]) => {
      const el = form.querySelector(`[name="${name}"]`);
      if (el) el.value = val;
    });
    return;
  }

  if (chipKey === 'montecarlo_rechazo') {
    switchSection('montecarlo');
    const sec = document.getElementById('sec-montecarlo');
    activateTabInSection(sec, 'tab-mc-r');
    const form = document.getElementById('form-mc-rechazo');
    if (form) Object.entries(params).forEach(([name, val]) => {
      const el = form.querySelector(`[name="${name}"]`);
      if (el) el.value = val;
    });
    return;
  }

  if (chipKey === 'montecarlo_doble') {
    switchSection('montecarlo');
    const sec = document.getElementById('sec-montecarlo');
    activateTabInSection(sec, 'tab-mc-d');
    const form = document.getElementById('form-mc-doble');
    if (form) Object.entries(params).forEach(([name, val]) => {
      const el = form.querySelector(`[name="${name}"]`);
      if (el) el.value = val;
    });
    return;
  }

  if (chipKey === 'montecarlo') {
    switchSection('montecarlo');
    const sec = document.getElementById('sec-montecarlo');
    if (params.funcion !== undefined) activateTabInSection(sec, 'tab-mc-i');
    else if (params.n !== undefined && Object.keys(params).length <= 2) activateTabInSection(sec, 'tab-mc-pi');

    const active = sec.querySelector('.panel-left .tab-content.active');
    let fid = 'form-mc-int';
    if (active?.id === 'tab-mc-pi') fid = 'form-mc-pi';
    else if (active?.id === 'tab-mc-r') fid = 'form-mc-rechazo';
    else if (active?.id === 'tab-mc-d') fid = 'form-mc-doble';

    const formMc = document.getElementById(fid);
    if (formMc) {
      Object.entries(params).forEach(([name, val]) => {
        const el = formMc.querySelector(`[name="${name}"]`);
        if (el) el.value = val;
      });
    }
    return;
  }

  const formId = CHIP_FORMS[chipKey];
  if (!formId) return;
  const form = document.getElementById(formId);
  if (!form) return;

  if (CHIP_NAV[chipKey]) {
    const [secId, tabId] = CHIP_NAV[chipKey];
    switchSection(secId.replace('sec-', ''));
    const secEl = document.getElementById(secId);
    if (secEl) activateTabInSection(secEl, tabId);
  }

  Object.entries(params).forEach(([name, val]) => {
    const el = form.querySelector(`[name="${name}"]`);
    if (el) el.value = val;
  });

  switchSection(form.closest('.section').id.replace('sec-', ''));
}

async function cargarEjerciciosResueltos() {
  const mount = document.getElementById('resueltos-mount');
  if (!mount) return;
  try {
    const res = await fetch('/api/ejercicios_resueltos');
    const grupos = await res.json();
    renderEjerciciosResueltos(grupos);
  } catch (e) {
    console.warn('ejercicios_resueltos', e);
    mount.innerHTML =
      '<p class="hint-box">No se pudieron cargar los ejercicios resueltos. Comprobá que el servidor esté en ejecución.</p>';
  }
}

function renderEjerciciosResueltos(grupos) {
  const mount = document.getElementById('resueltos-mount');
  if (!mount || !Array.isArray(grupos)) return;
  mount.innerHTML = '';
  grupos.forEach((g) => {
    const wrap = document.createElement('div');
    wrap.className = 'resueltos-grupo';
    const title = document.createElement('h3');
    title.className = 'resueltos-grupo-title';
    title.textContent = g.grupo || '';
    wrap.appendChild(title);
    (g.items || []).forEach((item) => {
      const art = document.createElement('article');
      art.className = 'resuelto-card card';
      const tema = document.createElement('span');
      tema.className = 'resuelto-tema';
      tema.textContent = item.tema || item.chip_key || '';
      const h2 = document.createElement('h2');
      h2.className = 'resuelto-label';
      h2.textContent = item.label || '';
      const head = document.createElement('header');
      head.className = 'resuelto-head';
      head.appendChild(tema);
      if (item.ref_pdf) {
        const ref = document.createElement('div');
        ref.className = 'resuelto-ref';
        ref.textContent = item.ref_pdf;
        head.appendChild(ref);
      }
      head.appendChild(h2);
      const enunc = document.createElement('div');
      enunc.className = 'resuelto-enunciado';
      enunc.textContent = item.enunciado || '';
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'btn-secondary resuelto-open';
      btn.textContent = 'Abrir en simulador';
      btn.addEventListener('click', () => {
        cargarEjercicio(item.chip_key, {
          label: item.label,
          enunciado: item.enunciado,
          params: item.params || {},
        });
      });
      const details = document.createElement('details');
      details.className = 'resuelto-details';
      const sum = document.createElement('summary');
      sum.textContent = 'Solución guiada';
      const pre = document.createElement('pre');
      pre.className = 'resuelto-sol';
      pre.textContent = item.solucion || '';
      details.appendChild(sum);
      details.appendChild(pre);
      art.appendChild(head);
      art.appendChild(enunc);
      art.appendChild(btn);
      art.appendChild(details);
      wrap.appendChild(art);
    });
    mount.appendChild(wrap);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  cargarEjercicios();
  cargarEjerciciosResueltos();
});

// ── RAÍCES ──
async function handleRaices(endpoint, form, prefix) {
  showErr(`err-${prefix}`, null);
  document.getElementById(`res-${prefix}`).innerHTML = '<div class="loading"><div class="spinner"></div>Calculando…</div>';
  const fd = new FormData(form);
  const body = {};
  fd.forEach((v, k) => {
    body[k] = ['a', 'b', 'x0', 'tolerancia', 'h_deriv'].includes(k) ? num(v) : v;
  });
  const data = await callAPI(`raices/${endpoint}`, body);
  document.getElementById(`res-${prefix}`).textContent = '';
  if (!data.ok) {
    showErr(`err-${prefix}`, data.error || 'Error');
    return;
  }
  document.getElementById(`res-${prefix}`).textContent =
    typeof data.resultado === 'number' ? data.resultado.toFixed(10) : JSON.stringify(data.resultado);
  document.getElementById(`info-${prefix}`).textContent = data.info || '';
  renderTable(`table-${prefix}`, data.tabla || []);
  renderPlot(`plot-${prefix}`, data.grafico);
  renderPasos(prefix, data.pasos);
}

document.getElementById('form-biseccion').addEventListener('submit', (e) => {
  e.preventDefault();
  handleRaices('biseccion', e.target, 'raices');
});
document.getElementById('form-punto-fijo').addEventListener('submit', (e) => {
  e.preventDefault();
  handleRaices('punto_fijo', e.target, 'raices');
});
document.getElementById('form-aitken').addEventListener('submit', (e) => {
  e.preventDefault();
  handleRaices('aitken', e.target, 'raices');
});
document.getElementById('form-newton').addEventListener('submit', (e) => {
  e.preventDefault();
  handleRaices('newton_raphson', e.target, 'raices');
});

// ── INTERPOLACIÓN ──
document.getElementById('form-lagrange').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-interpolacion', null);
  const f = e.target;
  const x_datos = f.x_datos.value.split(',').map((s) => num(s.trim()));
  const y_datos = f.y_datos.value.split(',').map((s) => num(s.trim()));
  const payload = { x_datos, y_datos, x_eval: num(f.x_eval.value) };
  const data = await callAPI('interpolacion/lagrange', payload);
  if (!data.ok) {
    showErr('err-interpolacion', data.error);
    return;
  }
  document.getElementById('res-interpolacion').textContent = String(data.resultado);
  document.getElementById('info-interpolacion').textContent = data.info || '';
  renderTable('table-interpolacion', data.tabla || []);
  renderPlot('plot-interpolacion', data.grafico);
  renderPasos('interpolacion', data.pasos);
});

document.getElementById('form-diferencias').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-interpolacion', null);
  const f = e.target;
  const payload = { funcion: f.funcion.value, x: num(f.x.value), h: num(f.h.value, 0.01) };
  const data = await callAPI('interpolacion/diferencias_finitas', payload);
  if (!data.ok) {
    showErr('err-interpolacion', data.error);
    return;
  }
  document.getElementById('res-interpolacion').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-interpolacion').textContent = data.info || '';
  renderTable('table-interpolacion', data.tabla || []);
  renderPlot('plot-interpolacion', data.grafico);
  renderPasos('interpolacion', data.pasos);
});

document.getElementById('form-deriv-tabla').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-interpolacion', null);
  const f = e.target;
  const t_datos = f.t_datos.value.split(',').map((s) => num(s.trim()));
  const x_datos = f.x_datos.value.split(',').map((s) => num(s.trim()));
  const data = await callAPI('interpolacion/derivar_tabla', { t_datos, x_datos });
  if (!data.ok) {
    showErr('err-interpolacion', data.error);
    return;
  }
  document.getElementById('res-interpolacion').textContent = JSON.stringify(data.resultado);
  document.getElementById('info-interpolacion').textContent = data.info || '';
  renderTable('table-interpolacion', data.tabla || []);
  renderPlot('plot-interpolacion', data.grafico);
  renderPasos('interpolacion', data.pasos || []);
});

// ── INTEGRACIÓN ──
document.getElementById('form-integracion').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-integracion', null);
  const f = e.target;
  const metodos = [...f.querySelectorAll('.int-m:checked')].map((c) => c.value);
  const payload = {
    funcion: f.funcion.value,
    a: num(f.a.value),
    b: num(f.b.value),
    n: parseInt(f.n.value, 10),
    metodos,
    exacta: f.exacta.value.trim(),
  };
  const data = await callAPI('integracion/calcular', payload);
  if (!data.ok) {
    showErr('err-integracion', data.error);
    return;
  }
  document.getElementById('info-integracion').textContent = data.info || '';
  renderTable('table-integracion', data.tabla || []);
  renderPlot('plot-integracion', data.grafico);
  renderPasos('integracion', data.pasos);
});

// ── MONTE CARLO ──
document.getElementById('form-mc-int').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-montecarlo', null);
  const f = e.target;
  const payload = {
    funcion: f.funcion.value,
    a: num(f.a.value),
    b: num(f.b.value),
    n: parseInt(f.n.value, 10),
    confianza: num(f.confianza.value, 0.95),
    semilla: intOpt(f.semilla.value),
  };
  const data = await callAPI('montecarlo/integral', payload);
  finishMonteCarlo(data);
});

document.getElementById('form-mc-pi').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-montecarlo', null);
  const f = e.target;
  const data = await callAPI('montecarlo/pi', {
    n: parseInt(f.n.value, 10),
    semilla: intOpt(f.semilla.value),
  });
  finishMonteCarlo(data);
});

document.getElementById('form-mc-rechazo').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-montecarlo', null);
  const f = e.target;
  const data = await callAPI('montecarlo/rechazo', {
    funcion: f.funcion.value,
    a: num(f.a.value),
    b: num(f.b.value),
    y_max: num(f.y_max.value),
    n: parseInt(f.n.value, 10),
    semilla: intOpt(f.semilla.value),
  });
  finishMonteCarlo(data);
});

document.getElementById('form-mc-doble').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-montecarlo', null);
  const f = e.target;
  const data = await callAPI('montecarlo/integral_doble', {
    funcion_xy: f.funcion_xy.value,
    ax: num(f.ax.value),
    bx: num(f.bx.value),
    ay: num(f.ay.value),
    by: num(f.by.value),
    n: parseInt(f.n.value, 10),
    semilla: intOpt(f.semilla.value),
  });
  finishMonteCarlo(data);
});

function finishMonteCarlo(data) {
  document.getElementById('wrap-mc-2').style.display = 'none';
  if (!data.ok) {
    showErr('err-montecarlo', data.error);
    return;
  }
  document.getElementById('res-montecarlo').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-montecarlo').textContent = data.info || '';
  renderTable('table-montecarlo', data.tabla || []);
  const st = document.getElementById('stats-montecarlo');
  st.innerHTML = '';
  if (data.resultado && typeof data.resultado === 'object') {
    Object.entries(data.resultado).forEach(([k, v]) => {
      if (typeof v === 'object') return;
      const d = document.createElement('div');
      d.className = 'stat';
      d.innerHTML = `<div class="stat-label">${escapeHtml(k)}</div><div class="stat-value">${escapeHtml(String(v))}</div>`;
      st.appendChild(d);
    });
  }
  renderPlot('plot-montecarlo', data.grafico);
  renderPasos('montecarlo', data.pasos || []);
}

// ── EDO ──
document.getElementById('form-edo').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-edo', null);
  const f = e.target;
  const metodos = [...f.querySelectorAll('input[name="me"]:checked')].map((c) => c.value);
  const payload = {
    funcion: f.funcion.value,
    y0: num(f.y0.value),
    x0: num(f.x0.value),
    xf: num(f.xf.value),
    h: num(f.h.value),
    metodos,
    exacta: f.exacta.value.trim(),
    verbose_rk4: document.getElementById('chk-verbose-rk4')?.checked || false,
  };
  const data = await callAPI('edo/resolver', payload);
  if (!data.ok) {
    showErr('err-edo', data.error);
    return;
  }
  document.getElementById('res-edo').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-edo').textContent = data.info || '';
  renderTable('table-edo', data.tabla || []);
  renderPlot('plot-edo', data.grafico);
  renderPasos('edo', data.pasos);
});

// ── SISTEMAS ──
document.getElementById('form-sistemas').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-sistemas', null);
  const f = e.target;
  let ci;
  try {
    ci = JSON.parse(f.condiciones_iniciales.value);
  } catch {
    showErr('err-sistemas', 'JSON inválido en condiciones iniciales');
    return;
  }
  const payload = {
    a11: num(f.a11.value),
    a12: num(f.a12.value),
    a21: num(f.a21.value),
    a22: num(f.a22.value),
    t_max: num(f.t_max.value, 10),
    condiciones_iniciales: ci,
  };
  const data = await callAPI('sistemas/analizar', payload);
  if (!data.ok) {
    showErr('err-sistemas', data.error);
    return;
  }
  document.getElementById('res-sistemas').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-sistemas').textContent = data.info || '';
  renderPlot('plot-sistemas', data.grafico);
  renderPasos('sistemas', data.pasos || []);
});

// ── NO LINEALES ──
document.getElementById('form-nl-eq').addEventListener('submit', async (e) => {
  e.preventDefault();
  await postNoLineales('nolineales/equilibrios', collectNL(e.target), 'plot-nolineales');
});
document.getElementById('form-nl-fase').addEventListener('submit', async (e) => {
  e.preventDefault();
  await postNoLineales('nolineales/fase', collectNL(e.target), 'plot-nolineales');
});
document.getElementById('form-nl-lyap').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-nolineales', null);
  const f = e.target;
  const data = await callAPI('nolineales/lyapunov', {
    V: f.V.value,
    fx: f.fx.value,
    gy: f.gy.value,
  });
  if (!data.ok) {
    showErr('err-nolineales', data.error);
    return;
  }
  document.getElementById('res-nolineales').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-nolineales').textContent = data.info || '';
  renderTable('table-nolineales', data.tabla || []);
  renderPasos('nolineales', data.pasos || []);
});

function collectNL(form) {
  return {
    fx: form.fx.value,
    gy: form.gy.value,
    x_min: num(form.x_min.value, -4),
    x_max: num(form.x_max.value, 4),
    y_min: num(form.y_min.value, -4),
    y_max: num(form.y_max.value, 4),
  };
}

async function postNoLineales(path, payload, plotId) {
  showErr('err-nolineales', null);
  const data = await callAPI(path, payload);
  if (!data.ok) {
    showErr('err-nolineales', data.error);
    return;
  }
  document.getElementById('res-nolineales').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-nolineales').textContent = data.info || '';
  renderTable('table-nolineales', data.tabla || []);
  renderPlot(plotId, data.grafico);
  renderPasos('nolineales', data.pasos || []);
}

// ── BIFURCACIONES ──
document.getElementById('form-bif-1d').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-bifurcaciones', null);
  const f = e.target;
  const xr = f.x_rango.value.split(',').map((s) => num(s.trim()));
  const data = await callAPI('bifurcaciones/diagrama1d', {
    funcion: f.funcion.value,
    r_min: num(f.r_min.value),
    r_max: num(f.r_max.value),
    n_r: parseInt(f.n_r.value, 10),
    x_rango: xr.length >= 2 ? xr : [-3, 3],
  });
  if (!data.ok) {
    showErr('err-bifurcaciones', data.error);
    return;
  }
  document.getElementById('res-bifurcaciones').textContent = JSON.stringify(data.resultado);
  document.getElementById('info-bifurcaciones').textContent = data.info || '';
  document.getElementById('wrap-bif-2').style.display = 'none';
  renderPlot('plot-bifurcaciones', data.grafico);
  renderPasos('bifurcaciones', data.pasos || []);
});

document.getElementById('form-lorenz').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-bifurcaciones', null);
  const f = e.target;
  const payload = {
    sigma: num(f.sigma.value),
    rho: num(f.rho.value),
    beta: num(f.beta.value),
    x0: num(f.x0.value),
    y0: num(f.y0.value),
    z0: num(f.z0.value),
    t_max: num(f.t_max.value),
    n_puntos: parseInt(f.n_puntos.value, 10),
  };
  const data = await callAPI('bifurcaciones/lorenz', payload);
  if (!data.ok) {
    showErr('err-bifurcaciones', data.error);
    return;
  }
  document.getElementById('res-bifurcaciones').textContent = JSON.stringify(data.resultado, null, 2);
  document.getElementById('info-bifurcaciones').textContent = data.info || '';
  renderPlot('plot-bifurcaciones', data.grafico);
  const aux = data.resultado && data.resultado.grafico_temporal;
  const w2 = document.getElementById('wrap-bif-2');
  if (aux) {
    w2.style.display = 'flex';
    renderPlot('plot-bifurcaciones-2', aux);
  } else w2.style.display = 'none';
  renderPasos('bifurcaciones', data.pasos || []);
});

document.getElementById('form-ciclo').addEventListener('submit', async (e) => {
  e.preventDefault();
  showErr('err-bifurcaciones', null);
  const f = e.target;
  const data = await callAPI('bifurcaciones/ciclo_limite', {
    fx: f.fx.value,
    gy: f.gy.value,
    r_interno: num(f.r_interno.value),
    r_externo: num(f.r_externo.value),
  });
  if (!data.ok) {
    showErr('err-bifurcaciones', data.error);
    return;
  }
  document.getElementById('info-bifurcaciones').textContent = data.info || '';
  document.getElementById('wrap-bif-2').style.display = 'none';
  renderPlot('plot-bifurcaciones', data.grafico);
  renderPasos('bifurcaciones', data.pasos || []);
});
