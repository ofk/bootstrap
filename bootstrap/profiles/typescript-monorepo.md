# TypeScript モノレポ（条件付き）

Cloudflare Workers、Yjs の多用、JS 共有に利点がある場合に選択。API は Hono（OpenAPI を生成できる方式）、SPA は React Router、pnpm workspace を優先。Turbo は必要な場合のみ。Cloudflare なら D1/R2/Queues 等、その他は PostgreSQL、必要なら Drizzle 等を調査する。Go の River を無理に持ち込まない。RDB durable job / Redis + BullMQ interactive job は適合する場合の候補であり、両方を必ず導入しない。

`apps/*` は言語・Turbo 管理を問わず独立した実行・デプロイ単位。apps/api、apps/web、apps/worker、apps/cli 等は必要なものだけ。apps 間の直接 import と packages から apps への import を禁止。`packages/*` は共有価値がある責務だけ、依存は基盤側へ向ける。UI 専用 package は server/DB package に依存しない。DB package は UI/HTTP/queue 固有の都合に依存しない。apps/web は generated client を使い DB/queue に直接アクセスしない。shadcn/ui は packages/ui（生成・取得ソースと自作を分離）。

API は認証・認可・入力・応答契約を担当し、DB 層を介して永続化する。長時間処理は request に抱え込まない。worker は API 実装に依存させず、永続結果は DB に残す。Drizzle 等を使う場合は schema 変更時に [migration](../capabilities/migrations.md) も更新する。原本にある durable worker と interactive worker の分割は別々の配送要件がある場合だけ検討する。

共有 package を追加するのは依存方向・責務を改善する場合のみ。公開入口は named export を基本とし、既存慣例に応じて barrel（export * 等）を検討するが意図しない公開は禁止。内部だけのコードを公開 file から分離し relative import、外部 consumer のない subpath export を追加しない。

root package.json の version が単一の製品バージョン。パッケージの個別 version を独立に管理しない。pnpm filter、workspace dependency graph により変更検証。詳細は [TypeScript 品質](../languages/typescript/README.md)。提供されている Oxc 設定はこの構成を出発点にしている。
