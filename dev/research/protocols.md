# 契約とローカル環境の確認（2026-12-14）

## 標準と製品規約

- [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html) は RFC 7807 を置換。code・params はこの製品群の拡張。英語の detail の解析に依存しない。GET/POST 限定、App-Version、health のパスと応答もローカル規約。
- [429](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) は一定時間内のリクエスト過多。[Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3) は HTTP-date または秒数。処理がタイムアウトしたことだけで 429 にしない。
- IETF で [Idempotency-Key -09](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/09/) と [RateLimit -12](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/12/) はいずれも Active Internet-Draft。前者は Structured Fields の String、後者は RateLimit-Policy、RateLimit 等。製品採用時に RFC 化・失効・版、値の構文、再試行条件と既存 API の差を再確認する。

## 業務 API の 401 とログアウト

[RFC 9110 第15.5.2〜15.5.4節](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2) の 401 は対象リソースに有効な認証情報がなく、処理が適用されなかったことを表す。応答には適用可能な WWW-Authenticate が必要。権限不足の 403 と存在を隠す 404 を区別する。ログイン後の 401 をセッション失効と判定できるのは [自前の認証必須 API で決めた契約](../adr/0016-session-transitions.md) による。下記の proxy 単体の実験では、この契約への適合まで確認していない。

[OWASP のセッション管理](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) に従い、明示的ログアウトではサーバー側でも失効させる。[OIDC RP-Initiated Logout](https://openid.net/specs/openid-connect-rpinitiated-1_0.html) による IdP へのログアウト要求は別に判断する。[Location.replace](https://developer.mozilla.org/en-US/docs/Web/API/Location/replace) が置き換えるのは現在の履歴項目だけで、[戻る操作でのページ復元](https://developer.mozilla.org/en-US/docs/Web/API/Window/pageshow_event) や別タブの状態も確認する。[復帰先の検証](https://cheatsheetseries.owasp.org/cheatsheets/Unvalidated_Redirects_and_Forwards_Cheat_Sheet.html) は遷移の直前にも行う。

今回は仕様照合まで。認証方式・proxy・セッション保存先・SPA の通信や更新方式が変わったら、[隔離した E2E](../../bootstrap/development/e2e.md) で同時 401、ログアウトの失敗、失効済みセッションの拒否、別主体への切り替え、履歴復元と遅延応答を再検証する。

## 認証と秘密

[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)、[ネイティブアプリ](https://www.rfc-editor.org/rfc/rfc8252)、[Device Grant](https://www.rfc-editor.org/rfc/rfc8628)、[OAuth Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) を基準に、ユーザー認証と API の受信先を区別する。[Dex の cross-client trust](https://dexidp.io/docs/configuration/custom-scopes-claims-clients/) は ID token の audience に関するもの。

- Dex v2.46.1 をメモリ保存・固定実験用設定・ループバックで起動した。discovery で S256、device grant と device endpoint を確認し、public client で device code 発行が 200。[OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/configuration/overview/) v7.15.6 の api-route を指定した匿名リクエストは API が 401 application/json、通常ページが 403 HTML。Problem Details の自動付与は期待しない。実ログイン、connector ごとの email・refresh、アクセス権、信頼ヘッダー、失効、端末承認は利用先で確認。
- [age](https://age-encryption.org/) 1.4.0 で一時鍵を作り [SOPS](https://getsops.io/docs/) 3.13.3 で合成 dotenv を暗号化。SOPS_AGE_KEY_FILE と exec-env で子だけが値を使え、親に残らないことを確認。鍵管理、受信者変更、子孫への伝播、ログ、復元は採用時に再検証。実アカウントや本番鍵は使用していない。

## AWS とエミュレーター

[S3 の署名 URL](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) は期限内の再利用と同じキーへの上書きを考慮する。[CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html) はコピー元の版や条件、metadata の継承、200 内のエラーを確認。単一の CopyObject は 5 GB まで。大容量では [multipart](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) で転送と永続化の双方を確認する。[POST policy](https://docs.aws.amazon.com/AmazonS3/latest/developerguide/sigv4-HTTPPOSTConstructPolicy.html) は content-length-range を指定できる。容量上限や転送先の変更時に不正サイズ、上書き、未完了パートの回収を再検証する。

[AWS Emulator](https://github.com/aws/aws-emulator)、[Ministack](https://github.com/ministackorg/ministack)、[Moto](https://docs.getmoto.org/en/latest/docs/services/s3.html)、S3 特化の実装は用途ごとの比較候補。[AWS Emulator の制約](https://docs.aws.amazon.com/emulator/latest/userguide/what-is-service.html) には IAM・リソースポリシーの評価の違いとメモリ上の状態保持がある。採用・更新時に配布元、ライセンス、保守状況、実際に使う API の正常・拒否例を確認する。署名の期限切れや条件付きコピーの不一致を含める。AWS 実環境・エミュレーターでの転送は未実施。
