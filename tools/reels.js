#!/usr/bin/env node
// 自動投稿の決まった手順をまとめたスクリプト。手順は CLAUDE.md。
//   node tools/reels.js status          今日(JST)の投稿・次の投稿日・やること を JSON で出す
//   node tools/reels.js build <id>      動画を作る（1本につき最大3回。超えたら止まる）
//   node tools/reels.js check-url <id>  raw URL が 200 か確かめる
//   node tools/reels.js posted <id> <media_id>   投稿成功を json に記録
//   node tools/reels.js guard           Claude Code の PreToolUse hook 用（二重投稿を止める）
const fs = require('fs');
const path = require('path');
const https = require('https');
const { execFileSync } = require('child_process');

const root = path.join(__dirname, '..');
const postsDir = path.join(root, 'posts');
const MAX_BUILDS = 3; // 最初の1回 + 直し2回
const RAW = id => `https://raw.githubusercontent.com/takeuchihiroki114-create/deai-reels/main/videos/${id}.mp4`;

const jst = (d = new Date()) => new Date(d.getTime() + 9 * 3600e3);
const today = () => process.env.REELS_TODAY || jst().toISOString().slice(0, 10); // REELS_TODAY はテスト用
const nowIso = () => jst().toISOString().slice(0, 19) + '+09:00';
const fileOf = id => path.join(postsDir, `${id}.json`);
const load = id => JSON.parse(fs.readFileSync(fileOf(id), 'utf8'));
const save = p => fs.writeFileSync(fileOf(p.id), JSON.stringify(p, null, 2) + '\n');
const all = () => fs.readdirSync(postsDir).filter(f => f.endsWith('.json')).map(f => load(f.slice(0, -5)));

// 月・水・金（JS の getUTCDay で 1,3,5）。date より後の最初の投稿日。
function nextPostDate(date) {
  const d = new Date(date + 'T00:00:00Z');
  do d.setUTCDate(d.getUTCDate() + 1); while (![1, 3, 5].includes(d.getUTCDay()));
  return d.toISOString().slice(0, 10);
}
const isPostDay = date => [1, 3, 5].includes(new Date(date + 'T00:00:00Z').getUTCDay());

function postedToday(date) {
  return all().filter(p => p.status === 'posting' || (p.status === 'posted' && (p.posted_at || '').startsWith(date)));
}

function status() {
  const date = today();
  const posts = all();
  const todays = posts.filter(p => p.post_at === date);
  const next = nextPostDate(date);
  const nextPost = posts.find(p => p.post_at === next);
  const done = postedToday(date);
  const todo = [];
  if (done.some(p => p.status === 'posting')) todo.push('STOP: status "posting" の投稿がある（前回タイムアウトの可能性）。get_data で確認し、無ければオーナーに確認');
  else if (!isPostDay(date)) todo.push('今日は投稿日ではない');
  else if (done.length) todo.push('今日はもう投稿済み。投稿しない');
  else if (!todays.length) todo.push('今日の投稿を作る（topics.md の未使用の一番上）→ build → commit/push → check-url → 投稿');
  else if (todays[0].status === 'ready') todo.push(`投稿する: ${todays[0].id}（check-url → execute_action）`);
  if (!nextPost) todo.push(`次の投稿 ${next} 分を作って ready で push`);
  if (new Date(date + 'T00:00:00Z').getUTCDay() === 1) todo.push('月曜：週次レポートを書く');
  console.log(JSON.stringify({ today: date, post_day: isPostDay(date),
    today_post: todays.map(p => ({ id: p.id, status: p.status })),
    posted_today: done.map(p => p.id),
    next_post_date: next, next_post: nextPost ? { id: nextPost.id, status: nextPost.status } : null,
    todo }, null, 2));
}

function build(id) {
  if (!fs.existsSync(fileOf(id))) die(`posts/${id}.json がない`);
  const dir = path.join(root, 'build', id);
  fs.mkdirSync(dir, { recursive: true });
  const cnt = path.join(dir, 'attempts');
  const n = (fs.existsSync(cnt) ? +fs.readFileSync(cnt, 'utf8') : 0) + 1;
  if (n > MAX_BUILDS) die(`build は ${MAX_BUILDS} 回までで打ち切り。直せなかった点を notes/alerts.md に書いて止まること`, 3);
  fs.writeFileSync(cnt, String(n));
  console.error(`build ${n}/${MAX_BUILDS}`);
  try { execFileSync('node', [path.join(root, 'generator/make.js'), fileOf(id)], { stdio: 'inherit' }); }
  catch (e) { die(`make.js が失敗（${n}/${MAX_BUILDS} 回目）`, e.status || 1); }
  console.log(`OK: build/${id}/s0..s4.png を目で確認すること`);
}

function head(url, hops = 3) {
  return new Promise(res => https.request(url, { method: 'HEAD', agent: false }, r => {
    r.resume();
    if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location && hops) return res(head(r.headers.location, hops - 1));
    res(r.statusCode);
  }).on('error', () => res(0)).end());
}
async function checkUrl(id) {
  const code = await head(RAW(id));
  console.log(`${code} ${RAW(id)}`);
  process.exit(code === 200 ? 0 : 1);
}

function posted(id, mediaId) {
  const p = load(id);
  p.status = 'posted'; p.media_id = mediaId; p.posted_at = nowIso();
  delete p.posting_started_at; delete p.posting_urls;
  save(p);
  console.log(`${id} を posted に更新`);
}

// PreToolUse hook。create_video_post のときだけ確認し、通すときは json を "posting" にする。
// 成功したら posted で "posted" に。タイムアウト等で "posting" のまま残ると、次の投稿は止まる。
function guard() {
  const ev = JSON.parse(fs.readFileSync(0, 'utf8') || '{}');
  const ti = ev.tool_input || {};
  if (ti.action !== 'create_video_post') return;
  let params = ti.params;
  if (typeof params === 'string') { try { params = JSON.parse(params); } catch { params = {}; } }
  const m = String((params || {}).video_url || '').match(/videos\/([^/?#]+)\.mp4/);
  if (!m) block('video_url から投稿 id が読めない（…/videos/<id>.mp4 の形にする）');
  const id = decodeURIComponent(m[1]);
  if (!fs.existsSync(fileOf(id))) block(`posts/${id}.json がない`);
  const p = load(id), date = today(), url = String(params.video_url);
  // 例外：raw URL が拒否された直後の jsDelivr での再試行は1回だけ通す
  if (p.status === 'posting' && p.post_at === date && (p.posting_urls || []).length === 1
      && p.posting_urls[0].includes('raw.githubusercontent.com') && url.includes('cdn.jsdelivr.net')) {
    p.posting_urls.push(url); save(p); return;
  }
  const done = postedToday(date);
  if (done.length) block(`今日(${date})はもう投稿済みか投稿中: ${done.map(x => `${x.id}=${x.status}`).join(', ')}。` +
    '"posting" はタイムアウトの可能性。get_data で確認し、出ていなければオーナーにアプリで確認してもらう');
  if (p.status !== 'ready') block(`${id} の status が "${p.status}"（"ready" のときだけ投稿できる）`);
  if (p.post_at !== date) block(`${id} の post_at は ${p.post_at}、今日は ${date}`);
  p.status = 'posting'; p.posting_started_at = nowIso(); p.posting_urls = [url];
  save(p);
}
function block(msg) { console.error(`二重投稿ガード: ${msg}`); process.exit(2); }
function die(msg, code = 1) { console.error(msg); process.exit(code); }

const [cmd, a, b] = process.argv.slice(2);
({ status, build: () => build(a), 'check-url': () => checkUrl(a), posted: () => posted(a, b), guard }[cmd]
  || (() => die('usage: node tools/reels.js status|build <id>|check-url <id>|posted <id> <media_id>|guard')))();
