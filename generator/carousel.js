// Usage: node generator/carousel.js posts/<id>.json   (kind: "carousel", sources: [reel ids])
// その週のリールを 1080x1350 の JPEG にまとめる：表紙 → 1本1枚（NG と OK を並べる）→ 最後の1枚。
// 出力: carousels/<id>/1.jpg … n.jpg
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const src = spec.sources.map(id => JSON.parse(fs.readFileSync(path.join(root, 'posts', `${id}.json`), 'utf8')));

const css = `
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#101418;color:#fff;font-family:'Noto Sans JP',sans-serif;overflow:hidden;position:relative}
.bg{position:absolute;inset:0;background:radial-gradient(circle at 50% 25%,#1d2a36 0%,#101418 70%)}
.acc{position:absolute;top:50px;left:0;right:0;text-align:center;font-size:30px;color:#9aa6b2;font-weight:700}
.page{position:absolute;top:50px;right:60px;font-size:30px;color:#9aa6b2;font-weight:700}
.cover{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:28px;padding:0 80px;text-align:center}
.cover h1{font-size:84px;font-weight:900;line-height:1.25}
.cover h1 em{font-style:normal;color:#ff4d5e}
.cover ol{list-style:none;display:flex;flex-direction:column;gap:18px;margin-top:20px}
.cover li{font-size:46px;font-weight:700;background:#1f2b37;padding:14px 32px;border-radius:20px}
.cover .sub{font-size:38px;color:#9aa6b2;font-weight:700}
.title{position:absolute;top:120px;left:0;right:0;text-align:center;font-size:52px;font-weight:900}
.title span{background:#ff4d5e;padding:6px 26px;border-radius:14px}
.stack{position:absolute;top:205px;left:60px;right:60px;bottom:30px;display:flex;flex-direction:column;gap:22px}
.row{display:flex;flex-direction:column;gap:14px}
.lab{align-self:flex-start;font-size:36px;font-weight:900;padding:6px 22px;border-radius:12px}
.ng .lab{background:#ff4d5e}.ok .lab{background:#20c997}
.box{background:#f2f3f5;border-radius:36px;padding:20px 26px;display:flex;flex-direction:column;gap:12px}
.b{white-space:nowrap;font-size:31px;font-weight:700;line-height:1.4;padding:13px 22px;border-radius:28px;color:#111}
.her{align-self:flex-start;background:#fff;border-bottom-left-radius:8px}
.me{align-self:flex-end;background:#7be08a;border-bottom-right-radius:8px}
.point{text-align:center;font-size:42px;font-weight:700;line-height:1.5;margin-top:6px}
.point b{color:#5ef0b4;font-weight:900}
.end{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:40px;text-align:center;padding:0 80px}
.end .big{font-size:80px;font-weight:900;line-height:1.3}
.end .big em{font-style:normal;color:#5ef0b4}
.end .pill{font-size:44px;font-weight:900;border:4px solid #fff;padding:16px 40px;border-radius:60px}
.end .sub{font-size:38px;color:#9aa6b2;font-weight:700;line-height:1.6}
`;
const bubbles = list => list.map(m => m.sys ? '' : m.her ? `<div class="b her">${m.her}</div>` : `<div class="b me">${m.me}</div>`).join('');
const plain = s => s.replace(/<[^>]+>/g, '');
const n = src.length + 2;
const head = i => `<div class="bg"></div><div class="acc">@deai.kouryaku</div><div class="page">${i}/${n}</div>`;

const slides = [
  head(1) + `<div class="cover"><div class="sub">保存版・今週のまとめ</div><h1>マチアプで<br><em>損してる男</em>の<br>直し方${src.length}つ</h1>
    <ol>${src.map((p, i) => `<li>${i + 1}. ${plain(p.title)}</li>`).join('')}</ol><div class="sub">→ スワイプしてNG→OKを見る</div></div>`,
  ...src.map((p, i) => head(i + 2) + `<div class="title"><span>${p.title}</span></div>
    <div class="stack"><div class="row ng"><div class="lab">NG ✕</div><div class="box">${bubbles(p.context)}${bubbles(p.ng)}</div></div>
    <div class="row ok"><div class="lab">OK ◯</div><div class="box">${bubbles(p.context)}${bubbles(p.ok)}</div></div>
    <div class="point">${p.point}</div></div>`),
  head(n) + `<div class="end"><div class="big">送る前に<br><em>見返せる</em>ように</div><div class="pill">📌 保存しておく</div>
    <div class="sub">マチアプ男子向けのNG→OKを<br>月・水・木・金 19時に更新中</div></div>`,
];

(async () => {
  const out = path.join(root, 'carousels', spec.id);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 } });
  for (let i = 0; i < slides.length; i++) {
    await page.setContent(`<html><head><meta charset="utf-8"><style>${css}</style></head><body>${slides[i]}</body></html>`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const bad = await page.evaluate(() => [...document.querySelectorAll('.b,.point,.title span,.cover li,.cover h1')]
      .some(e => { const r = e.getBoundingClientRect(); return r.left < 30 || r.right > 1050 || r.bottom > 1320; }));
    if (bad) { console.error(`slide ${i + 1}: text overflows the frame`); process.exit(2); }
    await page.screenshot({ path: path.join(out, `${i + 1}.jpg`), type: 'jpeg', quality: 90 });
  }
  await browser.close();
  console.log(out);
})();
