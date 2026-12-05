// X の文字数カウント（無料アカウントは 280 = 全角140字まで）
// 使い方: node x-genba-ai/tools/count.js posts/2026-12-06.md
// ```post で囲んだブロックごとに数える
const fs = require('fs');
const text = fs.readFileSync(process.argv[2], 'utf8');
const w = (c) => {
  const p = c.codePointAt(0);
  return (p <= 4351 || (p >= 8192 && p <= 8205) || (p >= 8208 && p <= 8223) || (p >= 8242 && p <= 8247)) ? 1 : 2;
};
const blocks = [...text.matchAll(/```post\n([\s\S]*?)\n```/g)].map((m) => m[1]);
let ng = 0;
blocks.forEach((b, i) => {
  const n = [...b.replace(/https?:\/\/\S+/g, 'x'.repeat(23))].reduce((s, c) => s + w(c), 0);
  if (n > 280) ng++;
  console.log(`#${i + 1}: ${n}/280 ${n > 280 ? 'NG' : 'OK'}  ${b.split('\n')[0].slice(0, 20)}`);
});
process.exit(ng ? 1 : 0);
