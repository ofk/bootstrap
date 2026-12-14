# 契約とローカル環境の確認（2026-12-14）

## 標準と製品規約

- [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html) は RFC 7807 を置換。code・params はこの製品群の拡張。英語の detail の解析に依存しない。GET/POST 限定、App-Version、health のパスと応答もローカル規約。
- [429](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) は一定時間内のリクエスト過多。[Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3) は HTTP-date または秒数。処理がタイムアウトしたことだけで 429 にしない。
- IETF で [Idempotency-Key -09](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/09/) と [RateLimit -12](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/12/) はいずれも Active Internet-Draft。前者は Structured Fields の String、後者は RateLimit-Policy、RateLimit 等。製品採用時に RFC 化・失効・版、値の構文、再試行条件と既存 API の差を再確認する。

## 認証と秘密

[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)、[ネイティブアプリ](https://www.rfc-editor.org/rfc/rfc8252)、[Device Grant](https://www.rfc-editor.org/rfc/rfc8628)、[OAuth Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) を基準に、ユーザー認証と API の受信先を区別する。[Dex の cross-client trust](https://dexidp.io/docs/configuration/custom-scopes-claims-clients/) は ID token の audience に関するもの。

- Dex v2.46.1 をメモリ保存・固定実験用設定・ループバックで起動した。discovery で S256、device grant と device endpoint を確認し、public client で device code 発行が 200。[OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/configuration/overview/) v7.15.6 の api-route を指定した匿名リクエストは API が 401 application/json、通常ページが 403 HTML。Problem Details の自動付与は期待しない。実ログイン、connector ごとの email・refresh、アクセス権、信頼ヘッダー、失効、端末承認は利用先で確認。
- [age](https://age-encryption.org/) 1.4.0 で一時鍵を作り [SOPS](https://getsops.io/docs/) 3.13.3 で合成 dotenv を暗号化。SOPS_AGE_KEY_FILE と exec-env で子だけが値を使え、親に残らないことを確認。鍵管理、受信者変更、子孫への伝播、ログ、復元は採用時に再検証。実アカウントや本番鍵は使用していない。

## AWS とエミュレーター

[AWS Emulator](https://github.com/aws/aws-emulator)、[Ministack](https://github.com/ministackorg/ministack)、[Moto](https://docs.getmoto.org/en/latest/docs/services/s3.html)、S3 特化の実装は用途ごとの比較候補。[AWS Emulator の制約](https://docs.aws.amazon.com/emulator/latest/userguide/what-is-service.html) には IAM・リソースポリシーの評価の違いとメモリ上の状態保持がある。採用・更新時に配布元、ライセンス、保守状況、実際に使う API の正常・拒否例を確認する。署名の期限切れや条件付きコピーの不一致を含める。AWS 実環境・エミュレーターでの転送は未実施。
