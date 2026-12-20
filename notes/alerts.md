## 2026-12-04 19:2x JST — 12/4分が未投稿
- 原因1：月水金の自動投稿予約が 12/2 夜から無効になっていた（旧予約の停止時に一緒に止まった可能性）。12/4 に再有効化済み。
- 原因2：Windsor の Instagram 接続が切れた（"session has been invalidated because the user changed their password or Facebook has changed the session"）。オーナーに再接続を依頼中。
- 12/4_date-invite は status ready のまま。再接続後に投稿する。
- 解決：オーナーが再接続し、12/4 夜に投稿（API はタイムアウトしたが、オーナーがアプリで公開を確認）。予約も再有効化済み。

## 2026-12-07 投稿中に作業環境が2回再起動
- 12/7 のリール（read-ignored）を Windsor create_video_post で送る途中、2回とも作業環境が再起動し、結果が受け取れなかった。
- 1回目のあとオーナーがアプリで「出てない」と確認。2回目も Windsor の一覧には出ていない（キャッシュが74分前のもの）。
- 3回目の自動送信はせず、オーナーにアプリで確認してもらうか、手で投稿してもらう。status は posting のまま。

## 2026-12-09 投稿中にまた再起動（3回目）
- 12/9（long-message）を送る途中で作業環境が再起動（2回）。1回目のあとオーナーが「出てない」と確認し、ready に戻して再送 → また再起動。
- 12/7 も同じ状況で、あとから1本だけ公開されていた。今回も遅れて出る可能性があるので、3回目は送らず、オーナーに確認してもらう。
- 投稿APIの応答待ち（動画の処理）が長く、その間に作業環境が止まっている様子。
- 2026-12-10 解決: jsDelivr の URL（cdn.jsdelivr.net/gh/...）で送ったら1回で公開できた（media 18077348492786646）。raw URL で再起動が続く場合は jsDelivr を使う。
- 2026-12-14 判明: Windsor の get_action_history を見ると、再起動で止まった投稿（12/7・12/9・今日の1回目）は Windsor に届いていなかった。
  再起動のあとは get_action_history で今日の create_video_post が無いことを確かめれば、オーナー確認なしで ready に戻して再送してよい（二重投稿にならない）。

## 2026-12-17 トライアルリールが使えない
- create_video_post に trial_params を付けたら拒否: "The instagram account does not meet the trial reel follower requirement to create trial reels."
- フォロワー数（74人）が足りないため。Instagram の条件を満たすまで木曜トライアルは出せない。投稿はされていない。
- オーナー了承で通常リールとして投稿。木曜は通常リールに変更（12/17）。

## 2026-12-20 初回カルーセルは見送り
- 12/18 のクリスマスリールが再起動続きで 12/20 0:06 にずれて投稿されたため、同じ日の2本目になるカルーセルは出さない（1日1本のルール）。初回は 12/27（日）。
