## 2026-12-04 19:2x JST — 12/4分が未投稿
- 原因1：月水金の自動投稿予約が 12/2 夜から無効になっていた（旧予約の停止時に一緒に止まった可能性）。12/4 に再有効化済み。
- 原因2：Windsor の Instagram 接続が切れた（"session has been invalidated because the user changed their password or Facebook has changed the session"）。オーナーに再接続を依頼中。
- 12/4_date-invite は status ready のまま。再接続後に投稿する。
- 解決：オーナーが再接続し、12/4 夜に投稿（API はタイムアウトしたが、オーナーがアプリで公開を確認）。予約も再有効化済み。

## 2026-12-07 投稿中に作業環境が2回再起動
- 12/7 のリール（read-ignored）を Windsor create_video_post で送る途中、2回とも作業環境が再起動し、結果が受け取れなかった。
- 1回目のあとオーナーがアプリで「出てない」と確認。2回目も Windsor の一覧には出ていない（キャッシュが74分前のもの）。
- 3回目の自動送信はせず、オーナーにアプリで確認してもらうか、手で投稿してもらう。status は posting のまま。
