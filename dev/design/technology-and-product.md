# 技術選定・製品設計の背景

ここには、配布規範の要約ではなく選択の理由と、どこまで確定しているかを残す。利用先には配布文書から必要な知識を具体化する。

## 本番から逆算する理由

「脳に収まるコードの書き方」で触れられたデプロイファーストの発想を採用。本番の制約が DB、認証、Storage、ジョブ、ネットワーク、開発環境を左右する。指定なしでは閉域 Kubernetes を第一候補にするのは、実際に想定する環境に制約があるため。選択は固定しない。AWS は managed services、Cloudflare は ecosystem 内に閉じるのが合理的。共同編集などで状態を共有する場合は Durable Objects も候補。

閉域 Kubernetes は [namespace の権限を前提に設計する](../adr/0024-kubernetes-postgresql.md)。マネージド PostgreSQL、基盤提供の DB、利用を委譲された CloudNativePG を順に検討する。停止を許容する自前構成は単一 StatefulSet と PVC、別の障害範囲へのバックアップが基本。Operator の新設は基盤の権限と運用体制次第。S3 権限がなければ直接 PV、認証は Dex/OAuth2 Proxy や Entra ID 等。

Go+SPA は一つの binary に埋め込めて取り回しがよい。Go のフラットな api/web/worker/cli は TS の共有 packages を無理に作らないため。Go の自然な internal/module は許容。Yjs の利用や Cloudflare runtime では TS + Hono が合理的な場合がある。Python は固有のライブラリ等が必要な稀な場合だけ FastAPI。Rust は Wasm 等の選択肢、GUI はまだ経験に基づく固定方針がないので未定。CLI は AI の自動利用と人間の操作の両方に便利で、大きな Web サービスから自然に生まれる。Web と共通の公開 API を使う。

## 所有・認証・認可

Workspace を Web の必須土台にする理由は、データ帰属と認可の後付けが高コストだから。Tenant 型と個人＋グループ型を共通モデルで扱える。ユーザーは、招待メール、招待承認等の大きな機構を不要と考えている。メールによる事前参加許可・既存 user の即追加・未知 user の初回ログイン時追加が第一案。登録有無の照会を避けたいという懸念があるため、共通応答、権限、rate limit、一覧の推測可能性を明記した。email は恒久 identity ではない。期限・取消・確認済み email・同時追加の安全性は相談中に提案した具体化であり、製品のプライバシー要件によって変更できる。

Role と Capability を分け、UI の role 分岐をなくす。固定 Role の具体的 matrix（Owner/Admin/Member/Viewer）は実例で、すべての製品に同じものを強制しない。server による認可が正。最後の owner と付与権限の不変条件は安全上必要。[RLS の推奨](../../bootstrap/capabilities/postgresql.md) は分離対象と DB の公開範囲に依存する。単一主体では優先度が低く、企業間で共有するテーブルでは強く推奨し、クライアントがテーブルを直接操作する構成では原則採用する。Feature flags は UI へ effective capabilities として統合できるが、認可・契約・機能 availability・quota は内部責務を分ける。

[業務 API の 401](../adr/0016-session-transitions.md) は自前の認証必須操作で再認証が必要なことを表す。ログイン済みの SPA ではこの契約を使い、HTTP client から共通の認証処理へ失効を一度だけ伝える。明示的ログアウトではサーバー側の失効後にページ全体を遷移させる。入力中の失効では root が業務画面を隠し、利用者に理由と未保存の影響を伝えてから再ログインに進む。認証に関する遷移をバージョン更新より優先する。

Service Account は継続的な AI/CLI 利用を見越して標準化する。Credential を分け最大2有効キーで rotation、有効期限・resource scope・失効。人間の CLI 認証は正規 IdP の OAuth を経由、Proxy の refresh token を払い出さない。ブラウザ有りは PKCE、headless は device flow を採用時に検証。単体 CLI にまで Web の Service Account を持ち込まない。

## データと API

PostgreSQL は第一選択。Go では pgx/sqlc で SQL を直接管理する。適用履歴の管理は SQL を埋め込める Goose、危険な DDL の検出は Squawk を優先する。自作 PostgreSQL ENUM は運用が難しかった経験から禁止、TEXT と名前付き CHECK。[外部依存の内部型](../adr/0017-postgresql-and-isolation.md) は例外。[列の設計・段階移行](../adr/0018-migration-safety.md) で保持対象を守る。JSONB は型の CHECK、過剰な複雑さは不要。内部整数 ID と public_id を分離し、指定の読み違えにくい alphabet と14文字を共通仕様にした。slug は原則不要。bigint、UNIQUE、collision retry 等は安全な具体化。NOT NULL は原則、NULL が意味を持つときは許容。UTC・timestamptz・RFC 3339 を採用。

業務 API はネットワークによって PUT/DELETE が制限される想定から GET/POST に限定。GET resource と POST verb を統一し、親階層を省略しない。Web/API/S3 の path の対応は理解しやすさが目的。cursor pagination は可変件数、全件は構造上上限がある場合のみ。既定50/max100を標準案とし、負荷に応じて小さくできる。RFC 9457 と Huma の相性から Problem Details、英語 code/detail/params、UI 日本語。OpenAPI が言語間契約。エラー拡張フィールドは RFC の必須項目ではない。

Go では実装を通じて仕様が具体化するため [Huma](../adr/0014-go-http-routing.md) の操作定義から OpenAPI を生成する。認証 callback・health・静的配信も扱うので、初期段階から chi を併用し、未登録パスと不許可メソッドの応答も統一する。SPA と API が URL を共有するため `/api/` 全体を backend が所有する。CloudFront 等で backend と static hosting を分離できる。/api/v1 は公開業務 API、health/auth は別。すべてを codegen に入れると client が不要な運用 endpoint に依存するため、実際の client contract に限定する（logout 等は必要に応じ含む）。health の path と text/plain は提案したローカル規約で、全世界の標準ではない。

## 非同期とファイル

PostgreSQL + River は DB 更新と job 登録を同一 transaction で行える点が魅力。内部 Job と公開 Operation は目的が違うので分離。resource status と operation status の値は別でよい。status の名前を標準化したのは外部に処理状況を表すため。重い S3 削除等は job、SSE/LLM stream は目的が異なり一律 timeout/queue に押し込めない。TS 元プロジェクトの DB polling + BullMQ の使い分けは選定例として保存したが標準に強制しない。

S3 二段階 upload は転送と業務 API を分ける。一時 bucket 24h lifecycle、key を渡し永続 copy、client の Content-Type を信頼しない。通常は署名付き PUT、受信時のサイズ制限には署名付き POST、大容量には転送とコピーの両方で multipart を検討する。signed PUT の再利用/上書き、検証後の置換、削除時の旧 object、孤児を扱う必要がある。PV では外部 S3 互換 server を自作せず必要な契約のみ実装する案。削除は soft delete に逃げず最終物理削除。User/Workspace も対象。ただし監査や backup の保持とは整合が必要。

[検索基盤](../adr/0020-search.md) は用途で選ぶ。一覧やフィルタは PostgreSQL、部分一致の性能改善は pg_trgm、本格的な日本語検索は OpenSearch を優先する。外部 DB 拡張はメジャー更新や復元にも影響するため、利用可能性と明確な利点を確認してから選ぶ。正本から再構築できる projection と job、共有 index の越境を防ぐ。課金は Stripe、通知は未定、国際化は Web/GUI の必要時だけ。CLI は英語。Import/export は将来の job + storage pattern、SBOM/署名は未定。

## SPA の UX と技術選択

[React Router Framework Mode](../adr/0021-spa-ui.md)（ssr: false）を好みとして維持。レイアウト変更がファイル名や URL に波及しないよう、routes.ts の明示定義を優先する。shadcn preset は個人的な好み（Base UI / Nova / Neutral / Noto Sans / Tabler Icons / Small radius）で変更可能。プロトタイプでは配置を優先し取得ソースを手編集しない。画面が固まれば部品単位で自作管理への移行を検討できる。独自デザインより既存 layout。SmartHR の文言、Refactoring UI の border を使いすぎない思想の URL を利用先にも残す。TanStack Query/Form/Table は対応する用途で第一候補。Base UI の Dialog と Toast を使い、複数モーダルの状態、呼び出し、結果は overlay-kit にまとめる。

[利用側の要件](../adr/0022-generated-clients.md) で生成器を選ぶ。型付き Query Key と通常取得・更新・無限取得の options、複数の異なる結果型を保つ Suspense の並行取得、TanStack Form の入力に使える Zod schema を同じ OpenAPI から得る。[実測結果](../research/typescript.md) から Kubb を第一候補とし、生成物も含めて型検査を行う。バックエンド・Web の型を直接共有しない。生成 schema ですべての業務 validation が共有できるわけではない。

[業務 hook](../adr/0023-mutation-hooks.md) は複数の画面から同じ更新を呼んだときの整合性を担う。読む側は生成 options を直接組み合わせ、書く側は操作ごとに更新対象と完了条件を決める。認証と version 判定は HTTP client に集約する。QueryCache と MutationCache で API の code/params を日本語の通知に変換し、画面に合わせた変更や抑制を型付き meta で受け付ける。

VERSION は製品ごとに一つ。未リリースは1.0.0固定。捨てられる試験データのための互換性維持は不要だが、保持対象を無断で破棄しない。SPA のリロードお願いを減らすのが主目的。互換な差異なら次の遷移で full navigation、非互換なら dialog。CLI は notice/失敗。SemVer だけでは実際の wire 互換性を保証できないのでリリース時の契約が必要。App-Version request/response 共通化、HMR と自動 build ID、ローリングデプロイ等は提案した補完事項。
