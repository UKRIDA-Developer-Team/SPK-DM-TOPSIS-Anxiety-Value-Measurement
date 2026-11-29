import { loadPyodide } from '/browser-assets/runtime/pyodide.mjs';

const runtime = new URL('/browser-assets/runtime/', self.location.href);
let sessionPromise;

async function fetchAsset(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error("Berkas analisis tidak tersedia.");
  return response;
}

async function start() {
  const pyodide = await loadPyodide({ indexURL: runtime.href });
  const wheels = await (await fetchAsset(new URL('excel-wheels.json', runtime))).json();
  await pyodide.loadPackage(['pandas', 'xlrd']);
  for (const wheel of wheels) await pyodide.loadPackage(new URL(wheel, runtime).href);
  const bundle = await fetchAsset('/browser-assets/analysis.zip');
  pyodide.unpackArchive(await bundle.arrayBuffer(), 'zip', { extractDir: '/analysis' });
  return pyodide.runPython(`
import sys
sys.path.insert(0, "/analysis")
from web.browser import BrowserSession
BrowserSession()
`);
}

self.addEventListener('message', async ({ data: { id, action, options, content } }) => {
  try {
    sessionPromise ??= start();
    const session = await sessionPromise;
    const decoded = JSON.parse(session.dispatch(action, JSON.stringify(options), content));
    self.postMessage({ id, result: decoded });
  } catch {
    self.postMessage({ id, failure: 'Analisis tidak dapat dijalankan di peramban ini. Coba muat ulang halaman.' });
  }
});
