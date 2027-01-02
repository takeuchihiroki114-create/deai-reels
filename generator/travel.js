// Usage: node generator/travel.js samples/<name>/spec.json
// Photo/video reel for travel-style accounts: each scene = one clip or image + a text overlay.
// Clips are cropped to 1080x1920, images get a slow zoom. Text overlays are drawn in Chromium
// (clean Japanese type) as transparent PNGs, then ffmpeg joins scenes with short fades and adds BGM.
// Output: <spec dir>/out.mp4 and <spec dir>/frames/s<N>.png (one still per scene, for checking).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const specPath = path.resolve(process.argv[2] || '');
if (!fs.existsSync(specPath)) { console.error('usage: node generator/travel.js <spec.json>'); process.exit(1); }
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const dir = path.dirname(specPath);
const tmp = path.join(dir, 'tmp'); fs.mkdirSync(tmp, { recursive: true });
const frames = path.join(dir, 'frames_' + path.basename(specPath, '.json')); fs.mkdirSync(frames, { recursive: true });
const W = 1080, H = 1920, FPS = 30, FADE = 0.4;
const ff = (args) => execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...args], { stdio: 'inherit' });

const css = `
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:transparent;font-family:'IPAGothic','Noto Sans CJK JP',sans-serif;color:#fff}
.shade{position:absolute;left:0;right:0;height:720px}
.shade.top{top:0;background:linear-gradient(rgba(0,0,0,.55),rgba(0,0,0,0))}
.shade.bot{bottom:0;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.6))}
.acc{position:absolute;top:90px;font-family:'IPAGothic',sans-serif;width:100%;text-align:center;font-size:32px;opacity:.85;letter-spacing:1px}
.tag{position:absolute;top:150px;width:100%;text-align:center}
.tag span{display:inline-block;background:#fff;color:#1b2a44;font-weight:bold;font-size:38px;padding:10px 26px;border-radius:40px}
.big{position:absolute;left:60px;right:60px;text-align:center;font-weight:bold;line-height:1.35;text-shadow:0 4px 18px rgba(0,0,0,.7)}
.big.top{top:250px;font-size:92px}
.big.mid{top:760px;font-size:96px}
.big em{font-style:normal;color:#ffd66b}
.cap{position:absolute;bottom:330px;left:70px;right:70px;text-align:center;font-size:56px;font-weight:bold;line-height:1.5;text-shadow:0 3px 14px rgba(0,0,0,.8)}
.cap small{display:block;font-size:40px;font-weight:normal;margin-top:10px;opacity:.95}
.num{display:inline-block;background:#ffd66b;color:#1b2a44;border-radius:50%;width:76px;height:76px;line-height:76px;font-size:46px;margin-bottom:18px}
.cta{position:absolute;bottom:330px;width:100%;text-align:center}
.cta span{display:inline-block;border:4px solid #fff;border-radius:60px;padding:18px 44px;font-size:50px;font-weight:bold;background:rgba(0,0,0,.35)}
.credit{position:absolute;bottom:60px;right:40px;font-size:22px;opacity:.7}
`;

function overlay(s, i) {
  const acc = spec.account ? `<div class="acc">@${spec.account}</div>` : '';
  const credit = s.credit ? `<div class="credit">${s.credit}</div>` : '';
  let body = '';
  if (s.type === 'hook') body = `<div class="shade top"></div><div class="shade bot"></div>${acc}${spec.kw ? `<div class="tag"><span>${spec.kw}</span></div>` : ''}<div class="big top">${s.text}</div>${s.sub ? `<div class="cap">${s.sub}</div>` : ''}`;
  else if (s.type === 'cta') body = `<div class="shade bot"></div><div class="shade top"></div>${acc}<div class="big mid">${s.text}</div><div class="cta"><span>${s.cta}</span></div>`;
  else body = `<div class="shade bot"></div>${acc}<div class="cap">${s.num ? `<div class="num">${s.num}</div><br>` : ''}${s.text}${s.sub ? `<small>${s.sub}</small>` : ''}</div>`;
  return `<html><head><style>${css}</style></head><body>${body}${credit}</body></html>`;
}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  for (const [i, s] of spec.scenes.entries()) {
    await p.setContent(overlay(s, i));
    await p.screenshot({ path: path.join(tmp, `o${i}.png`), omitBackground: true });
  }
  await b.close();

  const parts = [];
  for (const [i, s] of spec.scenes.entries()) {
    const src = path.resolve(dir, s.src);
    const out = path.join(tmp, `p${i}.mp4`);
    const d = s.d;
    const isImg = /\.(jpe?g|png|webp)$/i.test(src);
    const fit = `scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H}`;
    const vf = isImg
      ? `scale=${W * 2}:${H * 2}:force_original_aspect_ratio=increase,crop=${W * 2}:${H * 2},zoompan=z='1+0.06*on/${Math.round(d * FPS)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${Math.round(d * FPS)}:s=${W}x${H}:fps=${FPS}`
      : `${fit},fps=${FPS}`;
    const input = isImg ? ['-loop', '1', '-t', String(d), '-i', src] : ['-ss', String(s.start || 0), '-t', String(d), '-i', src];
    ff([...input, '-i', path.join(tmp, `o${i}.png`), '-filter_complex',
      `[0:v]${vf},setsar=1[v];[v][1:v]overlay=0:0,format=yuv420p,fade=t=in:st=0:d=${FADE},fade=t=out:st=${(d - FADE).toFixed(2)}:d=${FADE}[o]`,
      '-map', '[o]', '-t', String(d), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', out]);
    ff(['-ss', String(Math.min(1.2, d / 2)), '-i', out, '-frames:v', '1', path.join(frames, `s${i}.png`)]);
    parts.push(out);
  }
  const list = path.join(tmp, 'list.txt');
  fs.writeFileSync(list, parts.map(x => `file '${x}'`).join('\n'));
  const total = spec.scenes.reduce((a, s) => a + s.d, 0);
  const out = path.join(dir, path.basename(specPath, '.json') + '.mp4');
  const bgm = spec.bgm ? path.resolve(path.dirname(specPath), spec.bgm) : null;
  ff(['-f', 'concat', '-safe', '0', '-i', list,
    ...(bgm ? ['-i', bgm, '-filter_complex', `[1:a]atrim=0:${total},afade=t=in:d=0.5,afade=t=out:st=${total - 1.2}:d=1.2,volume=0.8[a]`, '-map', '0:v', '-map', '[a]'] : []),
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', String(total), '-movflags', '+faststart', out]);
  console.log(`OK ${out} (${total.toFixed(1)}s) — frames/s*.png を目で確認`);
})();
