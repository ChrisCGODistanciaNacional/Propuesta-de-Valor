# -*- coding: utf-8 -*-
"""Aplica el catálogo de técnicas v3 (sync/tecnicas_v3.py) a index.html y agrega la ventana «🎬 Cómo se usa».
Uso: python3 sync/aplicar_tecnicas_v3.py  (desde la raíz del repo). Idempotente sobre el index.html original."""
import json, re, sys, os
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(__file__))
from tecnicas_v3 import T

P = 'index.html'
h = open(P, encoding='utf-8').read()

def rep(old, new, n=1):
    global h
    c = h.count(old)
    if c != n:
        raise SystemExit(f'esperaba {n} y hay {c}: {old[:90]!r}')
    h = h.replace(old, new)

# 1) datos: db.tecnicas = catálogo v3
m = re.search(r'let db = (\{.*?\});\n', h, flags=re.S)
db = json.loads(m.group(1))
viejos = {t['id'] for t in db['tecnicas']}
nuevos = {t['id'] for t in T}
assert viejos <= nuevos, viejos - nuevos
db['tecnicas'] = T
h = h[:m.start(1)] + json.dumps(db, ensure_ascii=False) + h[m.end(1):]

# 2) versión de datos (aviso «Actualizar ahora» en los navegadores con copia guardada)
nv = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
h, k = re.subn(r'const DATA_VERSION = "[^"]+";', f'const DATA_VERSION = "{nv}";', h, count=1)
assert k == 1

# 3) migración: si la copia guardada no trae el catálogo v3, se reemplaza (se conservan técnicas propias del navegador)
rep("""      try { (freshEmbeddedData.tecnicas || []).forEach(ft => { const t = db.tecnicas.find(x => x.id === ft.id); if (!t) db.tecnicas.push(JSON.parse(JSON.stringify(ft))); else if (!t.etapa && ft.etapa) t.etapa = ft.etapa; }); } catch (e) {}""",
    """      try { (freshEmbeddedData.tecnicas || []).forEach(ft => { const t = db.tecnicas.find(x => x.id === ft.id); if (!t) db.tecnicas.push(JSON.parse(JSON.stringify(ft))); else if (!t.etapa && ft.etapa) t.etapa = ft.etapa; }); } catch (e) {}
      // Migración (06/12/2026): catálogo de técnicas v3 (33 técnicas por paso, con «🎬 Cómo se usa»). Se aplica entero; las técnicas creadas en este navegador se conservan al final.
      try { if ((freshEmbeddedData.tecnicas || []).some(t => t.truco) && !(db.tecnicas || []).some(t => t.truco)) { const ids = new Set(freshEmbeddedData.tecnicas.map(t => t.id)); db.tecnicas = JSON.parse(JSON.stringify(freshEmbeddedData.tecnicas)).concat((db.tecnicas || []).filter(t => !ids.has(t.id))); } } catch (e) {}""")

# 4) mapa de respaldo etapa → técnicas
mapa = {k: [t['id'] for t in T if t['etapa'] == k] for k in ['paso1', 'paso2', 'paso3', 'paso4']}
h, k = re.subn(r'  const STAGE_TECNICAS = \{\n.*?\n  \};', '  const STAGE_TECNICAS = {\n' + ',\n'.join(f"    {kk}: {json.dumps(v)}".replace('"', "'") for kk, v in mapa.items()) + '\n  };', h, count=1, flags=re.S)
assert k == 1

# 5) práctica: respuestas modelo alineadas a «todo en la misma llamada» (sin «te llamo luego / mañana»)
rep("""['«Estoy ocupado, llámame luego.»','«Te entiendo, [nombre]. Te tomo solo dos minutos para dejarte separado el beneficio; si prefieres, dime a qué hora te llamo y lo cerramos ahí. ¿Qué te acomoda más?»','tec_12'],""",
    """['«Estoy ocupado, llámame luego.»','«Te entiendo, [nombre], por eso te lo digo en un minuto: hoy puedes separar tu vacante con descuento y entrar al Ciclo Nexus. ¿Hoy a qué te dedicas?»','tec_18'],""")
rep("""['«No me acuerdo de haberme registrado.»','«Claro, te cuento: te habla [tu nombre] de la Universidad Continental. Dejaste tus datos para [carrera] a distancia. ¿Sigues pensando estudiar este año?»','tec_05'],""",
    """['«No me acuerdo de haberme registrado.»','«Sí, justo por eso te llamo: dejaste tus datos en la página de la Universidad Continental para [carrera] a distancia. Soy [tu nombre], tu asesora. ¿Sigues pensando estudiar este año?»','tec_20'],""")
rep("""['«Tengo que consultarlo con mi esposa.»','«Me parece bien. ¿Te llamo mañana para conocer si podemos empezar tu proceso de admisión? ¿Te parece? Si deciden antes, avísame y estaré muy atento. ¿Quedamos para mañana?»','tec_16'],""",
    """['«Tengo que consultarlo con mi esposa.»','«Me parece muy bien que lo decidan juntos. ¿Está por ahí? Ponla en altavoz dos minutos y le cuento el beneficio de hoy, así no se lo explicas de segunda mano.»','tec_14'],""")
rep("""['«Quiero estudiar, pero trabajo todo el día.»','«Trabajas todo el día y quieres estudiar sin dejar tu trabajo, ¿cierto? ¿En qué momento avanzarías más cómodo: en las noches o el fin de semana?»','tec_09'],""",
    """['«Quiero estudiar, pero trabajo todo el día.»','«Trabajas todo el día y quieres estudiar sin dejar tu trabajo, ¿cierto? ¿En qué momento avanzarías más cómodo: en las noches o el fin de semana?»','tec_09'],
      ['«Me interesa, pero no sé si es el momento.»','«Te entiendo. Del 1 al 10, ¿qué tan decidido estás a empezar en marzo? … ¿Y qué falta para que sea un 10?»','tec_25'],""")
rep("""['«Lo voy a pensar.»','«Claro, es una decisión importante. Aparte de eso, ¿qué es lo único que te impediría empezar hoy?»','tec_14'],""",
    """['«Lo voy a pensar.»','«Claro, es una decisión importante. Aparte de pensarlo, ¿qué es lo único que te impediría rendir tu evaluación mañana?»','tec_14'],""")

# 6) columna «Técnicas» de la guía: botones que abren la ventana (en vez de desplegar)
rep("""    const tecHTML = tecs.map(t => { const ej = (Array.isArray(t.ejemplos) ? t.ejemplos : []).filter(Boolean); const dom = typeof isTecnicaUnlocked === 'function' && isTecnicaUnlocked(t.id);
        return `<details class="pvt-acc pvt-tq${dom ? ' dom' : ''}"><summary><span class="at">${pvtE(t.titulo)}</span>${dom ? '<span class="dm">✓</span>' : ''}</summary><div class="pvt-tb"><p>${pvtE(t.explicacion !== undefined ? t.explicacion : (t.descripcion || ''))}</p>${ej.map(x => `<div class="ej">${pvtE(x)}</div>`).join('')}</div></details>`; }).join('') || '<p class="pvt-hint">Aún no hay técnicas en este paso.</p>';""",
    """    const tecHTML = tecs.map((t, n) => { const dom = typeof isTecnicaUnlocked === 'function' && isTecnicaUnlocked(t.id); const fr = t.truco && t.truco.frase;
        return `<button type="button" class="tq-btn${dom ? ' dom' : ''}" onclick="abrirTecnica('${t.id}')"><span class="tq-n">${n + 1}</span><span class="tq-t"><b>${pvtE(t.titulo)}</b>${fr ? `<small>«${pvtE(fr)}»</small>` : ''}</span>${dom ? '<span class="dm">✓</span>' : ''}<span class="tq-go" aria-hidden="true">🎬</span></button>`; }).join('') || '<p class="pvt-hint">Aún no hay técnicas en este paso.</p>';""")
rep("""<div class="pvt-chd"><span>🏆</span><div><b>Técnicas · ${tecs.length}</b><small>Cómo lograrlo · toca para leer</small></div></div>""",
    """<div class="pvt-chd"><span>🏆</span><div><b>Técnicas · ${tecs.length}</b><small>Cómo lograrlo · toca una y mira cómo se usa</small></div></div>""")
rep("""<div class="pvt-mt">Técnica: <b>${pvtE(tc.titulo)}</b></div>""",
    """<div class="pvt-mt">Técnica: <button type="button" class="tq-link" onclick="abrirTecnica('${tc.id}')">${pvtE(tc.titulo)} 🎬</button></div>""")

# 7) tarjetas de «Todas las técnicas»: «cuándo» + botón «🎬 Cómo se usa»
rep("""          ${isReco ? '<div class="tecnica-reco">★ Para tu foco de hoy</div>' : ''}
          <div class="tecnica-section">
            <div class="tecnica-section-label">De qué trata</div>""",
    """          ${isReco ? '<div class="tecnica-reco">★ Para tu foco de hoy</div>' : ''}
          ${t.cuando ? `<div class="tq-cuando"><b>Cuándo:</b> ${escapeHtmlPreserveNL(t.cuando)}</div>` : ''}
          <button type="button" class="tq-como no-img" onclick="abrirTecnica('${t.id}')">🎬 Cómo se usa <small>ejemplo, frase y tono</small></button>
          <div class="tecnica-section">
            <div class="tecnica-section-label">De qué trata</div>""")

# 8) ventana
rep("""<footer class="app-footer">Herramienta desarrollada por Christopher Huamán · CGO Distancia 2025</footer>""",
    """<div id="tecModal" class="modal-backdrop" onclick="if (event.target === this) cerrarTecnica()" role="dialog" aria-modal="true" aria-labelledby="tecTitle">
  <div class="modal tq-modal">
    <div class="modal-head"><h2 id="tecTitle">🎬 Cómo se usa</h2><button class="modal-close" onclick="cerrarTecnica()" aria-label="Cerrar">✕</button></div>
    <div id="tecBody" class="modal-body"></div>
  </div>
</div>

<footer class="app-footer">Herramienta desarrollada por Christopher Huamán · CGO Distancia 2025</footer>""")

JS = r"""
  // ===================== 🎬 CÓMO SE USA (06/12/2026) =====================
  // Ventana por técnica: cuándo usarla, el truco (frase · tono · forma), la llamada de ejemplo con la frase clave
  // resaltada, la señal de que funcionó, qué evitar y más ejemplos. Se navega ◀ ▶ dentro del mismo paso.
  let tecAbierta = null;
  function tqMarca(s) { return pvtE(s).replace(/\*([^*]+)\*/g, '<mark class="tq-k">$1</mark>'); }
  function abrirTecnica(id) {
    const t = (db.tecnicas || []).find(x => x.id === id); if (!t) return;
    tecAbierta = id;
    const k = etapaDeTecnica(t), lista = (db.tecnicas || []).filter(x => etapaDeTecnica(x) === k), i = lista.findIndex(x => x.id === id);
    const prev = lista[i - 1], next = lista[i + 1], nro = STAGE_KEYS.indexOf(k) + 1;
    const tr = t.truco || {}, dlg = Array.isArray(t.dialogo) ? t.dialogo : [], ej = (Array.isArray(t.ejemplos) ? t.ejemplos : []).filter(Boolean);
    const yo = getSelectedAdvisor() ? primerNombre(getSelectedAdvisor()) : 'Asesor/a';
    const dom = typeof isTecnicaUnlocked === 'function' && isTecnicaUnlocked(t.id);
    const chat = dlg.length ? `<div class="chat tq-chat" role="list">${dlg.map(x => { const cli = x.quien === 'cliente'; return `<div class="msg ${cli ? 'cliente' : 'asesor'}" role="listitem"><span class="msg-who">${cli ? 'Cliente' : pvtE(yo)}</span><span class="msg-text">${tqMarca(x.texto)}</span></div>`; }).join('')}</div><p class="tq-ley"><mark class="tq-k">Resaltado</mark> = donde está el truco</p>` : '';
    document.getElementById('tecTitle').textContent = '🎬 Cómo se usa';
    document.getElementById('tecBody').innerHTML = `
      <section class="tq-box" data-capturable>
        <div class="img-head"><span class="img-head-brand"><span class="brand-mark"></span>Propuesta de Valor · CGO Distancia</span><span class="img-head-who"></span><span class="img-head-title"></span></div>
        <div class="tq-top">
          <span class="tq-paso">Paso ${nro} · ${pvtE(STAGE_LABELS[k] || '')}</span>${dom ? '<span class="tq-dom">🏆 Dominada</span>' : ''}
          <button class="btn-img no-img" onclick="copiarImagen(this, ${JSON.stringify(String(t.titulo)).replace(/"/g, '&quot;')})">📷 Imagen</button>
        </div>
        <h3 class="tq-h">${pvtE(t.titulo)}</h3>
        <p class="tq-exp">${pvtE(t.explicacion !== undefined ? t.explicacion : (t.descripcion || ''))}</p>
        ${t.cuando ? `<div class="tq-when"><span>⏱️</span><div><b>Cuándo usarla</b>${pvtE(t.cuando)}</div></div>` : ''}
        ${tr.frase || tr.tono || tr.forma ? `<div class="tq-truco">
          ${tr.frase ? `<div class="tq-c fr"><span class="tq-ci">💬</span><b>La frase</b><q>${pvtE(tr.frase)}</q></div>` : ''}
          ${tr.tono ? `<div class="tq-c"><span class="tq-ci">🎙️</span><b>El tono</b><p>${pvtE(tr.tono)}</p></div>` : ''}
          ${tr.forma ? `<div class="tq-c"><span class="tq-ci">🧩</span><b>La forma</b><p>${pvtE(tr.forma)}</p></div>` : ''}
        </div>` : ''}
        ${chat ? `<div class="tq-sec">📞 Así suena en la llamada</div>${chat}` : ''}
        ${(t.senal || (t.errores || []).length) ? `<div class="tq-two">
          ${t.senal ? `<div class="tq-ok"><b>✅ Funcionó si…</b><p>${pvtE(t.senal)}</p></div>` : ''}
          ${(t.errores || []).length ? `<div class="tq-no"><b>🚫 Evita</b><ul>${t.errores.map(e => `<li>${pvtE(e)}</li>`).join('')}</ul></div>` : ''}
        </div>` : ''}
        ${ej.length ? `<details class="tq-mas no-img"><summary>💡 Más ejemplos · ${ej.length}</summary><ul>${ej.map(e => `<li>${pvtE(e)}</li>`).join('')}</ul></details>` : ''}
      </section>
      <div class="tq-nav">
        <button ${prev ? `onclick="abrirTecnica('${prev.id}')"` : 'disabled'}>◀ ${prev ? pvtE(prev.titulo) : ''}</button>
        <span>${i + 1} de ${lista.length}</span>
        <button ${next ? `onclick="abrirTecnica('${next.id}')"` : 'disabled'}>${next ? pvtE(next.titulo) : ''} ▶</button>
      </div>`;
    const modal = document.getElementById('tecModal'); modal.classList.add('open'); document.body.classList.add('modal-open');
    const box = modal.querySelector('.modal'); if (box) box.scrollTop = 0;
  }
  function cerrarTecnica() {
    const modal = document.getElementById('tecModal'); if (!modal || !modal.classList.contains('open')) return;
    modal.classList.remove('open'); tecAbierta = null;
    if (!document.querySelector('.modal-backdrop.open')) document.body.classList.remove('modal-open');
  }
  document.addEventListener('keydown', function (e) {
    if (!tecAbierta) return;
    if (e.key === 'Escape') cerrarTecnica();
    else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const b = document.querySelectorAll('#tecModal .tq-nav button')[e.key === 'ArrowRight' ? 1 : 0]; if (b && !b.disabled) b.click(); }
  });
"""
rep("""  function renderTecnicas() {
    try { renderGuiaVenta(); }""", JS + """  function renderTecnicas() {
    try { renderGuiaVenta(); }""")

CSS = """
  /* ===================== 🎬 CÓMO SE USA (06/12/2026) ===================== */
  .tq-btn { display: flex; align-items: center; gap: 10px; width: 100%; text-align: left; background: #fff; border: 1px solid var(--line); border-left: 4px solid var(--gold); border-radius: 12px; padding: 10px 12px; margin-bottom: 8px; font: inherit; color: var(--ink); cursor: pointer; transition: box-shadow .15s, transform .15s; }
  .tq-btn:hover { box-shadow: 0 6px 16px rgba(14,34,64,.12); transform: translateY(-1px); }
  .tq-btn.dom { background: var(--gold-soft); }
  .tq-btn .tq-n { flex: 0 0 22px; height: 22px; border-radius: 50%; background: var(--navy); color: var(--gold); font-size: 11.5px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; }
  .tq-btn .tq-t { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
  .tq-btn .tq-t b { font-size: 13.5px; font-weight: 600; line-height: 1.3; }
  .tq-btn .tq-t small { font-size: 12px; color: var(--muted); font-style: italic; line-height: 1.35; }
  .tq-btn .dm { font-size: 11px; color: var(--gold-deep); font-weight: 600; background: #fff; border-radius: 999px; padding: 1px 8px; }
  .tq-btn .tq-go { font-size: 16px; }
  .tq-link { background: none; border: 0; padding: 0; font: inherit; font-weight: 600; color: var(--navy); text-decoration: underline dotted; cursor: pointer; }
  .tq-cuando { font-size: 12.5px; color: var(--ink-2, var(--muted)); background: var(--paper); border-radius: 8px; padding: 6px 10px; line-height: 1.45; }
  .tq-cuando b { color: var(--navy); font-weight: 600; }
  .tq-como { display: flex; align-items: center; justify-content: center; gap: 8px; width: 100%; border: 0; border-radius: 999px; background: var(--navy); color: #fff; font: inherit; font-size: 13.5px; font-weight: 600; padding: 9px 14px; cursor: pointer; }
  .tq-como small { color: var(--gold); font-weight: 500; font-size: 11.5px; }
  .tq-como:hover { background: var(--navy-soft); }
  .tq-modal { max-width: 760px; }
  .tq-box { background: #fff; border-radius: 14px; padding: 16px 18px 18px; display: flex; flex-direction: column; gap: 12px; }
  .tq-top { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .tq-top .btn-img { margin-left: auto; }
  .tq-paso { background: var(--navy); color: var(--gold); border-radius: 999px; padding: 3px 12px; font-size: 12px; font-weight: 600; }
  .tq-dom { background: var(--gold-soft); color: var(--gold-deep); border-radius: 999px; padding: 3px 10px; font-size: 12px; font-weight: 600; }
  .tq-h { margin: 0; font-size: 21px; color: var(--navy); line-height: 1.25; }
  .tq-exp { margin: 0; font-size: 14px; line-height: 1.55; color: var(--ink); }
  .tq-when { display: flex; gap: 10px; align-items: flex-start; background: var(--paper); border-radius: 10px; padding: 10px 12px; font-size: 13.5px; line-height: 1.45; }
  .tq-when span { font-size: 18px; }
  .tq-when b { display: block; font-size: 11.5px; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); margin-bottom: 2px; }
  .tq-truco { display: grid; grid-template-columns: 1.2fr 1fr 1fr; gap: 10px; }
  .tq-c { border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; display: flex; flex-direction: column; gap: 4px; background: #FAFBFD; }
  .tq-c b { font-size: 11.5px; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }
  .tq-c p { margin: 0; font-size: 13px; line-height: 1.45; color: var(--ink); }
  .tq-ci { font-size: 20px; line-height: 1; }
  .tq-c.fr { background: var(--navy); border-color: var(--navy); }
  .tq-c.fr b { color: var(--gold); }
  .tq-c.fr q { color: #fff; font-size: 15px; font-weight: 600; line-height: 1.4; quotes: '«' '»'; }
  .tq-sec { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--navy); margin-top: 4px; }
  .tq-chat { margin: 0; }
  mark.tq-k { background: linear-gradient(transparent 55%, rgba(232,184,74,.75) 55%); color: inherit; font-weight: 600; padding: 0 1px; border-radius: 2px; }
  .tq-ley { margin: -4px 0 0; font-size: 11.5px; color: var(--muted); text-align: right; }
  .tq-two { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .tq-ok, .tq-no { border-radius: 12px; padding: 10px 12px; font-size: 13px; line-height: 1.45; }
  .tq-ok { background: var(--good-bg); border-left: 4px solid var(--good); }
  .tq-no { background: var(--bad-bg); border-left: 4px solid var(--bad); }
  .tq-ok b, .tq-no b { display: block; margin-bottom: 4px; font-size: 13px; }
  .tq-ok p { margin: 0; }
  .tq-no ul, .tq-mas ul { margin: 0; padding-left: 18px; display: grid; gap: 4px; }
  .tq-mas { border: 1px solid var(--line); border-radius: 12px; padding: 8px 12px; font-size: 13px; line-height: 1.45; }
  .tq-mas summary { cursor: pointer; font-weight: 600; color: var(--navy); }
  .tq-mas ul { margin-top: 8px; }
  .tq-nav { display: flex; align-items: center; gap: 8px; }
  .tq-nav span { font-size: 12px; color: var(--muted); white-space: nowrap; }
  .tq-nav button { flex: 1; min-width: 0; background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 9px 10px; font: inherit; font-size: 12.5px; color: var(--navy); cursor: pointer; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .tq-nav button:last-child { text-align: right; }
  .tq-nav button:disabled { opacity: .35; cursor: default; }
  .capturing.tq-box { padding: 18px 20px 20px; }
  @media (max-width: 640px) {
    .tq-truco, .tq-two { grid-template-columns: 1fr; }
    .tq-h { font-size: 18px; }
    .tq-box { padding: 12px; }
    .tq-nav button { font-size: 11.5px; }
  }
"""
rep("""  /* ===================== PROCESO Y TÉCNICA VENTA v2 ===================== */""", CSS + """  /* ===================== PROCESO Y TÉCNICA VENTA v2 ===================== */""")

# texto del contador de técnicas (si el HTML trae un 15 fijo)
h = h.replace('🏆 0 de 15 técnicas dominadas', f'🏆 0 de {len(T)} técnicas dominadas')

open(P, 'w', encoding='utf-8').write(h)
print('ok · técnicas:', len(T), '· DATA_VERSION', nv)
