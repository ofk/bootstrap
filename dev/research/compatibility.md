# 技術調査と再評価の台帳

2026-12-14 に選定時の仮説のうち、採否や品質に影響するものを確認した。現行の選定は [開発ツール](../adr/0009-project-tooling.md)、[Go の HTTP 処理](../adr/0014-go-http-routing.md)、[データ分離](../adr/0017-postgresql-and-isolation.md)、[移行](../adr/0018-migration-safety.md)、[検索](../adr/0020-search.md)、[SPA](../adr/0021-spa-ui.md)、[生成器](../adr/0022-generated-clients.md)、[DB の配置](../adr/0024-kubernetes-postgresql.md) を参照する。版を固定するのはこのリポジトリの保守環境だけ。製品では利用時の公式仕様と実際の構成で再検証する。

- [保守ツール・Git LFS](maintenance.md)
- [並列開発・ローカル資源・サービス撤収](operations.md)
- [TypeScript・生成器の比較・Oxc・SPA](typescript.md)
- [Go・Huma・River・PostgreSQL と migration](database.md)
- [認証・秘密・Storage・標準化状況](protocols.md)

## 選定時の仮説と次回確認項目

以下は選定時の仮説と再評価の観点。上記の実測を優先する。外部リンクの全件疎通や未採用機能の選定は行っていない。

| 論点            | 選定の出発点                                                    | 確認と再評価条件                                                                                                                                                                              |
| --------------- | --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| API 生成器      | TanStack Query / Form の要件から Kubb を優先                    | [利用例と実測](typescript.md) で更新・無限取得・並行取得の options と Zod、型推論、生成物の厳格な検査、異常応答を再確認。Hey API・Orval 等も同条件で比較                                      |
| React Router    | Framework Mode、ssr:false、明示的な routes.ts                   | [SPA](https://reactrouter.com/how-to/spa) と [ルート設定](https://reactrouter.com/start/framework/routing) の prerender、layout・prefix、生成型、配信先を確認                                 |
| モーダルと通知  | Base UI と overlay-kit                                          | フォーカス、複数起動、取消・遷移時の待機解除、Toast とフォームエラーの重複を確認                                                                                                              |
| shadcn          | Base UI/Nova/Neutral/Noto Sans/Tabler/Small                     | 現行 CLI preset と生成 directory、theme、formatter の挙動。好みが変更されたら更新。[公式](https://ui.shadcn.com/)                                                                             |
| Oxc             | 実際のモノレポで採用された JSON + policy                        | 原本に tool version は明記されていない。schema/ルール/category/tsgolint/TS 互換、warn exit、overrides、整形順序を実測。[Oxc](https://oxc.rs/)                                                 |
| coverage        | V8 と Istanbul ignore next が元資料の選択                       | Vitest/provider の採用版が実際に認識するか、line/branch 除外範囲を確認。別 provider の形式を混同しない                                                                                        |
| Go embed        | 親 directory の参照不可                                         | [embed](https://pkg.go.dev/embed) と module/build 配置、dev/build で実測。CDN 配信では embed 不要の場合もある                                                                                 |
| Huma error      | RFC 9457 の相性                                                 | [Huma](https://huma.rocks/) の現行実装と HTTP content-type、code/params 拡張、OpenAPI generation を確認                                                                                       |
| River           | pgx transaction 内 enqueue                                      | [River](https://riverqueue.com/) の version、retry・lease、停止、job 移行、DB adapter を確認                                                                                                  |
| Migration       | Go は Goose を優先、PostgreSQL lint は Squawk                   | [DB 調査](database.md) の危険 DDL、履歴・同時実行、失敗時の再開、既存データの照合と復旧を確認                                                                                                 |
| PostgreSQL RLS  | 分離要件と DB へのアクセス経路で決定                            | [実行ロールとポリシー](database.md) を確認。接続プール、共有範囲、Worker やテナント構成の変更時に再検証                                                                                       |
| Kubernetes      | namespace の権限を前提に構成を選ぶ                              | [CNPG と運用境界](operations.md) を確認。基盤提供の変更、Kubernetes 版、ストレージ、復旧要件で再選定                                                                                          |
| S3 upload       | 署名付き PUT、一時領域の 24h lifecycle、検証後コピー            | [転送契約](protocols.md) の再利用、上書き、metadata、サイズ、署名付き POST・multipart の必要性を確認                                                                                          |
| AWS emulator    | 必要な API ごとに都度選定                                       | [候補と制約](protocols.md) のライセンス、保守状況、拒否・失敗時の差、IAM 等の未検証範囲を確認                                                                                                 |
| Dex/Proxy       | Dex と OAuth2 Proxy の組合せ、CLI device flow                   | [Dex](https://dexidp.io/)、[OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/) の version/connector、device grant、refresh、proxy header、CLI audience を検証                        |
| 監査            | ECS 参考 + OTel、OCSF も候補                                    | [ECS](https://www.elastic.co/guide/en/ecs/current/ecs-reference.html)・[OCSF](https://schema.ocsf.io/) の現行 field と taxonomy。完全準拠を称するなら schema 検証。独立保管・retention の要件 |
| Idempotency-Key | 標準化中の仕様を候補                                            | [IETF HTTPAPI WG](https://datatracker.ietf.org/wg/httpapi/documents/) で RFC/Internet-Draft 状態、header syntax、scope/expiry/error を確認                                                    |
| RateLimit       | 標準化中の RateLimit / RateLimit-Policy を候補                  | 同 WG で現行仕様を確認。429/Retry-After と合わせる。草案を確定 RFC としない                                                                                                                   |
| 検索            | PostgreSQL、部分一致改善は pg_trgm、本格検索は OpenSearch       | [言語・品質・負荷と拡張の運用条件](database.md) を評価。DB 更新や復元先の変更時にも確認                                                                                                       |
| ローカルツール  | mise、Git 標準 hook、TS モノレポは Oxfmt、他の共通文書は dprint | [保守検証](maintenance.md)・[Oxfmt](typescript.md) を参考に対象重複、整形の冪等性、既存 hook と部分 stage、SOPS exec-env を確認                                                               |
| Python          | uv・Ruff・ty                                                    | [型診断と未注釈の分担](maintenance.md) を採用版と実際の依存で確認                                                                                                                             |
| UI デザイン参照 | SmartHR と Tailwind 作者の border を多用しない思想              | [SmartHR](https://smarthr.design/products/contents/ui-text/app-writing/)、[Refactoring UI](https://refactoringui.com/)。元ブログ記事の正確な URL は未特定なので公式資料から確認して追記       |
| DHH と CLI      | 大きな Web サービスを agent accessible にする発想               | DHH の記事・Basecamp CLI/Skill の正確な出典は保守時確認。CLI が必要な理由は製品要件で判断し、すべての Web に強制しない                                                                        |

確定した標準の入口： [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457)、[RFC 3339](https://www.rfc-editor.org/rfc/rfc3339)、[RFC 8252](https://www.rfc-editor.org/rfc/rfc8252)、[RFC 8628](https://www.rfc-editor.org/rfc/rfc8628)、[RFC 9700](https://www.rfc-editor.org/rfc/rfc9700)、[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)、[W3C Trace Context](https://www.w3.org/TR/trace-context/)、[OpenTelemetry](https://opentelemetry.io/docs/specs/otel/)、[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)。採用時は更新・適用範囲を確認する。

## 未確定／製品ごとに判断

監査イベントの完全 schema と retention、role matrix・招待 privacy、Quota 数値・アルゴリズム、Idempotency の保存期限、認証 provider ごとの実装、製品ごとの migration runner と実行手順、DB/Storage の RPO/RTO、API version compatibility の厳密な契約、Go の具体 lint 設定、Rust/Python の具体設定、CLI framework、GUI/Mobile、通知、SBOM/署名。未定を欠損扱いして架空の実装を固定しない。
