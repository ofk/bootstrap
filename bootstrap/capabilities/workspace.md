# Workspace・Membership・認可（Web 必須 Foundation）

Web サービスでは Workspace を必ず設計・実装する。認可とデータ所有権は後付けしない。Tenant 型（group workspace のみ、作成権限が運用者に限定される場合あり）か一般サービス型（個人 + group）を製品要件で選ぶ。共通の Workspace model を用い、個人型が不要なら kind を無理に追加しない。業務資源の所有主体は原則 Workspace。User preference 等の個人情報は例外として明示する。

## 最小モデル

users（内部 int ID、public_id、外部認証 identity、email）、workspaces（内部 ID、public_id、name、必要なら kind）、workspace_members（workspace_id、user_id、role、unique）、必要な pending email grant（workspace_id、email、role、発行主体、期限、取消/消費）。名称は参考。個人 workspace の自動作成と一意性、group の owner、作成権限、workspace 間の所属関係を定義する。個人 workspace は原則本人のみ、共同編集が必要なら要件を確認する。

## メールアドレスによる追加

管理 GUI で email と Role を入力して参加許可する。招待メール、招待リンク、承認フロー、再送機能は不要。登録済みで信頼できる一意の identity と照合できるなら即 Membership 追加。未知 user は pending grant を保存し、確認済みメールで正規ログインした時に transaction で一度だけ消費して追加。照合の曖昧さ・競合は拒否または人間の確認。email を永続主キーにしない。既存 Membership は内部 ID に紐付け、メール変更や再利用で別人へ権限を移さない。

登録の有無をレスポンス・エラー差で不要に公開しない。メンバー一覧からの推測も評価し、照会の悪用対策（管理権限、rate limit、必要な表示のみ）を講じる。grant は取消・期限・再発行・監査、重複防止。既存 user に同意なしで追加する仕様を製品とプライバシー要件で確認する（公開サービスで必要なら将来招待フローを再検討）。

## Role / Capabilities

固定 Role の第一候補は Owner、Admin、Member、必要なら Viewer。Role → Capability（例 workspace.read、workspace.update、members.manage、projects.create）の mapping をコードで管理。動的 Role エンジンは不要。Owner のみ所有権・削除など重大操作、Admin は委任された管理、Member は業務操作、Viewer は読み取りの例。実際の matrix を設計・テスト。最後の Owner の削除/降格不可、競合時も保証。Admin が自分の許可範囲を超える Role を付与できない。個人型でメンバー追加を禁止する場合は server で強制。

API は Role と実際の capabilities を返す。UI は Role 名の分岐を各所で書かず capability を共通判定。サーバーは各 request で現在の権限を検証し、古い UI の表示や client supplied capabilities を信頼しない。Feature availability・契約 Entitlement を effective capabilities に反映できるが内部責務は別。Quota は実行時に検査する。権限不足・変更、異なる actor/scope を一貫して処理する。

## 全境界とテスト

DB query に workspace scope と親子の所属を含める。Storage key、Worker payload、検索 query/aggregation、cache key、監査、CLI に同一境界を適用する。Service Account は workspace/resource scope を持つ。PostgreSQL では設計時にテナント間の分離要件と本番のアクセス経路から [RLS の採否](postgresql.md#row-level-securityrlsの判断) を提案する。別 workspace の公開 ID を知る攻撃、URL parent と child の不一致、取得/変更/削除/一覧/件数/検索/ファイル/worker 越境、Membership 取消、権限変更、最後の Owner、競合、未知メールの参加・取消をテストする。存在漏えいを避ける error policy を定義。UI 非表示は認可ではない。

UI の基本は workspace switcher、sidebar、breadcrumb、メンバーと設定、capability に応じた表示。ローカルには複数 workspace、複数 role、外部 user、未登録 user を用意する。
