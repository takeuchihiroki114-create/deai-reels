# ホラー朗読動画 制作ルール

顔出しなし・ナレーション型の**創作怪談**を YouTube 向けに作る。作業はこのフォルダで行う。

## フォルダ構成

| フォルダ | 中身 |
|---|---|
| `scripts/` | 台本（`<作品名>.md`）、読み上げ用テキスト |
| `bgm/` | BGM（ユーザーが用意） |
| `se/` | 効果音（ユーザーが用意）。効果音は**必ずここから選ぶ** |
| `images/` | 背景用のリアル写真（ユーザーが用意） |
| `output/<作品名>/` | 完成動画・サムネ・タイトル案・概要欄 |

## 台本

- 説明しすぎない。怪異の正体や理由は語らない
- 日常の描写から入り、小さな違和感を少しずつ重ねていく
- 最後は解決しない。余韻（不安）を残して終わる
- 淡々と語る。「恐ろしいことに」「信じられないかもしれませんが」などの煽り表現は使わない
- 怖い場面の直前には台本に `[間 1.5秒]` のように間を書き込む
- 効果音を入れる位置は `[SE: se/ファイル名]` で書き込む
- 冒頭15秒用に、本編で一番怖い場面の一部を「チラ見せ」として抜き出しておく

## 音声（AivisSpeech／VOICEVOX）

- **標準の声（オーナー決定）**：語り＝**AivisSpeech の「阿井田 茂」Heavy スタイル**（ID 1310138979）。管理人などほかの人物＝**AivisSpeech の「TANAKA」**など
  - AivisSpeech エンジン（既定 `http://127.0.0.1:10101`）を使う。VOICEVOX と同じ `audio_query` → `synthesis` の使い方
  - 台本では `語り>` が語り、`管理人>` などが登場人物。使える話者は `tools/build.py` の `SPEAKERS` に並べる（VOICEVOX の青山・剣崎も残してある）
  - ライセンスは ACML 1.0（営利利用可・クレジット任意）。新しい声を足すときは、AivisHub で **ACML 1.0 か CC0 の声だけ**を選ぶ（ACML-NC は営利不可なので使わない）
- **本当に人が読んでいるように聞こえるようにする**（`tools/build.py` で毎回自動）
  - AivisSpeech は声のモデル自体が抑揚を作るので、音ごとの細工はしない（速さ 0.95・緩急 1.1）
  - 文の前に小さく息を吸う音を入れる（7割ほどの文）
  - マイクで録ったような音作り（低音を少し足す・機械っぽい高音を抑える・音量の波をならす）＋薄い部屋の響き
  - 無音部分にも、うっすら部屋の空気の音を残す
- 怖い場面は台本で `{小声,ゆっくり,ため}` などを指定する
- 怖い場面の前に 1〜2 秒の無音を入れる（台本の `[間]` に従う）
- 読み間違いは `《表記|読み》` で直す（字幕は表記のまま）
- 使った声を記録して、概要欄に書く（例：`AivisSpeech:阿井田 茂（CV：古山キリヲ）`、VOICEVOX の声を使ったら `VOICEVOX:〇〇` は**必須**）

## 音（BGM・効果音）

- **不気味な BGM を毎回必ず入れる**。ユーザーが `bgm/` に用意した曲があればそれを使い、無ければ `tools/gen_sounds.py` で作った `bgm/gen_eerie.wav`（狂ったオルゴール・不協和音・低いうなり。自作なのでクレジット不要）を使う
- BGM は流しっぱなしにしない。怖い場面の直前などで BGM を消し、**無音の瞬間**を作る
- BGM の音量はナレーションより十分小さく（目安 -18〜-20dB）、出入りはフェードで
- 仕上げの音量は -16 LUFS 前後にそろえる（`tools/build.py` が自動で調整。静かな間は静かなまま）
- 効果音は `se/` の中から選ぶ。入れすぎない
- 素材の利用規約・クレジット要否を確認し、必要なものは概要欄に書く

## 映像

- 背景は `images/` のリアル写真。暗め・彩度低め（暗くてよい。明るくしない）（例：`eq=brightness=-0.08:saturation=0.4`）
- 写真ごとにゆっくりズーム（`zoompan` でごくわずかに拡大）
- フィルムのざらつきを加える（例：`noise=alls=12:allf=t`）
- 画面の四すみを暗くする（`vignette`）
- タイトルなどのテロップは控えめ。必要な場面だけ、小さめ・白〜薄灰色（字幕と重ならない位置）
- 解像度 1920x1080、30fps、H.264 + AAC

## 字幕（必ず付ける）

- **ナレーションとセリフには毎回必ず字幕を付ける**（動画に焼き込み＋YouTube 用の `subtitles.srt`）
- 台本のセリフから自動で作る（`tools/build.py`）。読点・句点で区切り、1枚は22文字まで。文の途中で次の文とつなげない
- 見た目：画面下部・白（ほぼ白）・黒フチ・小さめ（1080p で54px前後）。ざらつきの上に重ねて、くっきり読めるようにする
- 語り以外の人物（管理人など）のセリフは色を変えて区別する（例：薄い黄色）
- 字幕は台本どおりの漢字で出す。読み間違いを直すときは台本をひらがなにせず `《三〇二|さんまるに》`（字幕の表記|読み方）と書く
- 完成後、字幕が音声とずれていないか、はみ出していないかを数か所の画面で確認する

## 構成

- **冒頭15秒で、本編で一番怖い場面を少しだけ見せる**（チラ見せ → 暗転 → 本編の日常描写へ）

## サムネイル

- 1280x720
- 画面いっぱいの**赤い極太文字**＋不気味なリアル写真
- 少しチープな B 級ホラー感を出す（強めのコントラスト、ざらつき、文字の黒フチなど）
- 文字は短く（数文字〜10文字程度）

## 納品物（`output/<作品名>/`）

1. 完成動画（`video.mp4`）
2. サムネイル（`thumbnail.png`）
3. 字幕ファイル（`subtitles.srt`）。YouTube の字幕としてアップロードできる
4. タイトル案 3つ（`titles.txt`）
5. 概要欄（`description.txt`）
   - 使った声のクレジットを入れる（AivisSpeech の声は `AivisSpeech:〇〇`。VOICEVOX の声を使ったときは `VOICEVOX:〇〇` が**必須**）
   - 「この話はフィクションです」の一文を入れる
   - BGM・効果音・写真でクレジット表記が必要なものも記載する

## 技術メモ

- ffmpeg 6.1 / Python 3.13 を使う
- 日本語フォントは `/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf`（IPAゴシック）がある。サムネの極太文字用に太いフォントがあれば `fonts/` に置いて使う
- 音声エンジン（AivisSpeech／VOICEVOX）に接続できないときは、音声を作らずにユーザーへ知らせる（仮の音声で代用しない）
- AivisSpeech は `/opt/aivis/Linux-x64/run --host 127.0.0.1 --port 10101`、VOICEVOX は `/opt/voicevox/linux-cpu-x64/run` で起動する。環境が作り直されて消えていたら、GitHub のリリースから入れ直す（声のデータは AivisHub から取る）
- `/opt/aivis` が無いときは、公式の Docker イメージで動かす（取得には環境で `pkg-containers.githubusercontent.com` の許可が要る。追加済み）。この環境の通信の仕組みに合わせて、次のように起動する：
  ```
  dockerd > /tmp/dockerd.log 2>&1 &
  docker run -d --name aivis --network host -v /root/.ccr/ca-bundle.crt:/ca.crt:ro \
    -e HF_HUB_DISABLE_XET=1 -e REQUESTS_CA_BUNDLE=/ca.crt -e SSL_CERT_FILE=/ca.crt \
    -e HTTPS_PROXY=$HTTPS_PROXY -e https_proxy=$HTTPS_PROXY -e NO_PROXY=127.0.0.1,localhost \
    ghcr.io/aivis-project/aivisspeech-engine:cpu-latest
  ```
  声は `curl -X POST http://127.0.0.1:10101/aivm_models/install -F "url=https://api.aivis-project.com/v1/aivm-models/<UUID>/download?model_type=AIVMX"` で入れる（阿井田 茂 `47e53151-a378-46f3-abee-ce13aa07feb1`、TANAKA `470a41e2-863f-4bf2-8a20-bf7cde0d8f7b`、ろてじん（匿名インタビュー風）`80fe2db4-5891-4550-a3f3-dff9a91c0946`）。`build.py` は `NO_PROXY=127.0.0.1,localhost` を付けて動かす
- 長い作品は台本に `[章: 第一話 〇〇]` と書くと、画面に題を出し、`output/<作品名>/chapters.txt`（YouTube のチャプター）を作る
- Remotion のスキル（remotion-dev/skills）を `.claude/skills/` に入れてある
- Pixabay API キーは環境変数 `PIXABAY_API_KEY` にある（キーの値はファイルやログに書かない）
