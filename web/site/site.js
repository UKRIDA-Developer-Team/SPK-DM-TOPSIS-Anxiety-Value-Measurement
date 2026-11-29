import { analyze, endAnalysis } from './analysis-client.js';

const root = document.querySelector('[data-skr]');
if (root) init(root);

async function init(root) {
  const form = root.querySelector('[data-skr-form]');
  const fields = root.querySelector('[data-skr-fields]');
  const result = root.querySelector('[data-skr-result]');
  const status = root.querySelector('[data-skr-status]');
  const btnBack = root.querySelector('[data-skr-back]');
  const btnNext = root.querySelector('[data-skr-next]');
  const btnSubmit = root.querySelector('[data-skr-submit]');
  const btnClear = root.querySelector('[data-skr-clear]');
  const stepList = [...document.querySelectorAll('[data-skr-steps] li')];
  const base = new URL('.', document.baseURI);

  let steps;
  try {
    const r = await fetch(new URL('api/skrining/pertanyaan', base));
    steps = (await r.json()).steps;
  } catch {
    status.textContent = 'Pertanyaan tidak dapat dimuat. Muat ulang halaman ini.';
    return;
  }

  fields.innerHTML = steps.map((s, i) => `
    <fieldset class="skr-step" data-step="${s.key}" ${i ? 'hidden' : ''}>
      <legend class="t-label muted">Langkah ${i + 1} dari ${steps.length} · ${esc(s.title)}</legend>
      ${s.questions.map(question).join('')}
    </fieldset>`).join('');
  let at = 0;
  let attempt = 0;
  show(0);

  btnClear.addEventListener('click', clear);
  window.addEventListener('pagehide', clear);
  btnNext.addEventListener('click', () => { if (check(at)) show(at + 1); });
  btnBack.addEventListener('click', () => show(at - 1));
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!check(at)) return;
    const body = {};
    for (const s of steps) for (const q of s.questions) body[q.key] = value(q);
    const request = ++attempt;
    const timer = setTimeout(() => {
      if (request === attempt) status.textContent = 'Menghitung di peramban…';
    }, 300);
    btnSubmit.disabled = true;
    try {
      const d = await analyze('screen', { answers: body });
      if (request !== attempt) return;
      status.textContent = '';
      render(d);
    } catch (err) {
      if (request === attempt && err.name !== 'AbortError') {
        const error = Object.values(err.body?.errors || {})[0] || err.message;
        status.textContent = `Skrining gagal: ${error}`;
      }
    } finally {
      clearTimeout(timer);
      if (request === attempt) btnSubmit.disabled = false;
    }
  });

  function show(i) {
    at = Math.max(0, Math.min(steps.length - 1, i));
    form.querySelectorAll('.skr-step').forEach((f, k) => { f.hidden = k !== at; });
    stepList.forEach((li, k) => { li.classList.toggle('is-on', k === at); li.classList.toggle('is-done', k < at); });
    btnBack.hidden = at === 0;
    const last = at === steps.length - 1;
    btnNext.hidden = last;
    btnSubmit.hidden = !last;
    if (!last) btnNext.textContent = `Lanjut ke langkah ${at + 2}`;
    status.textContent = '';
  }

  function value(q) {
    if (q.kind === 'number') return form.querySelector(`#q-${q.key}`).value.trim();
    const on = form.querySelector(`input[name="${q.key}"]:checked`);
    return on ? on.value : '';
  }

  function check(i) {
    const bad = [];
    for (const q of steps[i].questions) {
      const v = value(q);
      let ok = v !== '';
      if (ok && q.kind === 'number') {
        const n = Number(v.replace(',', '.'));
        ok = Number.isFinite(n) && n >= q.low && n <= q.high;
      }
      const err = form.querySelector(`#q-${q.key}-err`);
      const host = q.kind === 'number' ? form.querySelector(`#q-${q.key}`) : form.querySelector(`#q-${q.key}-set`);
      err.hidden = ok;
      if (ok) host.removeAttribute('aria-invalid'); else { host.setAttribute('aria-invalid', 'true'); bad.push(host); }
    }
    if (bad.length) {
      status.textContent = bad.length === 1 ? 'Satu jawaban perlu diisi.' : `${bad.length} jawaban perlu diisi.`;
      (bad[0].querySelector('input') || bad[0]).focus();
      return false;
    }
    status.textContent = '';
    return true;
  }

  function render(d) {
    const code = form.querySelector('#q-kode').value.trim();
    const levelName = { tinggi: 'Prioritas tinggi', sedang: 'Prioritas sedang', rendah: 'Prioritas rendah' }[d.level];
    const pct = Math.round(d.compare.below * 100);
    result.innerHTML = `
      <p class="t-label muted">Hasil skrining${code ? ` · Siswa ${esc(code)}` : ''}</p>
      <h3 id="skr-res-h" class="res-level" data-level="${d.level}">${levelName}</h3>
      <p class="res-meta">Skor ${fmt(d.score, 1)} dari 100, lebih tinggi dari ${pct}% data pembanding. Perkiraan kecemasan ${fmt(d.anxiety, 1)} dari 10.</p>
      ${d.factors.length ? `<div class="stack-3"><p class="t-label muted">Faktor utama</p><ul class="res-list">${d.factors.map(f => `<li><b>${esc(f.label)}</b><span>${esc(f.detail)} · ${esc(f.compare)}</span></li>`).join('')}</ul></div>` : ''}
      <div class="stack-3"><p class="t-label muted">Saran</p><ul class="res-list">${d.actions.map(a => `<li class="${a.key === 'referral' ? 'is-ref' : ''}"><b>${esc(a.title)}</b><span>${esc(a.text)}</span></li>`).join('')}</ul></div>
      <p class="res-note">Alat bantu skrining, bukan diagnosis. Keputusan tetap pada guru BK.</p>
      <div class="btn-row" data-skr-actions><button class="btn btn--secondary" type="button" data-skr-print>Cetak hasil</button><button class="btn btn--secondary" type="button" data-skr-again>Skrining siswa berikutnya</button></div>`;
    form.hidden = true;
    result.hidden = false;
    result.focus();
    stepList.forEach(li => { li.classList.remove('is-on'); li.classList.add('is-done'); });
    result.querySelector('[data-skr-print]').addEventListener('click', () => window.print());
    result.querySelector('[data-skr-again]').addEventListener('click', () => {
      clear();
      form.querySelector('#q-kode').focus();
    });
  }

  function clear() {
    attempt++;
    endAnalysis();
    form.reset();
    form.querySelectorAll('[aria-invalid]').forEach(el => el.removeAttribute('aria-invalid'));
    form.querySelectorAll('.field__error').forEach(el => { el.hidden = true; });
    btnSubmit.disabled = false;
    result.hidden = true;
    result.replaceChildren();
    form.hidden = false;
    show(0);
  }
}

function question(q) {
  const err = `<p class="field__error" id="q-${q.key}-err" hidden>${esc(q.error)}</p>`;
  if (q.kind === 'number') {
    return `<div class="field"><label for="q-${q.key}">${esc(q.label)}${q.unit ? ` <span class="field__unit">(${esc(q.unit)})</span>` : ''}</label>
      <input id="q-${q.key}" name="${q.key}" type="text" inputmode="decimal" autocomplete="off" required aria-describedby="q-${q.key}-err">${err}</div>`;
  }
  return `<fieldset class="choice field" id="q-${q.key}-set" aria-describedby="q-${q.key}-err"><legend>${esc(q.label)}</legend>
    <div class="choice__opts">${q.options.map((o, i) => `<label><input type="radio" name="${q.key}" value="${i + 1}" required>${esc(o)}</label>`).join('')}</div>${err}</fieldset>`;
}

function fmt(x, d) { return Number(x).toFixed(d).replace('.', ','); }
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]); }
