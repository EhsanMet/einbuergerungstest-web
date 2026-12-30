(() => {
const KEY = 'einbuergerungstest_sa_v1';
const $ = id => document.getElementById(id);
let Q = [];
let state = JSON.parse(localStorage.getItem(KEY) || '{}');
state.answers ||= {}; state.marked ||= []; state.last ||= null;
const DEFAULT_READ = Array.from({ length: 50 }, (_, i) => i + 1);
state.read ||= DEFAULT_READ.slice();
const save = () => localStorage.setItem(KEY, JSON.stringify(state));

let queue = [], idx = 0;

const status = q => {
  const a = state.answers[q.id];
  return a === undefined ? 'unanswered' : (a === q.correctIndex ? 'ok' : 'wrong');
};
const matches = (q, f) => f === 'all' || q.category === f ||
  (f === 'marked' && state.marked.includes(q.id)) ||
  (f === 'read' && state.read.includes(q.id)) ||
  (f === 'unread' && !state.read.includes(q.id)) ||
  (f === 'wrong' && status(q) === 'wrong') ||
  (f === 'unanswered' && status(q) === 'unanswered');

function stats() {
  const ans = Q.filter(q => state.answers[q.id] !== undefined);
  const ok = ans.filter(q => status(q) === 'ok').length;
  $('stats').innerHTML = `<span>Beantwortet: ${ans.length}/${Q.length}</span><span>Richtig: ${ok}</span>` +
    `<span>Falsch: ${ans.length - ok}</span><span>★ Markiert: ${state.marked.length}</span><span>✓ Gelesen: ${state.read.length}</span>`;
}

function buildQueue(keepId) {
  queue = Q.filter(q => matches(q, $('filter').value));
  if ($('shuffle').checked) queue.sort(() => Math.random() - .5);
  idx = Math.max(0, queue.findIndex(q => q.id === keepId));
  render();
}

function render() {
  stats();
  const has = queue.length > 0;
  $('card').hidden = !has; $('empty').hidden = has;
  if (!has) return;
  const q = queue[idx];
  state.last = q.id; save();
  $('label').textContent = q.label;
  $('pos').textContent = `${idx + 1} / ${queue.length}`;
  const m = state.marked.includes(q.id);
  $('mark').textContent = m ? '★ Markiert' : '☆ Markieren';
  $('mark').setAttribute('aria-pressed', m);
  const r = state.read.includes(q.id);
  $('read').textContent = r ? '✓ Gelesen' : '○ Als gelesen markieren';
  $('read').setAttribute('aria-pressed', r);
  $('qimg').hidden = !q.questionImage;
  if (q.questionImage) { $('qimg').src = q.questionImage; $('qimg').alt = q.questionText || q.label; }
  $('qtext').hidden = !!q.questionImage;
  $('qtext').textContent = q.questionImage ? '' : q.questionText;
  const sel = state.answers[q.id];
  $('answers').innerHTML = '';
  q.options.forEach((o, i) => {
    const li = document.createElement('li'), b = document.createElement('button');
    b.innerHTML = `<span class="k">${'ABCD'[i]}</span>` + (o.img ? `<img src="${o.img}" alt="">` : '') + `<span></span>`;
    b.lastChild.textContent = o.text;
    if (sel !== undefined) {
      b.disabled = true;
      if (i === q.correctIndex) { b.classList.add('correct'); b.insertAdjacentHTML('beforeend', '<span class="ans-mark" aria-hidden="true">✓</span>'); }
      else if (i === sel) { b.classList.add('wrong'); b.insertAdjacentHTML('beforeend', '<span class="ans-mark" aria-hidden="true">✗</span>'); }
    } else b.onclick = () => answer(q, i);
    li.appendChild(b); $('answers').appendChild(li);
  });
  $('prev').disabled = idx === 0; $('next').disabled = idx >= queue.length - 1;
}

function answer(q, i) {
  state.answers[q.id] = i;
  if (!state.read.includes(q.id)) state.read.push(q.id);
  save(); render();
}
function toggleRead(id) {
  const k = state.read.indexOf(id);
  k < 0 ? state.read.push(id) : state.read.splice(k, 1);
  save(); stats();
}
function toggleMark(id) {
  const k = state.marked.indexOf(id);
  k < 0 ? state.marked.push(id) : state.marked.splice(k, 1);
  save(); stats();
}

function renderList() {
  const t = $('search').value.trim().toLowerCase(), f = $('bfilter').value;
  const res = Q.filter(q => matches(q, f) && (!t || String(q.id) === t ||
    (q.questionText + ' ' + q.options.map(o => o.text).join(' ') + ' ' + q.label).toLowerCase().includes(t)));
  $('count').textContent = `${res.length} Treffer`;
  $('list').innerHTML = '';
  res.forEach(q => {
    const li = document.createElement('li'), s = status(q);
    li.innerHTML = `<span class="n">${q.label}</span><span class="t"></span>` +
      (state.read.includes(q.id) ? '<span class="s rd">gelesen</span>' : '') +
      (s !== 'unanswered' ? `<span class="s ${s === 'ok' ? 'ok' : 'bad'}">${s === 'ok' ? 'richtig' : 'falsch'}</span>` : '') +
      `<button class="st ${state.marked.includes(q.id) ? 'on' : ''}" title="Markieren">★</button>`;
    li.querySelector('.t').textContent = q.questionText || q.options.map(o => o.text).join(' · ');
    li.querySelector('.st').onclick = e => { e.stopPropagation(); toggleMark(q.id); e.target.classList.toggle('on'); };
    li.tabIndex = 0;
    li.setAttribute('role', 'button');
    li.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openQuestion(q.id); } };
    li.onclick = () => { openQuestion(q.id); };
    $('list').appendChild(li);
  });
}

function openQuestion(id) {
  $('filter').value = 'all'; $('shuffle').checked = false;
  show('practice'); buildQueue(id);
}

function show(v) {
  document.querySelectorAll('.view').forEach(s => s.hidden = s.id !== v);
  document.querySelectorAll('.tab').forEach(t => {
    const active = t.dataset.view === v;
    t.classList.toggle('active', active);
    t.setAttribute('aria-selected', active);
  });
  if (v === 'browse') renderList();
}

document.querySelectorAll('.tab').forEach(t => t.onclick = () => show(t.dataset.view));
$('filter').onchange = () => buildQueue();
$('shuffle').onchange = () => buildQueue(state.last);
$('prev').onclick = () => { if (idx > 0) { idx--; render(); } };
$('next').onclick = () => { if (idx < queue.length - 1) { idx++; render(); } };
$('mark').onclick = () => { toggleMark(queue[idx].id); render(); };
$('read').onclick = () => { toggleRead(queue[idx].id); render(); };
$('reset').onclick = () => {
  if (confirm('Gesamten Fortschritt und alle Markierungen löschen?')) {
    state = { answers: {}, marked: [], read: DEFAULT_READ.slice(), last: null }; save(); buildQueue();
  }
};
function downloadProgress() {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' }));
  a.download = 'einbuergerungstest-fortschritt.json';
  a.click();
  URL.revokeObjectURL(a.href);
}
$('export').onclick = async () => {
  const file = new File([JSON.stringify(state, null, 2)], 'einbuergerungstest-fortschritt.json', { type: 'application/json' });
  if (navigator.canShare && navigator.canShare({ files: [file] })) {
    try {
      await navigator.share({ files: [file], title: 'Einbürgerungstest Fortschritt' });
    } catch (err) {
      if (err.name !== 'AbortError') downloadProgress();
    }
  } else {
    downloadProgress();
  }
};
$('importBtn').onclick = () => $('importFile').click();
$('importFile').onchange = e => {
  const f = e.target.files[0];
  if (!f) return;
  f.text().then(txt => {
    const d = JSON.parse(txt);
    if (!d || typeof d !== 'object') throw new Error();
    state = {
      answers: d.answers && typeof d.answers === 'object' ? d.answers : {},
      marked: Array.isArray(d.marked) ? d.marked : [],
      read: Array.isArray(d.read) ? d.read : DEFAULT_READ.slice(),
      last: d.last ?? null
    };
    save(); buildQueue(state.last);
    alert('Fortschritt erfolgreich geladen.');
  }).catch(() => alert('Ungültige Fortschrittsdatei.'))
    .finally(() => { e.target.value = ''; });
};
$('search').oninput = renderList; $('bfilter').onchange = renderList;
document.addEventListener('keydown', e => {
  if (e.target.matches('input,select') || $('practice').hidden || !queue.length) return;
  const q = queue[idx];
  if (e.key >= '1' && e.key <= '4' && state.answers[q.id] === undefined && q.options[e.key - 1]) answer(q, e.key - 1);
  else if (e.key === 'ArrowLeft') $('prev').click();
  else if (e.key === 'ArrowRight') $('next').click();
  else if (e.key.toLowerCase() === 'm') $('mark').click();
  else if (e.key.toLowerCase() === 'g') $('read').click();
});

fetch('data/questions.json').then(r => r.json()).then(d => {
  Q = d; buildQueue(state.last);
}).catch(() => { document.querySelector('main').innerHTML = '<p>Fragen konnten nicht geladen werden (bitte über http(s) öffnen, z. B. GitHub Pages).</p>'; });
})();
