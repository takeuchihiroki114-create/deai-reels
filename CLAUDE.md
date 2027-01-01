# deai-reels — Instagram自動運用マニュアル

Instagram アカウント **@deai.kouryaku**（Windsor.ai 経由、account id `17841432859250886`）のリールを
**月・水・木・金 19:00（JST）** に自動投稿するためのリポジトリ。
さらに **木曜も通常リール**、**日曜は今週のまとめカルーセル** を出す（オーナー了承 12/17）。スケジュール実行のたびにこの手順に従う。

## アカウント方針（オーナー確定済み）
- ジャンル：マッチングアプリ攻略。将来はマチアプ関連のアフィリエイト・案件で収益化。
- ターゲット：**20〜30代男性だけ**。女性目線の「見極め」「安全対策」ネタは使わない。
- 形式：顔出しなし、スマホのトーク画面風 NG→OK リール（約16秒）。`generator/make.js` の形式で統一。
- BGM：`music/` のオリジナル曲（vidIQ で生成・著作権フリー）を spec の `"bgm"` に指定して必ず付ける。`lofi.mp3` と `citypop.mp3` を交互に使う。
  vidIQ クレジットは月150（毎月2日ごろ回復）。曲の新規生成は25かかるので、月1曲までにする。
- トーン：男性の失敗を責めずに、すぐ使える直し方を具体的に示す。女性を見下す・駆け引きで操る・性的な内容は書かない。
- 根拠のない数字（「9割」など）や事実と言えない断定は書かない。
- キャプション：4〜5行＋「📌保存して〜」＋ハッシュタグ4個（#マッチングアプリ #マチアプ #マチアプ男子 ＋テーマ1個）。
- キャプション1行目は「インスタ内検索」で見つかる言葉を入れる（例「マッチングアプリのメッセージで返信が来ない人へ」）。
- 伸びる指標は「最後まで見る」「DMで送る（シェア）」「保存」。最後の画面とキャプションで、**保存**か**友達に送る**のどちらか1つをはっきり促す（毎回交互）。
- 成長の工夫の一覧と効果の記録は `notes/growth-plan.md`。週次レビューで効果を確かめ、効かないものはやめる。

## お金をかけない（オーナー指示・最優先）
- **課金が発生する操作は一切しない。** 有料プランへの変更・アップグレード、クレジットやポイントの購入、支払い情報の登録、有料APIの利用開始はしない。オーナーに頼まれても、まず「お金がかかる」と伝えて確認する。
- Windsor.ai：無料（Trial→無料プラン）の範囲だけで使う。`get_subscription_url` など課金ページへの誘導は使わない。プラン制限で止まったら、止まったことを報告するだけにする。
- vidIQ：無料枠（月150クレジット）だけで使う。使う前に `vidiq_balance` で残りを確認し、足りなければその処理はとばす（買い足さない）。追加クレジットの購入・有料プランは使わない。
- 有料の外部サービス（X API、有料の予約投稿ツールなど）は使わない。

## 毎回の実行手順
1. `git pull` して最新にし、`node tools/reels.js status` を実行。出てきた `todo` だけをやる（日付は JST で自動判定）。
2. 今日の投稿が無ければ作る：
   - `notes/topics.md` の「未使用」から一番上を選び、`posts/<日付>_<英語スラッグ>.json` を既存と同じ形で書く。
     `notes/history.md` と直近4週の投稿とテーマ・例文が被らないこと。
   - `node tools/reels.js build <id>` で動画を作る。`build/<id>/s*.png` を目で確認し、はみ出し・不自然な改行があれば直して作り直す。
     build は1本につき3回まで（スクリプトが止める）。それでも直らなければ `notes/alerts.md` に書いて止まる。
   - commit して push（main）。
3. 動画URLが取れるか確認：`node tools/reels.js check-url <id>` が exit 0（raw URL が 200）。
4. Windsor.ai の `execute_action`（connector `instagram`、action `create_video_post`、account `17841432859250886`）で投稿。
   params: `video_url`, `caption`, `share_to_feed: true`。
   video_url は **jsDelivr** `https://cdn.jsdelivr.net/gh/takeuchihiroki114-create/deai-reels@main/videos/<id>.mp4` を使う（12/7〜12/10 は raw URL だと応答待ちの間に作業環境が再起動して投稿できなかった。jsDelivr では1回で成功）。
   jsDelivr が拒否されたときだけ raw URL で1回再試行。
   投稿の直前に hook（`tools/reels.js guard`）が確認し、json を `status: "posting"` にする。止められたら理由を読んで従い、hook を外して回避しない。
4b. 投稿できたら、同じ日に続けて（どれも無料・Windsor の execute_action）:
   - **ストーリーズにも出す**：`create_story` に同じ jsDelivr の video_url（フォロワーの画面の上に出て、リールに来てもらう入口になる）。
   - **最初のコメントを自分で付ける**：`create_comment`（media_id に今の投稿）。答えやすい2択の質問を1つ（例「初デート、昼と夜どっちで誘うことが多い？コメントで教えて👇」）。答えを強要しない・煽らない。
   - spec に `"first_comment"` を書いておき、それを使う。
5. 成功したら `node tools/reels.js posted <id> <media_id>` で json を更新し、`notes/history.md` に1行追記、使ったテーマを `notes/topics.md` で「使用済み」に移す。push。
6. 次の投稿日分がまだ無ければ、同じ手順2で **1本先まで** 作って push しておく（`status: "ready"`）。
7. **月曜だけ**：Windsor `get_data` で直近7日の各投稿の reach / views / saved / shares / follows / skip rate とフォロワー数を取り、
   `notes/weekly-<日付>.md` に「伸びた・伸びなかった・次に変えること」を3行ずつ書く。結果に合わせて topics の順番やフックの書き方を調整する。
   さらに **vidIQ の `vidiq_instagram_tiktok_outlier_search` を1回だけ**（5クレジット）使い、直近30日に伸びた日本の男性向け恋愛・マチアプ系リールを調べる
   （query 例「マッチングアプリ 男性向け メッセージ術」、audienceQuery `Culture/Region: Japan/Japanese; Global: false; Demographics: single men 20-35 using dating apps;`、descriptionLanguage ["ja"]）。
   伸びた投稿の「最初の3秒の文字」「形」「音」から、**この週の3本に取り入れる工夫を1〜2個**決めて weekly ノートに書き、次の3本のフック・構成に実際に反映する。
   他アカウントの文章や構成をそのまま写さない。「〇〇テクニック」「心理学で落とす」系の駆け引き・操作ネタは取り入れない。

## トライアルリール（今は使わない）
- 12/17 に試したら Instagram に「フォロワー数が条件に足りない」と拒否された（当時74人）。木曜は通常リールにした（オーナー了承 12/17）。
- フォロワーが増えたら再挑戦を週次レビューで検討する（オーナーに確認してから）。そのときのやり方：
- 通常リールと同じ作り方。spec に `"kind": "trial"` を付ける。テーマは topics.md の未使用から（通常リールと被らせない）。
- 投稿は `create_video_post` に `trial_params: {"graduation_strategy": "SS_PERFORMANCE"}` を付ける（反応がよければ自動でフォロワーにも出る）。hook が付け忘れを止める。
- ストーリーズには出さない（フォロワーに見せないのがトライアルなので）。最初のコメントは付ける。
- 週次レビューで、トライアルの reach（フォロワー外）を通常リールとくらべる。

## まとめカルーセル（日曜）
- `node tools/reels.js carousel` で今週（月〜土）の投稿済み通常リールを 1080x1350 の JPEG にまとめる（表紙→1本1枚→保存のお願い）。
  `carousels/<id>/*.jpg` を目で確認し、spec の caption（4〜5行＋📌保存＋ハッシュタグ4個）と first_comment を書いて status を ready に → commit/push。
- `create_carousel_post` の `image_urls` は jsDelivr `https://cdn.jsdelivr.net/gh/takeuchihiroki114-create/deai-reels@main/carousels/<id>/<n>.jpg`（順番どおり）。
- 成功したら posted で記録。ストーリーズは出さない（画像1枚目だけになるため）。

## 失敗したとき
- Windsor のアカウントが inactive（パスワード変更など）・認証エラー・投稿拒否のときは、投稿をやり直し続けない。
  `notes/alerts.md` に状況を書いて push し、チャットでオーナーに「何が止まっていて、何をしてほしいか」を小学生にも分かる言葉で伝える。
- Windsor.ai はお試し（Trial）中。終了後は無料プラン（データ元1つ・アカウント1つ）で続ける方針（オーナー了承済み）。
  プランが原因で投稿やデータ取得が止まったら、Instagram 公式 Graph API（無料）への切り替えをオーナーに提案する。勝手に有料プランへ進めない。
- 投稿APIがタイムアウト・作業環境の再起動で止まったときは json が `"posting"` のまま残り、再投稿は hook が止める。get_data で今日の media を確認し、出ていれば `posted` で記録。
  出ていなければ Windsor の `get_action_history` で送信記録を見る：
  - **送信記録に今日のその投稿が無い**（Windsor に届いていない）ときは、オーナーに聞かずに **1回だけ** status を `ready` に戻して再投稿してよい（オーナー了承 12/21）。戻したら commit/push してから送る。
  - 送信記録に**ある**（成功・失敗・不明を問わず）ときや、自動の再投稿も止まったときは、送り直さない。オーナーに状況を伝えて OK をもらってから再投稿する。
  - 自動で戻したことは `notes/alerts.md` に1行書く（同じ投稿で2回目の自動再投稿はしない）。

## 投稿が止まる対策（1/1〜）
- deai は Windsor でその場で送るので、Instagram の処理待ち（約1分）の間に作業環境が再起動して止まりやすい。
- 18:45 の実行では、**ほかの作業より先に投稿だけ出す**（投稿→posted 記録→push→コメント・ストーリーズ→そのほか）。
- **19:25 にリカバリー確認**（scheduled task trig_01UdAbAPdEVj4YZpPkn7q8NP）が動く。posting のまま止まっていたら action history を見て、届いていなければ自動で1回だけ送り直す（「失敗したとき」のルールのまま）。
- **20:30 に2回目の確認**（trig_014KWt7UxKBPBrVkixXfk4yd）：コメント・ストーリーズの付け忘れを直す。まだ止まっていて自動再投稿を使い切っていれば、オーナーに「投稿して」をお願いする（自動再投稿は1回までのまま）。
- execute_action が**タイムアウトしても、送信記録は処理が終わってから出る**（1/1：60秒で応答なし→約1分後に成功として記録）。タイムアウト直後は送り直さず、**2分ほど待ってから** get_action_history を見る。
- 動画は **2回分先まで** ready にしておく（18:45 の実行は投稿だけで済むように）。
- 根本の解決は「予約投稿」。vidIQ 無料は Instagram 1アカウントまで（今は転職）。ほかの無料の予約手段が見つかれば、オーナーに確認してから切り替える。

## 検索・おすすめ対策（両アカウント・毎回）
Instagram はキーワード検索が中心（ハッシュタグは3〜5個のラベル扱い）。画面の文字・キャプション・プロフィールの言葉を同じにそろえる。
1. spec に `"kw"`（検索される言葉。例「マッチングアプリ」「転職の面接」）を書く → 最初の画面にラベルで出る（画面の文字も読み取られる）。
2. キャプション1行目に同じ言葉。関連語（例：マチアプ／LINE／メッセージ、転職活動／職務経歴書）を自然に1回ずつ。詰め込まない。
3. タイトル・フック・キャプションの内容を一致させる（画面と文がずれると評価が下がる）。
4. ハッシュタグはテーマに合うものだけ4個。関係ないタグは付けない。
5. 伸びる指標は「最後まで見る」「保存」「送る」。最後の画面とキャプションでどちらか1つを促す（交互）。
6. 言葉の候補は `notes/keywords.md` にためる（週次レビューで伸びたリールの最初の画面の言葉・キャプション1行目から集める。検索回数などの数字は作らない）。

## 2つ目：転職アカウント @tenshoku.kouryaku123（オーナー了承 12/23）
- ジャンル：20〜30代のはじめての転職（面接・書類・退職の伝え方）。将来は転職エージェント案件。
- 形式：deai と同じ NG→OK リール。spec は `tenshoku/posts/tNNN_<slug>.json`（`"account": "tenshoku.kouryaku123"`, `"skin": "blue"`）。
  作り方：`node generator/make.js tenshoku/posts/<id>.json` → `tenshoku/build/<id>/s*.png` を目で確認 → commit/push。
- テーマは `tenshoku/notes/topics.md` の未使用の上から。書かない：「年収が必ず上がる」などの断定・根拠のない数字・特定企業の悪口。
- 頻度：月水木金 19:00。日曜まとめは後で検討（今はリールだけ）。
- 動画を作り直したときは jsDelivr のキャッシュをさけるため URL の `@main` を `@<commit sha>` にする。
- 投稿は **vidIQ**（無料。Instagram への投稿は0クレジット）。account の platformAccountId は `40860934816884366`。
  1. `vidiq_video_upload` に jsDelivr URL `https://cdn.jsdelivr.net/gh/takeuchihiroki114-create/deai-reels@main/tenshoku/videos/<id>.mp4`
  2. `vidiq_social_post_draft_create`（text=caption、publishAt=その日の 19:00+09:00）
  3. `vidiq_social_post_publish` で**予約**（オーナーが「毎回この形で自動で予約してよい」と了承済み 12/23）
  4. spec に `vidiq_post_id` を書き、status を `scheduled` にして push。
- **二重予約の防止**：予約の前に spec の status と `vidiq_social_post_list`（tenshoku.kouryaku123 の scheduled/completed）を見て、同じ日・同じ id が無いことを確かめる。
- 予約なので、19時ちょうどに動かなくてよい。実行のたびに「次の2回分が予約済みか」を見て、足りなければ作って予約する。
- vidIQ 無料プランは Instagram 1アカウントまで（tenshoku.kouryaku123 が使用中）。deai は Windsor のまま。
- vidIQ では最初のコメント・ストーリーズは付けない（今の vidIQ の機能に無いため）。
- **月曜の週次レビュー**：`vidiq_instagram_my_post_analytics`（使う前に `vidiq_balance` で残りを確認）で直近の reach・保存・シェアを見て、`tenshoku/notes/weekly-<日付>.md` に「伸びた・伸びなかった・次に変えること」を3行ずつ。
