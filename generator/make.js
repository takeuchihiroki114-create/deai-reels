// Usage: node generator/make.js posts/<id>.json  (or <account>/posts/<id>.json)
// Outputs go next to the posts/ folder: <base>/build/<id>/ and <base>/videos/<id>.mp4.
// spec "kw" = search keyword shown small above the hook (Instagram reads on-screen text).
// spec "account" sets the handle shown (default deai.kouryaku); spec "skin" adds a body class (e.g. "blue").
// Renders the 5 scenes of an NG→OK chat reel and encodes videos/<id>.mp4 (1080x1920, ~16s, silent AAC track).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const root = path.join(__dirname, '..');
const specPath = process.argv[2];
if (!specPath) { console.error('usage: node generator/make.js posts/<id>.json'); process.exit(1); }
const r = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const base = path.dirname(path.dirname(path.resolve(specPath)));
const handle = r.account || 'deai.kouryaku';
const css = fs.readFileSync(path.join(__dirname, 'style.css'), 'utf8');

function bubbles(list) {
  return list.map(m => m.sys ? `<div class="sys">${m.sys}</div>`
    : m.her ? `<div class="b her">${m.her}</div>`
    : `<div class="b me">${m.me}</div>`).join('');
}

function scenes(r) {
  const head = `<div class="bg"></div><div class="acc">@${handle}</div><div class="title"><span>${r.title}</span></div>`;
  const ngPhone = `<div class="phone">${bubbles(r.context)}${bubbles(r.ng)}</div><div class="mark ngm">✕</div><div class="lab ngl">NG</div>`;
  const okPhone = `<div class="phone">${bubbles(r.context)}${bubbles(r.ok)}</div><div class="mark okm">◯</div><div class="lab okl">OK</div>`;
  return [
    { d: 2.2, html: `<div class="bg"></div>${r.kw ? `<div class="kw">${r.kw}</div>` : ''}<div class="hook">${r.hook.map(h => `<div>${h}</div>`).join('')}</div>` },
    { d: 3.0, html: head + ngPhone },
    { d: 3.2, html: head + ngPhone + `<div class="note">${r.why}</div>` },
    { d: 4.2, html: `<div class="ok">` + head + okPhone + `</div>` },
    { d: 3.6, html: `<div class="ok">` + head + okPhone + `<div class="note">${r.point}</div><div class="cta"><span>${r.cta.includes('送') ? '📩' : '📌'} ${r.cta}</span></div></div>` },
  ];
}

(async () => {
  const build = path.join(base, 'build', r.id);
  fs.mkdirSync(build, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const sc = scenes(r);
  let list = '';
  for (let i = 0; i < sc.length; i++) {
    await page.setContent(`<html><head><meta charset="utf-8"><style>${css}</style></head><body class="${r.skin || ''}">${sc[i].html}</body></html>`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    // Fail loudly if any chat bubble or text overflows the frame.
    const overflow = await page.evaluate(() => [...document.querySelectorAll('.b,.note,.hook div,.title span')]
      .some(e => { const b = e.getBoundingClientRect(); return b.left < 40 || b.right > 1040; }));
    if (overflow) { console.error(`scene ${i}: text overflows the frame — shorten lines or add <br>`); process.exit(2); }
    const f = path.join(build, `s${i}.png`);
    await page.screenshot({ path: f });
    list += `file '${f}'\nduration ${sc[i].d}\n`;
  }
  list += `file '${path.join(build, `s${sc.length - 1}.png`)}'\n`;
  fs.writeFileSync(path.join(build, 'list.txt'), list);
  await browser.close();

  // BGM: spec "bgm" names a file in music/ (e.g. "lofi.mp3"). Faded in/out, kept quiet. Falls back to silence.
  fs.mkdirSync(path.join(base, 'videos'), { recursive: true });
  const out = path.join(base, 'videos', `${r.id}.mp4`);
  const total = sc.reduce((a, s) => a + s.d, 0);
  const bgm = r.bgm && path.join(root, 'music', r.bgm);
  const audioIn = bgm && fs.existsSync(bgm)
    ? ['-stream_loop', '-1', '-i', bgm]
    : ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo'];
  if (r.bgm && !(bgm && fs.existsSync(bgm))) console.error(`warning: music/${r.bgm} not found, using silence`);
  const afilter = `[1:a]volume=0.55,afade=t=in:d=0.3,afade=t=out:st=${(total - 1.2).toFixed(2)}:d=1.2,atrim=0:${total.toFixed(2)}[a]`;
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(build, 'list.txt'),
    ...audioIn, '-filter_complex', afilter, '-map', '0:v', '-map', '[a]', '-vf', 'fps=30,format=yuv420p',
    '-c:v', 'libx264', '-profile:v', 'high', '-crf', '20', '-c:a', 'aac', '-b:a', '128k', '-ar', '44100',
    '-t', total.toFixed(2), '-movflags', '+faststart', out], { stdio: 'inherit' });
  console.log(out);
})();
