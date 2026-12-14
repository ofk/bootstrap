# 知識索引

既存案件は [診断と段階的な改善](existing.md) で範囲を決める。共通の開発方針から読み始め、用途や本番環境に応じて必要な項目を選ぶ。

## 全プロジェクト

- [開発原則](core/principles.md)
- [AI・ADR・Git](core/workflow.md)
- [品質・テスト](core/quality-testing.md)
- [文書・言語](core/documentation.md)
- [設定・セキュリティ](core/security.md)
- [リリース](core/release.md)

## 全プロジェクトの開発環境

- [mise・hooks](development/tooling.md)
- [ローカル環境](development/local.md)
- [worktree と統合](development/worktrees.md)
- [ポートと資源の分離](development/local-resources.md)

## Web サービスの選定

- [プロファイル選定](profiles/selection.md)
- [Go SPA](profiles/go-spa.md)
- [TS モノレポ](profiles/typescript-monorepo.md)
- [Python SPA](profiles/python-spa.md)

## デプロイ先

- [選定・運用](deployment/selection.md)
- [サービス撤収](deployment/decommissioning.md)
- [Kubernetes](deployment/kubernetes.md)
- [AWS](deployment/aws.md)
- [Cloudflare](deployment/cloudflare.md)

## Web/API/Worker

- [HTTP API](contracts/http-api.md)
- [HTTP 運用](contracts/http-runtime.md)
- [互換性](contracts/client-compatibility.md)
- [非同期処理](capabilities/jobs.md)
- [Observability](deployment/observability.md)

## Web の土台

- [認証](capabilities/authentication.md)
- [Workspace・認可](capabilities/workspace.md)
- [監査](capabilities/audit.md)
- [Service Account](capabilities/service-accounts.md)
- [制限](capabilities/limits.md)
- [削除](capabilities/data-lifecycle.md)

## DB・ファイル・検索

- [RDB の移行](capabilities/migrations.md)
- [PostgreSQL](capabilities/postgresql.md)
- [Storage](capabilities/storage.md)
- [検索](capabilities/search.md)
- [復元](deployment/backup-restore.md)

## SPA

- [React Router・UI](frontend/spa-ui.md)
- [API・Query](frontend/api-query.md)
- [Form・Table](frontend/forms-tables.md)
- [画面・言語](frontend/ux.md)

## CLI（認証は連携時）

- [CLI](workloads/cli.md)
- [認証](capabilities/authentication.md)
- [Service Account](capabilities/service-accounts.md)

## GUI・その他

- [未定の用途](workloads/other.md)

## 追加機能

- [課金・通知・リアルタイム等](capabilities/optional.md)

## Go

- [Go](languages/go/README.md)

## TypeScript

- [TypeScript](languages/typescript/README.md)
- [Oxc 参考設定](languages/typescript/references/oxc/README.md)

## Python

- [Python](languages/python/README.md)

## Rust / Wasm

- [Rust](languages/rust/README.md)

## 未掲載の技術

- [言語・フレームワークへの適用](languages/other.md)

## Web 検証・利用文書

- [E2E・Fixture・マニュアル](development/e2e.md)
