# Hard Limit / Rate Limit / Quota / Concurrency

サービスを守る Hard Limit（サイズ、件数、出力、最大処理時間等）をまず定義する。Rate Limit は単位時間内、Quota は期間内の量・蓄積容量、Concurrency Limit は同時実行数。混同しない。サービス全体のハード上限を超えられないように、運用者の workspace allocation、その内側で Owner 等が設定する workspace policy、さらに user/service account/resource の制限を必要に応じて設ける。workspace を自由作成できない tenant 型も考慮。最初から全階層を管理画面にしない。

LLM 等は requests/min、tokens/min、出力 token、同時 stream、期間 quota・費用・Storage 等。必要なら開始時に枠を予約し、実使用量で精算、失敗・中断・並行処理で漏れないようにする。課金サービスとは別。数値は対象要件で決める。単一 process limiter は複数 pod の全体上限にならない。Gateway、DB の atomic counter/transaction、Redis 等を本番制約と頻度に応じて採用する。失敗時の fail-open/closed を影響に応じ明示する。

一定期間のリクエスト過多には [HTTP 429](https://www.rfc-editor.org/rfc/rfc6585#section-4) と必要に応じ [Retry-After](https://www.rfc-editor.org/rfc/rfc9110#section-10.2.3)、RFC 9457 に追加した独自の code/params（例 WORKSPACE_RATE_LIMIT_EXCEEDED）。処理期限超過や全体障害を一律に 429 にしない。RateLimit 系のヘッダーは採用時点の [IETF の状態](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/) を確認し確定 RFC と未確定仕様を区別。恒久上限や契約による禁止は適切な別 status/code を定義。UI/CLI は英語 code で分岐し利用者に説明。制限は server で強制し、capability 表示で代用しない。

越境、複数プロセス、境界、reset 時点、並行予約、再試行、計測・ログの個人情報を検証する。観測して調整する。検索、upload、import/export、認証失敗、メール照会等の abuse prevention も対象。
