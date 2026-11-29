let worker;
let nextId = 0;
const pending = new Map();

function disconnect(error) {
  worker?.terminate();
  worker = undefined;
  for (const { reject } of pending.values()) reject(error);
  pending.clear();
}

function connect() {
  const active = new Worker(new URL('./analysis-worker.js', import.meta.url), { type: 'module' });
  worker = active;
  active.addEventListener('message', ({ data: { id, result, failure } }) => {
    const request = pending.get(id);
    if (!request) return;
    pending.delete(id);
    if (failure || result?.error || result?.errors) {
      request.reject(Object.assign(new Error(failure || result?.error || 'Periksa isian Anda.'), { body: result }));
    } else {
      request.resolve(result);
    }
  });
  active.addEventListener('error', () => {
    if (worker === active) disconnect(new Error('Modul analisis tidak dapat dimuat. Coba muat ulang halaman.'));
  });
}

export function analyze(action, options = {}, content) {
  return new Promise((resolve, reject) => {
    if (!worker) connect();
    const id = ++nextId;
    pending.set(id, { resolve, reject });
    try {
      worker.postMessage({ id, action, options, content }, content ? [content.buffer] : []);
    } catch (error) {
      pending.delete(id);
      reject(error);
    }
  });
}

export function endAnalysis() {
  disconnect(new DOMException('Sesi analisis selesai.', 'AbortError'));
}

window.addEventListener('pagehide', endAnalysis);
window.addEventListener('pageshow', (event) => {
  if (event.persisted) location.reload();
});
