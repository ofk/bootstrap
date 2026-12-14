# AWS

Go+SPA を第一候補に、利用可能な managed service を優先する。PostgreSQL RDS 等、pgx/sqlc/River、S3（一時/永続 bucket）、Cognito/Auth0 等、必要な CloudFront/ALB 等。SPA は Go embed が標準だが CDN に静的 asset を置く方式も可。`/api/*` と `/api` は backend に分岐、API/auth を誤 cache しない。Storage 署名 URL、IAM 最小権限、private bucket、lifecycle、server-side 検証を維持。DB backup/PITR、S3 version/backup、Secrets Manager/KMS 等を要件に応じ選択。

監査は業務イベントをアプリ側で生成し必要時 Object Lock 等へ独立保管。CloudTrail は基盤 audit。Observability は利用可能な managed 基盤と OpenTelemetry/OTLP。実際の AWS 権限・コスト・依存サービスを確認する。本番 access なしにローカル実験が可能な emulator を [ローカル環境](../development/local.md) の基準で選ぶ。
