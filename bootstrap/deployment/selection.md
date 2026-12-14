# デプロイファースト・運用

サービスのデプロイ先を要件から決定して ADR。下表は候補の組み合わせ。DB・Storage・queue 等は必要なものだけを選ぶ。未指定なら閉域 Kubernetes を仮の第一選択とするが、対象サービスに AWS/Cloudflare 等が適する場合は確認して選ぶ。認証、network、storage、DB、job、secret、バックアップ、observability、運用コストを逆算する。特定インフラの利用可能性を推測しない。クラウド制約と実際の権限を確認する。

| 本番            | 第一候補                                                                                            |
| --------------- | --------------------------------------------------------------------------------------------------- |
| 閉域 Kubernetes | Go+SPA、[namespace の権限に応じた PostgreSQL](kubernetes.md)、River、PV、Entra ID/Dex/認証 Proxy 等 |
| AWS             | Go+SPA、RDS 等、S3、River、Cognito/Auth0 等、マネージド運用                                         |
| Cloudflare      | Hono/TS、Workers、D1/R2/Queues 等、Google/GitHub 等                                                 |

本番では health・readiness・graceful shutdown・timeout・resource limits・監査・構造化ログ・永続データの復元を考慮する。具体の manifest、IaC 等は必要な範囲のみ。GitHub CI は指示があるまで作らない。実デプロイの権限は commit と分離する。deploy task は対象、必要 credential、事前検証、rollback、停止影響を明示する。

ソースからのセットアップが製品利用なら docs/deployment.md、開発チームのリリース運用なら dev/deployment.md。必要に応じ dev/operations/ に backup/restore、secret、incident、health 等。初回デプロイまでに [サービス撤収](decommissioning.md) の手順を整え、専有・共有資源、保持期限、停止・削除の順序を確認する。実際に動作確認したことと未検証を区別する。ローカルは [契約の再現](../development/local.md)。
