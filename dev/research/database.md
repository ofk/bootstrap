# DB・非同期・Go で確認した境界（2026-12-14）

再現の目的は利用先で何を検証するかを絞ること。以下のバージョンを製品へ強制しない。macOS arm64、Go 1.27.4。架空データ、TCP を無効にした一時 PostgreSQL 18.6 で実施。

## 既存値と制約

[ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) のロックと依存関係、[CHECK と NULL](https://www.postgresql.org/docs/current/ddl-constraints.html)、[Squawk の改名検査](https://squawkhq.com/docs/renaming-column)、[段階的に旧列の利用を止める例](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) を確認。

- label を title に RENAME して値を読めることを確認し rollback。次に新列追加、既存行コピー、旧列だけ更新を実行。件数は不変でも `WHERE label IS DISTINCT FROM title` は1件。再同期後に0件。新列に NOT NULL を設定し、pg_dump -Fc と pg_restore で別の空 DB へ復元、新旧値と job 1件を確認。旧列 DROP 後の旧 SQL はエラー、新列は更新後の値を返す。これは旧 writer の模擬で、多重書き込みの負荷試験ではない。
- status の TEXT と metadata の JSONB に名前付き CHECK を設定。不正な状態と配列の挿入を拒否した。Squawk 2.75.0 で RENAME COLUMN と DROP COLUMN を含む SQL は終了値1。renaming-column、ban-drop-column、ロック待ち等を検出。lint では値の保存を証明できない。
- [River のトランザクション](https://riverqueue.com/docs/transactional-enqueueing) を v0.51.2、riverpgxv5、pgx v5.13.0 で検証。rivermigrate の適用後、業務 INSERT と InsertTx を同じ tx で実行。rollback で双方0件、commit で双方1件。[公式 migration](https://github.com/riverqueue/river/blob/v0.51.2/riverdriver/riverpgxv5/migration/main/002_initial_schema.up.sql) の river_job_state は pg_type.typtype=e。外部所有の扱いは [ADR 0017](../adr/0017-postgresql-and-isolation.md)。
- [Huma](https://huma.rocks/features/response-errors/) v2.41.0 と chi v5.5.0 の httptest で Error409Conflict は 409、application/problem+json、status・title・detail を返し、独自 code/params はなかった。OpenAPI の JSON 出力と [embed](https://pkg.go.dev/embed) の package 下の HTML 読み込みも確認。

DB・driver・runner・生成器・本番権限・データ量・ロールアウト方式が変わったら、旧版からの移行、制約、ロック時間、復元を再検査する。sqlc の生成 SQL、拡張可否、River の実 worker の再試行・停止、PITR、Huma の独自エラーと validation の情報除去は利用先で検証する。

## Huma と chi のルーティング

同じ Go、Huma、chi の版で [Huma のグループ](https://huma.rocks/features/groups/) とルーターの担当を比較した。httptest の通常 GET は ServeMux と chi の双方で 200 JSON、操作内の 404 は Problem Details、未登録パスの 404 は text/plain。GET だけを登録したパスの HEAD は ServeMux が 200、chi が 405。不許可メソッドの 405 の本文は前者が text/plain、後者は空だった。

[chi](https://github.com/go-chi/chi) の NotFound と MethodNotAllowed で業務 API の応答を統一できるが、独自の 405 では Allow が自動付与されなかった。[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.6) に従い実際の許可メソッドを返す。ルーター・middleware・運用経路を変更したら HEAD、OPTIONS、Allow、SPA fallback を再検証する。

## 移行と分離の確認

- [Goose](https://github.com/pressly/goose) では SQL ファイルを embed.FS から適用できる。履歴の作成や修正には書き込み可能なファイルが必要。[golang-migrate](https://github.com/golang-migrate/migrate) も CLI と Go から利用できる。今回の比較は仕様まで。製品の SQL、実行ロール、複数 Pod による競合、途中失敗、依存側の移行順で再評価する。
- [RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) を有効にした共有テーブルに Workspace ごとに1行ずつ用意した。所有者とは別の NOSUPERUSER・NOBYPASSRLS ロールに SELECT・INSERT・UPDATE を付与。USING と WITH CHECK で対象行の所属を `NULLIF(current_setting('app.workspace', true), '')` と比較した。
- PostgreSQL 18.6、TCP 無効の一時 DB で同じ接続を再利用した。未設定時は0行、[SET LOCAL](https://www.postgresql.org/docs/current/sql-set.html) で指定した Workspace の1行だけが見えた。他方への所属変更と他方への追加は権限エラー。COMMIT 後と ROLLBACK 後は再び0行。これは信頼する API が認可後に値を設定する例。接続者自身が任意の値を設定できる構成の認可は保証しない。実際の pool・Worker・直接接続の認証情報は未検証。

## 検索

[pg_trgm](https://www.postgresql.org/docs/current/pgtrgm.html) は [公式の追加モジュール](https://www.postgresql.org/docs/current/contrib.html)。上記の一時 DB で CREATE EXTENSION に成功し版は 1.6。マネージド環境の提供・権限や日本語の検索性能は未確認。抽出できる trigram が少ない語は索引の効果に注意する。

[PGroonga の更新](https://pgroonga.github.io/upgrade/) では互換性により索引再構築を要する。外部拡張は配布イメージと復元先の確保も含めて比較する。[OpenSearch の kuromoji](https://docs.opensearch.org/latest/analyzers/language-analyzers/kuromoji/) も解析プラグインの提供を確認する。検索語やデータ分布、言語、更新頻度が変わったら品質・負荷・越境防止・再構築時間を実測する。今回は製品データでの比較はしていない。
