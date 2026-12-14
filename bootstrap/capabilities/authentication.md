# 認証と Principal

本番認証が正。AWS Cognito/Auth0 等、Cloudflare では Google/GitHub 等、Kubernetes では Entra ID、Dex、OAuth2 Proxy、既存認証 proxy のヘッダー等から選定。Dex + OAuth2 Proxy も候補。IdP、token 検証/信頼 proxy、アプリ Principal、Workspace 認可を分離。すべての認証方式を実装しない。

OIDC の外部主体は issuer + subject (`iss`, `sub`) を恒久的なキーとして内部 user ID に関連付ける。email は表示と参加許可用、恒久 ID ではない。信頼できる検証済み email のみ参加許可に利用。同じメールの別 IdP アカウントを無条件で結合しない。通常の GitHub OAuth のように OIDC ID token がない方式では、検証済みの provider 固有の不変 ID を発行元と組にし、OIDC claims があると仮定しない。署名・issuer・audience・expiry 等を検証する。proxy header を信用する場合、入口で外部の偽装 header を除去、proxy を迂回できないネットワーク、信頼するヘッダー・主体・email 検証の意味を明記する。

## SPA の認証状態と画面遷移

Web は安全な cookie/session または適合する OIDC 方式を使い、CSRF、期限、更新と失効を設計する。HTTP client で [認証必須の業務 API](../contracts/http-api.md#認証必須の業務-api) を識別し、現在の認証状態で送ったリクエストの 401 を共通の認証処理へ渡す。ログイン済みならセッション失効と判定する。API ごとの例外判定や追加のセッション照会は不要。403、通信障害、5xx ではログアウトさせない。

| 状況                    | SPA の処理                                                                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------- |
| 初回アクセスで未認証    | 保護された画面を出さず、復帰先を保持してログインに誘導する                                     |
| 利用中に業務 API が 401 | 通信の種類を問わず保護画面と操作を直ちに遮断する。原則として root に失効画面を一度だけ表示する |
| ログイン操作が 401      | ログイン失敗としてその場で扱う。ログイン画面への再転送を繰り返さない                           |
| 明示的なログアウト      | 共通のログアウト処理に集約する。途中で他の通信が 401 になっても失効画面を重ねない              |

失効画面には「セッションが切れました」と「再ログイン」を示し、キーボードでも操作できるようにする。再ログイン操作で復帰先を保持し、ログイン画面へページ全体を遷移させる。業務ダイアログや以前のデータを隠し、Escape・背景クリックで保護画面へ戻さない。未保存の入力が失われる場合は遷移前に明示する。下書きや再認証後の復元は要件に応じ、機密性と同一主体の確認を含めて設計する。

復帰先（例 `return_to`）は復帰時にも検証する。許可したアプリ内のパスと必要なパラメーターだけを保持し、秘密情報、外部 URL、認証ループを招く遷移先を除く。不正なら安全な既定画面を使う。復帰先でも認可を再確認する。

### 明示的なログアウト

- **MUST**。サーバー側のセッションを失効させる。TanStack Query を使う場合はログアウト用の業務 hook から共通処理を呼ぶ。ログアウト先は必要に応じて OpenAPI または共通 auth module で扱う。失効確認後はログイン画面等へハードリダイレクトし、ページ全体を読み直す。
- **DEFAULT**。`window.location.replace()` 等を使い、元の業務画面への復帰先は渡さない。アプリのログアウトと IdP 全体のログアウトを区別し、後者は必要な場合だけ行う。
- ログアウト操作の 401 は、その契約で既に失効済みと確認できる場合に限り完了扱いにする。通信失敗などで結果が不明なら保護画面を隠したまま未確認と伝え、再試行できるようにする。

### 同時通信と再ログイン

- 業務 API の 401 はバックグラウンド通信も含め、一度の失効処理にまとめる。最初の失効時点で通常のエラー通知、再試行、polling と新たな業務リクエストを止める。ログアウト中・失効中は [バージョン更新](../contracts/client-compatibility.md) の画面を重ねない。
- token refresh を採用する場合は認証層で必要な更新を一本化する。SPA に届いた業務 API の 401 を起点に個別の再認証や再送を繰り返さない。
- 進行中の取得を可能な範囲で中止する。送信時のセッションを識別し、古い応答や callback で新しい主体のキャッシュを更新したり、遅れた 401 で再ログイン後の利用者を失効させたりしない。結果不明の書き込みは状態を照合し、再ログインを契機に自動再送しない。
- ログアウト、主体・権限変更後には旧データを表示しない。別タブやブラウザの履歴からの復帰時にも保護画面を再表示する前に有効性を確認する。永続キャッシュがあれば分離・破棄する。タブ間の即時通知は必要に応じて採用する。
- 外部 proxy は未認証時に HTML、redirect、401 JSON 等を返し得る。業務 API 経路でログイン HTML を成功扱いせず、proxy を含む実際の経路でステータス、認証ヘッダー、Problem Details と画面遷移を確認する。

## CLI と無人利用

CLI user login は Web cookie の流用ではなく CLI 専用 OAuth client を使う。人間が通常の PC で操作するときは Authorization Code + PKCE（S256）+ system browser（RFC 8252）、headless は Device Authorization Grant（RFC 8628、IdP/connector 対応を確認）。OAuth security BCP RFC 9700。正規 IdP を経由し、Web proxy の refresh token を CLI に払い出さない。API は当該リソース向けの CLI access token を検証して共通 Principal に変換する。ID token を API の bearer に流用しない。JWT の検証や opaque token の検証手段、issuer・受信先・scope を確認する。Dex の ID token 向け audience 指定だけで API 用 access token が得られると仮定しない。必要なら CLI 用 audience・scope・proxy 経路を調整する。Refresh token の保管・rotation・logout/失効は IdP に適合。無人利用は [Service Account](service-accounts.md)。

## ローカルでの確認

[ローカル](../development/local.md) の OIDC は起動・破棄が容易な Dex を第一候補とし、固定実験用の複数アカウントを用意する。本番との違いは Web・CLI・無人利用ごとに記録し、必要な grant と token の検証を分ける。実ユーザー・日常ブラウザ・本番鍵は利用しない。実験用設定が本番で有効にならないことを保証する。

参照：[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)、[RFC 8252](https://www.rfc-editor.org/rfc/rfc8252)、[RFC 8628](https://www.rfc-editor.org/rfc/rfc8628)、[RFC 9700](https://www.rfc-editor.org/rfc/rfc9700)、[Dex](https://dexidp.io/)、[OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/)。
