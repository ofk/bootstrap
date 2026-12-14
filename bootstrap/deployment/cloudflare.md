# Cloudflare

Workers など Cloudflare runtime が本番なら TypeScript + Hono を第一候補。D1/R2/Queues 等、Cloudflare ecosystem 内で閉じることを優先。共同編集やリアルタイム通信で接続間の状態共有が必要なら [Durable Objects](https://developers.cloudflare.com/durable-objects/) も候補。Google/GitHub 等の IdP を採用要件に応じて決める。認証を自作しない。PostgreSQL/Go/River の実装を強制しないが Workspace・認可・公開 API・監査・status・冪等性・削除・バックアップの意図は維持。

Wrangler 等でローカル開発。runtime/compatibility date、DB/queue の transaction・retry・durability、storage signed PUT、CPU/stream limits 等は採用時に確認する。D1 は [batch](https://developers.cloudflare.com/d1/worker-api/d1-database/) 内の SQL を一つの transaction として扱えるが、Queues 送信や R2 操作は含まれない。必要なら同じ batch に outbox を保存し、送信再試行と [重複配送](https://developers.cloudflare.com/queues/reference/delivery-guarantees/) に耐える。R2/Queues 等の契約に適応する。SPA 配信/Workers routing は /api 所有境界を維持。プラットフォーム Secrets、logs/metrics/traces、バックアップ機能を活用し実復元演習を行う。Cloudflare CDN だけの利用では TS stack を必須にしない。
