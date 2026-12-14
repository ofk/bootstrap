# Service Account・API Key・Resource Scope（Web Foundation）

AI/CLI/外部システムから継続利用するため、Web サービスでは Service Account を標準の Foundation として計画・実装する。人間の CLI login は正規 OAuth/OIDC、無人処理は service identity。人間の refresh token をバッチへ配らない。IdP の client credentials 等が適するなら採用可能だが必要な workspace/resource scope と失効・監査を保証する。

Service Account（内部 ID、public_id、workspace、name、status、Role/capabilities、resource scope）と Credential を分離。必要なアクセス粒度（特定 project 等）で resource-scoped authorization。最初から汎用 ACL engine は不要。権限は workspace の許容範囲 ∩ service account の権限 ∩ credential scope ∩ 対象 resource を server が検証。発行・委任が付与者の権限を超えない。最小権限、expiry、失効、無効化、削除、監査を用意する。

API key は rotation 用に同じ service account につき最大2つの有効 credential を許可（同時発行の競合でも守る）。新 key 発行、切替、旧 key 失効で停止なく更新。Key ID / 安全な表示 prefix / secret hash / created_at / expires_at / last_used_at / revoked_at / 必要な scope。暗号学的に十分な乱数。secret は発行時のみ表示、平文を DB・ログへ残さない。安全な hash/HMAC と適切な比較、rate limit、期限・即時失効を実装。prefix は識別用で秘密ではない。秘密を URL に置かない。CLI では OS keyring 等、無人では secret injection を優先する。

API key/token による認証主体を共通 Principal に変換し、Web と同じ認可を適用。credential ID を監査に相関（秘密は記録しない）。発行上限、rotation、期限、失効、scope、権限昇格、workspace 越境、無効化、同時実行をテストする。CLI の OAuth flow は [認証](authentication.md)、コマンドは [CLI](../workloads/cli.md)。
