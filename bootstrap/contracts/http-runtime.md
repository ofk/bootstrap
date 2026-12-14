# HTTP の配信・Health・期限・冪等性

## URL の所有境界

Backend が `/api/` と `/api` を所有する。Gateway/CDN/Ingress もこの範囲を backend へ分岐する。Go embed でも API の 404 を SPA の HTML に変換しない。その他は SPA（asset not found と route fallback を区別）。公開業務 API は `/api/v1/*`、認証は `/api/auth/*`、health は /api/livez、/api/readyz、必要時 /api/startupz、metrics は /api/metrics（内部）、公開仕様は必要時 /api/openapi.json を第一候補とする。認証基盤固有の callback・proxy path は可能な範囲で /api 以下に収め、必要な例外を ADR に残す。

API の未登録パスは 404、既知のパスで許可しないメソッドは 405。ルーターで返す場合も業務 API の [Problem Details](http-api.md) と揃え、405 にはそのリソースで許可するメソッドを示す [Allow](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.6) を返す。chi の NotFound・MethodNotAllowed を設定したら、ハンドラーに入る前の応答もテストする。GET と HEAD の対応、OPTIONS の扱い、Allow の内容、SPA への誤転送がないことを確認する。

Health は GET、成功 200 text/plain `ok`、利用不可 503 `unavailable` をシンプルな標準案とする。詳細診断や秘密は公開しない。liveness は process の生存、依存 DB 障害で再起動ループを起こさない。readiness は受付可能性・必須依存・shutdown 中を判定。startup は起動が遅い場合。health は原則認証不要、必要ならネットワークで制限。metrics は認証・内部ネットワーク。Kubernetes の [Probe](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) に合わせる。

OpenAPI に業務 API と client が使う me/logout 等の契約を含める。logout は状態変更に合わせ POST 等と CSRF を検討し、外部 IdP の redirect は外部契約に従う。Health、metrics、OAuth callback、内部管理、proxy 固有 endpoint は原則 client codegen 対象外。公開仕様と内部運用 endpoint を分ける。

## Timeout と終了

通常 API、DB、外部 HTTP の接続・応答・処理全体に適切な deadline を設定し context cancellation を伝播する。無期限の処理を作らない。重い非同期処理は即座に queue へ。ストリーム（SSE、LLM、バイナリ、WebSocket、大容量転送）には一律の通常 request timeout を適用しない。初回応答・idle・heartbeat・最大継続・切断時の cleanup を適切に設定。Gateway、CDN、worker、外部 provider の制約を確認する。

Graceful shutdown：readiness を落とし新規受付を停止、in-flight request を期限付きで drain、stream を終了、接続を解放。Worker は新規取得停止、実行中は完了か安全な再実行。K8s terminationGracePeriodSeconds、LB drain、ジョブ lease と整合させる。

## Idempotency

重複実行が問題になる POST は `Idempotency-Key` を第一候補にする。[IETF の文書](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) は採用時に状態と値の構文を確認する。草案を確定 RFC と扱わず、採用する版と外部サービス固有の契約を分けて記す。同一 key の scope（主体、workspace、operation）、payload fingerprint、同時実行、保存期限、失敗・再試行時の応答を定義する。同じ key に異なる対象や payload は拒否。再送でも現在の認可を確認し、保存結果を別主体や失効済み権限に返さない。DB UNIQUE / transaction と worker の再実行安全性、外部 API の冪等機能を合わせて保証する。HTTP header だけで解決したとしない。非同期の受付を 202、状態取得 URL を返す等は [Jobs](../capabilities/jobs.md) を参照。
