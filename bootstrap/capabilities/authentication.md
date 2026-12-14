# 認証と Principal

本番認証が正。AWS Cognito/Auth0 等、Cloudflare では Google/GitHub 等、Kubernetes では Entra ID、Dex、OAuth2 Proxy、既存認証 proxy のヘッダー等から選定。Dex + OAuth2 Proxy も候補。IdP、token 検証/信頼 proxy、アプリ Principal、Workspace 認可を分離。すべての認証方式を実装しない。

OIDC の外部主体は issuer + subject (`iss`, `sub`) を恒久的なキーとして内部 user ID に関連付ける。email は表示と参加許可用、恒久 ID ではない。信頼できる検証済み email のみ参加許可に利用。同じメールの別 IdP アカウントを無条件で結合しない。通常の GitHub OAuth のように OIDC ID token がない方式では、検証済みの provider 固有の不変 ID を発行元と組にし、OIDC claims があると仮定しない。署名・issuer・audience・expiry 等を検証する。proxy header を信用する場合、入口で外部の偽装 header を除去、proxy を迂回できないネットワーク、信頼するヘッダー・主体・email 検証の意味を明記する。

Web は安全な cookie/session または適合する OIDC 方式。CSRF、login/logout、redirect の allowlist、session expiry、token refresh、失効を考慮。SPA の 401 は共通処理でログイン誘導し、多重 redirect/toast を防ぐ。外部 proxy の未認証応答は HTML、redirect、401 JSON など方式が異なる。業務 API でログイン HTML を成功扱いせず、必要な経路で Problem Details と認証誘導を整合させる。logout URL は必要なら OpenAPI または共通 auth module で扱う。

CLI user login は Web cookie の流用ではなく CLI 専用 OAuth client を使う。人間が通常の PC で操作するときは Authorization Code + PKCE（S256）+ system browser（RFC 8252）、headless は Device Authorization Grant（RFC 8628、IdP/connector 対応を確認）。OAuth security BCP RFC 9700。正規 IdP を経由し、Web proxy の refresh token を CLI に払い出さない。API は当該リソース向けの CLI access token を検証して共通 Principal に変換する。ID token を API の bearer に流用しない。JWT の検証や opaque token の検証手段、issuer・受信先・scope を確認する。Dex の ID token 向け audience 指定だけで API 用 access token が得られると仮定しない。必要なら CLI 用 audience・scope・proxy 経路を調整する。Refresh token の保管・rotation・logout/失効は IdP に適合。無人利用は [Service Account](service-accounts.md)。

[ローカル](../development/local.md) の OIDC は起動・破棄が容易な Dex を第一候補とし、固定実験用の複数アカウントを用意する。本番との違いは Web・CLI・無人利用ごとに記録し、必要な grant と token の検証を分ける。実ユーザー・日常ブラウザ・本番鍵は利用しない。実験用設定が本番で有効にならないことを保証する。

参照：[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)、[RFC 8252](https://www.rfc-editor.org/rfc/rfc8252)、[RFC 8628](https://www.rfc-editor.org/rfc/rfc8628)、[RFC 9700](https://www.rfc-editor.org/rfc/rfc9700)、[Dex](https://dexidp.io/)、[OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/)。
