# 映画風クリップを無料で作る

Kaggle の無料GPU（T4 x2）で、無料公開の動画AI **Wan 2.2 T2V A14B**（Apache-2.0・商用可）を動かす。
マチアプのリール（`generator/make.js`）とは別の道具で、自動投稿の手順には入っていない。

## 最初の1回だけ（オーナー）
1. kaggle.com で無料アカウントを作り、電話番号の確認をする（GPU とネット接続に必要）。
2. Settings の API で新しいトークンを作り、環境の「ネットワークの鍵」に `api.kaggle.com`（Bearer）で保存する。チャットやファイルには書かない。
3. 環境で `api.kaggle.com` と `www.kaggleusercontent.com`（できた動画の受け取り）への通信を許可する。

## 作り方
```
pip install kagglesdk requests
export KAGGLE_USERNAME=<Kaggle のユーザー名>
python3 cinema/run.py submit cinema/shots/ferry-test.json
python3 cinema/run.py status ferry-test
python3 cinema/run.py fetch ferry-test     # build/cinema/ferry-test/final.mp4
```

## 台本（`shots/*.json`、文章は英語）
- `look`（画の雰囲気）と `character`（人物の服・髪）は全場面に自動で付く。人物をそろえるため、服は具体的に書く。
- 1場面 2〜5 秒。1場面に動作は1つ、カメラの動きも1つ。`aspect` は `16:9` か `9:16`。
- 気に入らない場面は `seed` を変えて作り直す。

## 決まり
- 実在の人に似せない。看板などの文字は崩れるので、読ませる文字は出さない。
- 元の大きさは 832x480・16コマ/秒。`fetch` が 1080p・24コマに引き伸ばす。音は付かない（`horror/` の環境音などを後で付ける）。

## 確認できていること
- 量子化モデル＋LoRA の読み込みと計算、極小モデルでの全工程、つなぎ処理：確認済み（2026-12）。
- Kaggle 実機（T4 x2）での生成：成功（2026-12-30、`aurora-real`、5秒×2場面、縦）。
  1場面の計算が約15分、準備と書き出しを含めて全体で約46分。最大メモリは各GPU 12.8GB。週30時間なら10秒動画で約39本が目安。
- 画質：雪・星・人物はきれい。「動かない」「ごく小さい人」の指示は効きにくく、オーロラは揺れ、人は大きめに出た。
