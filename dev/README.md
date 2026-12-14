# bootstrap 自体の開発・保守文書

ここではキットの判断と検証記録を管理する。新規初期化と既存プロジェクトの改善には [配布入口](../bootstrap/README.md) 以下の文書だけを使い、保守側への依存を作らない。

## 作業の入口

- [保守手順](maintenance.md) と [レビュー手順](review-prompt.md)
- [知識モデルと配布](design/knowledge-model.md)
- [品質と開発運用](design/quality-and-operations.md)
- [技術選定と製品設計](design/technology-and-product.md)

## 設計判断

- [0001 保守検査と原本の境界](adr/0001-maintenance-checks.md)
- [0002 キットの CC0 と利用先のライセンスを分ける](adr/0002-license.md)
- [0003 初期化の判断基準と手順を配布する](adr/0003-distribute-knowledge.md)
- [0004 既存プロジェクトでは診断と合意範囲の改善を分ける](adr/0004-incremental-adoption.md)
- [0005 重要な判断を ADR に残し、TDD と自律コミットで進める](adr/0005-development-workflow.md)
- [0006 品質基準を維持して変更の影響範囲を検証する](adr/0006-quality-and-testing.md)
- [0007 コミットごとの利用文書と大容量資産を管理する](adr/0007-documentation-and-assets.md)
- [0008 作業ごとの worktree・ブランチ命名とマージの完了条件](adr/0008-worktree-integration.md)
- [0009 プロジェクト構成ごとに整形と検査の担当を決める](adr/0009-project-tooling.md)
- [0010 開発用ポートの割り当てと環境の分離](adr/0010-local-resources.md)
- [0011 秘密情報と AI の実験環境を分離する](adr/0011-secrets-and-local-testing.md)
- [0012 本番環境から逆算し Web では Go を第一候補にする](adr/0012-deployment-and-profiles.md)
- [0013 Web と CLI の公開契約を OpenAPI で定義する](adr/0013-public-contracts.md)
- [0014 Go の公開契約と HTTP ルーティングの責務を分ける](adr/0014-go-http-routing.md)
- [0015 Web の業務機能に先立って Workspace と認可境界を設計する](adr/0015-workspace-foundation.md)
- [0016 業務 API の 401 と SPA のログアウト・再認証を統一する](adr/0016-session-transitions.md)
- [0017 PostgreSQL の型の所有境界と行の分離を決める](adr/0017-postgresql-and-isolation.md)
- [0018 列の変更と削除から既存データを守る](adr/0018-migration-safety.md)
- [0019 内部ジョブと公開状態を分け、削除と復元を設計する](adr/0019-jobs-and-data-lifecycle.md)
- [0020 検索の要件と運用負担から検索基盤を選ぶ](adr/0020-search.md)
- [0021 SPA のルートと UI 部品の管理方法を決める](adr/0021-spa-ui.md)
- [0022 利用側の要件と厳格な型検査から OpenAPI 生成器を選ぶ](adr/0022-generated-clients.md)
- [0023 業務操作ごとにキャッシュ更新と完了条件を定める](adr/0023-mutation-hooks.md)
- [0024 閉域 Kubernetes の権限と復旧要件から PostgreSQL の配置を決める](adr/0024-kubernetes-postgresql.md)
- [0025 初回デプロイからサービスの撤収を設計する](adr/0025-decommissioning.md)

## 根拠と検証

- [提供原本の由来と現在の規約との差](research/source-notes.md)
- [保守環境と大容量資産](research/maintenance.md)
- [並列開発・ローカル資源・サービス撤収](research/operations.md)
- [標準・認証・秘密・ストレージ](research/protocols.md)
- [TypeScript・生成器・SPA](research/typescript.md)
- [Go・PostgreSQL・River](research/database.md)
- [技術調査と再評価条件の一覧](research/compatibility.md)
- [評価シナリオ](evaluations/scenarios.md)
- [受け入れ評価と実行結果](evaluations/review-2026-12-14.md)

製品ごとの構成は利用先で再検証する。提供者が明示した好みと相談時の提案を区別し、採否の根拠を ADR と設計に記す。未確定の領域を無理に確定しない。
