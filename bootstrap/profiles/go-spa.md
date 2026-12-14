# Go + SPA（Web の標準）

API は初期構成から Go + Huma + chi。Huma の型と操作定義から [OpenAPI](../contracts/http-api.md) を再現可能に生成し、実装とともに契約を更新する。chi に業務 API、health、必要な認証 callback・metrics、SPA 配信をまとめ、経路ごとの middleware と [404・405](../contracts/http-runtime.md) を統一する。

[PostgreSQL](../capabilities/postgresql.md) を使う場合は pgx + sqlc、さらに永続的な非同期処理が必要なら [River](../capabilities/jobs.md) が第一候補。SPA は [React Router](../frontend/spa-ui.md)、[OpenAPI の生成クライアント](../frontend/api-query.md) で接続。認証、Storage、DB は本番先に適応する。

ルートに api/、web/、worker/（必要時）、cli/（必要時）、docs/、dev/、VERSION、mise.toml、AGENTS.md。apps/・packages/ を機械的に導入しない。Web の UI・型等は web/ 内に配置する。API と Worker が共有する Go のロジックが実際にある場合は Go module と internal/ の可視性を利用し、自然な依存方向を設計する。内部構造は Go の慣例に合わせる。実行単位間の実装詳細への依存を避け、HTTP や DB 契約を用いる。

本番は SPA build を Go binary に `go:embed` して同一 origin から配信するのが原則。go:embed は親ディレクトリを参照できないため、module 配置を工夫するか build task で web/build/client を api 側の embed 対象へコピーする。生成先・除外・build 順を定義。開発は Vite dev server + /api proxy、Go は独立して起動し embed を不要にする。`mise run dev` で API・Vite と採用した DB、migration、Worker 等をまとめて扱う。

`/api/` と `/api` は backend 所有。SPA fallback は API の 404 や静的 asset の 404 を HTML に変えない。CDN 分離はデプロイ先に適合するなら可。VERSION を埋め込み、App-Version ヘッダーを返す。参照：[HTTP 運用](../contracts/http-runtime.md)、[互換性](../contracts/client-compatibility.md)、[Go 品質](../languages/go/README.md)。
