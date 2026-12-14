# HTTP API・OpenAPI・エラー

## 契約

公開業務 API の prefix は `/api/v1`。GET（読み取り、状態変更なし）と POST（操作）のみを用いる。PUT/DELETE を制限するネットワークがあるため。これは自分たちの業務 API の規約であり、署名付き upload PUT、OPTIONS、OAuth 等の外部契約は例外。POST の自動再送は冪等性の保証がある場合のみ。標準の HTTP status と cache semantics を使い、失敗を 200 で包まない。

```http
GET /api/v1/workspaces
GET /api/v1/workspaces/{workspaceId}
GET /api/v1/workspaces/{workspaceId}/projects
GET /api/v1/workspaces/{workspaceId}/projects/{projectId}
POST /api/v1/workspaces/create
POST /api/v1/workspaces/{workspaceId}/update
POST /api/v1/workspaces/{workspaceId}/delete
POST /api/v1/workspaces/{workspaceId}/projects/create
POST /api/v1/workspaces/{workspaceId}/projects/{projectId}/update
POST /api/v1/workspaces/{workspaceId}/projects/{projectId}/delete
```

リソース階層は省略せず Web URL/API URL/S3 key で整合させる。`/projects/{id}` のような別名を安易に作らない。認可は URL の親と子の実際の所属関係まで検証する。S3 key に親を含める場合は所属変更・削除を設計する。操作の GET 化、path 内部 ID の漏出は禁止。

## レスポンスの 3 パターン

1. 単数：object。
2. 件数が可変の一覧：cursor pagination。DEFAULT は limit=50、最大=100。負荷と応答サイズに応じて小さくできる。上限を server で強制する。`items` と `nextCursor`（終了時 null）を基本案とする。cursor は opaque、安定した sort と一意な tie breaker を使用。scope・filter・sort と整合、無効 cursor を処理。勝手に totalCount を計算しない。
3. 全件：内部実装で絶対的な上限が決まっている一覧のみ。単に現在少ないという理由で採用しない。

## エラー

[RFC 9457 Problem Details](https://www.rfc-editor.org/rfc/rfc9457)（RFC 7807 の後継）を採用。Huma を含め採用 framework の既定応答と公開契約の差を埋める。Hono/FastAPI でも同じ契約を維持する。`application/problem+json`、HTTP status と body status を一致。title/detail は英語。安定した機械可読 code（英語）と必要な params、field errors を拡張として定義する（RFC 必須フィールドではない）。未知 code の fallback を用意し、detail の文字列解析で分岐しない。Huma の標準 ErrorModel だけでは独自の code/params は付かない。validation も含めエラー変換と OpenAPI の schema を同期し、入力値の反射、内部 stack/SQL/secret の露出を防ぐ。request ID / trace correlation を安全に返す。

```json
{
  "type": "about:blank",
  "status": 409,
  "title": "Conflict",
  "detail": "The workspace limit has been exceeded.",
  "code": "WORKSPACE_LIMIT_EXCEEDED",
  "params": { "limit": 10 }
}
```

`type` に独自 URI を使う場合は意味と安定性を定義。UI は code/params から日本語を表示、CLI は英語。401/403/404 の境界は認証・認可と存在漏えいの方針に合わせる。validation の項目別エラーは機械可読にする。

## OpenAPI

バックエンドが公開契約を定義し、openapi.json を再現可能に生成。言語間で共有するのはこの契約。stable operationId、schema、auth、error、pagination、status、必要な header を含め、Web/CLI の client・型・validation 等を生成する。生成コードは手編集しない。生成元、設定、wrapper を変更する。再生成＋整形の差分がないことを検証。実際の契約変更で利用側も検証する。公開 OpenAPI に内部管理・秘密情報を含めない。全 HTTP endpoint の台帳ではなく client の契約として扱う。詳しくは [HTTP 運用](http-runtime.md)。
