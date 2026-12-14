# PostgreSQL・RDB

RDB が必要なら PostgreSQL DEFAULT。Go は [pgx + sqlc](https://docs.sqlc.dev/en/latest/guides/using-go-and-pgx.html) で SQL を管理する。動的な条件や並び順の組み合わせが多く、固定 SQL の保守が難しい箇所に限り query builder を比較する。値はバインドし、列名・ソート方向等は許可リストで選ぶ。Cloudflare D1/Hono、Python、その他の本番制約では環境に適合させる。

## マイグレーション

[列設計と安全な migration](migrations.md) は MUST。リリース後の適用済み履歴は維持し、未リリースでも保持対象のデータを守る。危険なロックや DDL の検査には [Squawk](https://squawkhq.com/) を第一候補にする。

SQL の適用と履歴管理には別途 migration runner を選ぶ。Go では SQL ファイルを binary に埋め込める [Goose](https://github.com/pressly/goose) を第一候補とし、[golang-migrate](https://github.com/golang-migrate/migrate) 等も比較する。ローカルの mise タスクと本番の専用 Job 等から同じ移行を実行できるようにする。実行権限、同時実行の防止、トランザクション外で実行する DDL の扱い、途中失敗時の再開を検証する。[River](jobs.md) 等の依存側の migration との適用順も決める。

## モデルと制約

- 内部主キー・外部キーは整数（PostgreSQL では bigint GENERATED ALWAYS AS IDENTITY を第一候補、Go int64）。公開する必要があり内部 ID を出さないレコードは public_id（UNIQUE、NOT NULL、変更しない）を持つ。API 境界は public_id、DB 内部・worker payload は内部 ID。slug は指示がなければ作らない。
- 公開 ID は API 側で暗号学的乱数により生成。長さ14、文字集合 `123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz` を正とする（指定された 0/O/I/l 等を避ける意図）。言語別の unbiased 生成、衝突時の限定 retry、DB UNIQUE。認可の代替にしない。
- 原則 NOT NULL。NULL が意味を持つ場合のみ使用。意味のない空文字、ゼロ値、epoch で埋めない。DEFAULT は業務上意味があるもののみ。
- 自作スキーマでは PostgreSQL ENUM は使用禁止（ORM 生成も含む）。外部依存自身が管理する内部スキーマはすべて例外。River 等の内部型を業務列には使わない。TEXT + 名前付き CHECK 制約で許容値を明記する。アプリ側の enum 相当は可。
- JSON は原則 JSONB。トップレベルの型を CHECK で制約する（object/array/null 等）。SQL NULL と JSON null を区別。複雑怪奇な CHECK を作らず、参照・検索・制約・更新が必要な値は通常カラム／関連表にする。
- 所有・親子関係は FK、unique、必要なら workspace を含む複合 FK で保証。所有関係の cascade はライフサイクルが一致する場合に限る。ユーザー削除は要件に合わせ、無条件の物理削除禁止にしない（[削除](data-lifecycle.md)）。
- 時点は timestamptz、UTC 基準、API RFC 3339、表示は利用者のタイムゾーン。日付のみ（date）・地域時刻・時点を区別する。

```sql
status text NOT NULL CONSTRAINT task_status_check CHECK (status IN ('pending', 'running', 'succeeded', 'failed')),
metadata jsonb NOT NULL DEFAULT '{}'::jsonb CONSTRAINT task_metadata_check CHECK (jsonb_typeof(metadata) = 'object'),
tags jsonb NOT NULL DEFAULT '[]'::jsonb CONSTRAINT task_tags_check CHECK (jsonb_typeof(tags) = 'array'),
result jsonb NOT NULL DEFAULT 'null'::jsonb CONSTRAINT task_result_check CHECK (jsonb_typeof(result) IN ('object', 'null'))
```

TS の public ID 参考：

```ts
import { customAlphabet } from "nanoid";

const nanoid = customAlphabet("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz", 14);
```

## Row Level Security（RLS）の判断

Workspace の設計時に、分離対象、漏えい時の影響、DB に接続する主体、本番の権限・接続方式を確認し、[RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) の採否を理由とともに提案する。閉域かどうかだけでは判断しない。

| 利用状況                                                  | 推奨                                                     |
| --------------------------------------------------------- | -------------------------------------------------------- |
| 単一ユーザー、単一組織で行ごとの分離が不要、テナント別 DB | 優先度は低い。接続先の取り違えや組織内の権限差は別途防ぐ |
| 部署間の分離、個人とグループの混在                        | データの機密性、共有範囲、アクセス経路に応じて検討する   |
| 独立した複数企業が同じテーブルを共有                      | 多層防御として強く推奨する                               |
| Supabase 等でクライアントが公開テーブルを直接操作         | 原則採用。利用者ごとのポリシーを公開前に検証する         |

採否を問わず、[アプリ側の認可](workspace.md)、Workspace を指定した SQL、越境テストを維持する。採用時は次も確認する。

- 実行ロールを所有者・移行ロールから分け、superuser や BYPASSRLS を与えない。所有者は通常ポリシーを迂回する。読み取り対象と書き込み後の行をそれぞれ制限する。
- プール接続で認可済みの Workspace を DB に渡す場合、同一トランザクション内で [SET LOCAL](https://www.postgresql.org/docs/current/sql-set.html) 等を使う。クライアントが任意に設定できる値を認可根拠にしない。
- Worker や保守処理の対象と権限も決める。本番相当の実行ロールで、対象未設定、他 Workspace の読み書き、所属の付け替え、commit・rollback 後の接続再利用を実 DB で検証する。

## テストと運用

実 migration 適用後の実 DB で SELECT、業務上重要な cascade / restrict、UNIQUE・冪等性、CHECK、越境制約を検証する。全 column や通常 index の存在・schema の逐語一致だけをテストしない。migration が作られてから適用後の test を追加する。SQL injection を防ぐ parameter binding、pool、context、transaction、deadline、query 計測。実際の schema・migration・生成 SQL を同期する。バックアップ・復元演習は [復元](../deployment/backup-restore.md)。
