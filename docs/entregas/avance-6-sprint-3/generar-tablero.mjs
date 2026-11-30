// Dibuja evidencia/tablero.png con las columnas del Project «Acopio · Product Backlog» filtradas
// al Sprint 3, leídas en el momento con `gh project item-list`. La imagen dice que es una vista
// generada desde la API, no una captura de la pantalla de GitHub.
//
//   node docs/entregas/avance-6-sprint-3/generar-tablero.mjs
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(
  fileURLToPath(new URL('../../../apps/web/package.json', import.meta.url)),
)('playwright');

const SALIDA = fileURLToPath(new URL('evidencia/tablero.png', import.meta.url));
const SPRINT = 'Sprint 3';
const COLUMNAS = ['Product Backlog', 'To Do', 'In Progress', 'Review', 'Done'];

const { items } = JSON.parse(
  execFileSync(
    'gh',
    ['project', 'item-list', '1', '--owner', 'Proyecto-IngSoftware', '--limit', '300', '--format', 'json'],
    { encoding: 'utf8' },
  ),
);
// Solo lo que cae en una columna, así el total del encabezado cuadra con las tarjetas
const delSprint = items.filter((i) => i.sprint === SPRINT && COLUMNAS.includes(i.status));
const hoy = new Date().toISOString().slice(0, 10);

const escapar = (t) => t.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const tarjeta = (i) => {
  const tipo = { PullRequest: `PR #${i.content.number}`, Issue: `Issue #${i.content.number}` }[i.content.type] ?? 'Borrador';
  return `<li><span class="num">${tipo}</span>${escapar(i.title)}</li>`;
};
const columnas = COLUMNAS.map((c) => {
  const suyas = delSprint.filter((i) => i.status === c);
  return `<section><h2>${c} <span>${suyas.length}</span></h2><ul>${suyas.map(tarjeta).join('')}</ul></section>`;
}).join('');

const html = `<!doctype html><html lang="es"><meta charset="utf-8"><style>
body{margin:0;padding:24px;font:14px/1.4 system-ui,sans-serif;background:#f6f8fa;color:#1f2328}
h1{font-size:18px;margin:0 0 4px} p{margin:0 0 16px;color:#59636e}
main{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;align-items:start}
section{background:#fff;border:1px solid #d1d9e0;border-radius:6px;padding:8px}
h2{font-size:14px;margin:4px 4px 8px} h2 span{color:#59636e;font-weight:400}
ul{list-style:none;margin:0;padding:0;display:grid;gap:6px}
li{border:1px solid #d1d9e0;border-radius:6px;padding:8px;background:#fff}
.num{display:block;color:#59636e;font-size:12px}
</style><h1>Acopio · Product Backlog, vista ${SPRINT}</h1>
<p>Generada desde la API de GitHub (gh project item-list) el ${hoy}: ${delSprint.length} elementos con Sprint = «${SPRINT}».</p>
<main>${columnas}</main></html>`;

const navegador = await chromium.launch();
const pagina = await navegador.newPage({ viewport: { width: 1400, height: 400 }, deviceScaleFactor: 2 });
await pagina.setContent(html);
await pagina.screenshot({ path: SALIDA, fullPage: true });
await navegador.close();
console.log(`${SALIDA}: ${delSprint.length} elementos`);
