# 非同期 Job・公開 Operation

重い処理を同期 request で待たせず、必要なら即座に queue 登録して返す。PostgreSQL + Go では [River](https://riverqueue.com/) が第一候補。DB 更新と enqueue を同一 transaction にできる。TS/Python/Cloudflare では環境に適合する queue を選定する。短時間処理は同期、失われてもよい処理は in-process を検討、durable job は永続 queue、低遅延・高 throughput で別 queue が必要なら Redis/BullMQ 等、複数システム連携は broker、複雑な長期 workflow は engine を検討する。両種 worker を初期から作らない。

River Job の内部 ID、args、試行数、実行予定、エラー、状態型は外部依存が管理する内部実装。対象版の timeout、長時間実行と rescue の挙動を調べ、一定時間の排他を仮定しない。pgx では業務更新と同じ transaction を InsertTx に渡し、commit / rollback の両方を検証する。公開 Operation は別の契約で public_id、対象、status、必要な progress、result、公開可能 error。内部 queue ID/status をそのまま公開しない。永続結果は DB が正本。Redis は一時状態・queue に限り、永続業務データの正本にしない。

非同期処理のある RDB リソースには共通名 `status` を使い、業務意味に応じた値を定義する。Operation の例 pending/running/succeeded/failed、cancelled は必要時。Resource の例 processing/ready/deleting/failed は別の enum 相当。全リソースに同じ状態集合を強制しない。独立 Operation は追跡・進捗・エラー・再試行が必要な場合に導入。単純ならリソース status だけでよい。

API は認可、状態変更、必要な Operation と Job 登録（外部 queue なら outbox 等で送信意図）を transaction で確定して 202 Accepted 等を返し、取得先を示す。UI は TanStack Query で status を polling（終端で停止、適切な interval/backoff）、CLI は wait 等を提供。外部副作用（S3 削除等）は retry、重複、lease timeout、部分成功、順序逆転に耐える。新しい状態を古い job が上書きしない。冪等性、unique、外部の idempotency を使用。worker は workspace と対象の帰属・削除状態を再検証、認可取消後の扱いを ADR。API の実装詳細に依存しない。

Graceful shutdown、timeout、失敗の可視化・再試行・dead letter 相当の運用、trace correlation を定義。実行中 job の停止、重複副作用、失敗後再実行、越境、削除後の再生成防止をテストする。S3 や検索等の重い外部処理もこの仕組みを利用する。
