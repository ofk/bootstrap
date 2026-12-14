# セキュリティ・設定・秘密情報

[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) を構成に応じて参照。厳格なデフォルトを採用する：Deny by Default、リクエストごとの認可、Same Origin、必要な CSRF 対策、厳格な CSP、外部 iframe 埋め込みは原則禁止、Cookie は Secure/HttpOnly/適切な SameSite、SQL parameter binding、Storage 非公開、HTTPS、SSRF 対策、入力サイズ制限。公開のエラー・ログ・生成物に秘密や内部情報を出さない。外部 API/CORS/iframe が意図的に必要な場合は利用目的・対象 Origin・認証・CSRF 等の最小例外を確認し ADR と許可／拒否テストを作る。単に制限を解除しない。

環境変数・設定は起動時に型・必須項目・値域を検証する。公開設定と秘密を分け、.env.example 等に名前・意味・例だけを示す。秘密をフロントエンドの build、ログ、プロンプト、履歴、テスト成果物へ出さない。本番資格情報・人間のブラウザには通常の AI がアクセスしない。

秘密情報のリポジトリ管理は原則 [SOPS](https://github.com/getsops/sops) + [age](https://age-encryption.org/)。.sops.yaml に受信者（公開鍵）と暗号化対象を定義し、暗号化済み env/YAML 等は Git 管理可能。鍵・復号平文・.env.local は Git 外。開発・本番で復号権限を分離し、AI に本番鍵を渡さない。復号は必要なら `sops exec-env` 等で信頼する子プロセスに限定して渡し、子孫への継承やデバッグ出力にも注意し、コマンド出力に値を出さない。暗号化済みでも不要な情報をコミットしない。鍵の安全な配布・バックアップ・失効・ローテーション・復元を文書化する。受信者を外しても過去の暗号文は回収できない。漏えい時は値自体の失効・再発行も行う。鍵がなければ架空の本番暗号文を作らず設定手順を残す。Git hook に secret scan（Gitleaks 等）を検討する。

本番が KMS、Secrets Manager、Cloudflare Secrets 等を利用する場合はその基盤を優先してよい。SOPS は Git 上の保護であって実行中の保護ではない。K8s Secret は etcd 暗号化・RBAC・アクセス境界も必要。本番の secret 操作・デプロイ・実データへの destructive 操作は別途承認。
