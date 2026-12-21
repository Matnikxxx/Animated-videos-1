// Render a scene page frame by frame with headless Chromium (CPU WebGL via SwiftShader).
// usage: node tools/render.mjs <page path under repo> <outdir> <fps> <from> <to> [width height]
// The page must set window.ready = true and expose window.renderAt(seconds).
// Serves the repo at / and the scratch asset folder (ASSETS env) at /assets/.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
const { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright');
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const [page_, outdir, fps, from, to, W = 1080, H = 1920] = process.argv.slice(2);
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const ASSETS = process.env.ASSETS || '/tmp/claude-0/s/184413811886/scratchpad/assets';
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.hdr': 'application/octet-stream' };

const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const base = u.startsWith('/assets/') ? ASSETS : ROOT;
  const file = path.join(base, u.startsWith('/assets/') ? u.slice(8) : u);
  if (!file.startsWith(base) || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
}).listen(0);
const port = server.address().port;

fs.mkdirSync(outdir, { recursive: true });
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
page.on('console', m => console.log('[page]', m.text()));
page.on('pageerror', e => { console.error('[page error]', e.message); process.exit(1); });
await page.goto(`http://localhost:${port}/${page_}`);
await page.waitForFunction('window.ready === true', null, { timeout: 300000 });
const t0 = Date.now();
for (let f = +from; f < +to; f++) {
  const out = path.join(outdir, `f${String(f).padStart(5, '0')}.jpg`);
  if (fs.existsSync(out)) continue; // resumable
  await page.evaluate(t => window.renderAt(t), f / +fps);
  await page.screenshot({ path: out + '.tmp.jpg', type: 'jpeg', quality: 93 });
  fs.renameSync(out + '.tmp.jpg', out);
  if (f % 30 === 0) console.log(`frame ${f} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
await browser.close();
server.close();
