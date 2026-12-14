# 監査ログ（Web Foundation）

Application Log（技術調査）、Audit Log（誰が何をしたか）、Operation（公開進捗）を区別する。Audit は通常ログだけで代替しない。アプリのイベントはアプリ側で明示生成する。CloudTrail/Kubernetes audit は基盤操作であり Workspace の操作を自動記録しない。

## 構造

唯一の汎用 Audit RFC があると仮定しない。[OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[Elastic Common Schema](https://www.elastic.co/guide/en/ecs/current/ecs-reference.html)（ECS）や必要に応じ [OCSF](https://schema.ocsf.io/) を参照。第一候補は ECS を参考にした必要最小限の structured event と OpenTelemetry の相関。完全 ECS 準拠ではない独自拡張を明記する。

必須情報は時点、event ID、action/category、outcome、主体（user/service account/system、必要なら credential ID）、workspace、対象 resource、必要最小限の変更内容、request/trace ID、service/version、必要な source。action は安定した英語の名前。秘密、token、API key、全文 payload、個人情報・業務データを不用意に記録しない。失敗情報は機密を除く。ログイン失敗など主体や Workspace が未確定のときは偽の ID を補わず、欠落理由を区別する。以下は抜粋。

```json
{
  "@timestamp": "2026-01-01T00:00:00Z",
  "event": {
    "id": "event-id",
    "category": ["iam"],
    "action": "workspace.member.role.update",
    "outcome": "success"
  },
  "user": { "id": "actor-public-id", "target": { "id": "target-public-id" } },
  "workspace": { "id": "workspace-public-id" },
  "trace": { "id": "trace-id" },
  "service": { "name": "api", "version": "1.0.0" }
}
```

## 保存・改ざん耐性

PostgreSQL を第一候補に追記専用の table と最小権限。成功した重要な更新と監査 event を同一 transaction で確定する（記録失敗で重要な変更だけ成功させない）。業務 role は update/delete 不可、owner/migration role は分ける。認証失敗・認可拒否など rollback されるイベントは独立した記録経路。記録不能時の fail-closed/alert、DoS への対策を決める。外部副作用や worker は開始・結果・再実行を相関し必要な event を記録する。

閉域 Kubernetes は DB を基礎、必要なら別のログ保管先/PV/collector。AWS は必要に応じ S3 Object Lock 等の独立した長期保管、Cloudflare は利用可能なサービスに適応。外部転送は outbox/queue 等で取りこぼし・重複に対応。DB の append-only は DB 管理者からの改ざん防止ではない。高い要件では独立権限の変更不能な保管・監視・復元検証を導入。監査閲覧権限を限定し、その閲覧・export も要件で監査。保持・削除・匿名化・法的例外を明示し、無期限の PII 保存を避ける。業務 FK cascade で監査証跡を消さない。

## 実装漏れを防ぐ

API operation を登録するとき auth/capability、resource scope、audit classification を明示する。全操作で Required / SecurityEvent / NotRequired（理由）などを分類し、未分類を登録 test で失敗させる。OpenAPI x- 拡張に載せてもよいが実際の強制の代替ではない。middleware のアクセスログのみでは業務結果を保証しない。共通 audit record 関数と transaction helper、重要操作で event の内容・成功・rollback を test する。API 以外の CLI 管理、worker、管理スクリプトにも適用する。

必須候補：Workspace 作成・削除、メンバー追加・取消・Role 変更、API key 発行・失効、認証成功/失敗、認可拒否、重要な設定変更、データ export、機密データ読み取り（要件で）。通常の read は原則不要。監査画面は必要時に作る。実装漏れ対策を先に構築し、負荷・秘密・保持との釣り合いを ADR に記録する。
