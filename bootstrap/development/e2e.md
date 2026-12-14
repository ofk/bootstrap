# E2E・専用ブラウザ・Fixture・マニュアル

MUST：AI は人間が日常利用する PC の Chrome 等の browser/profile、実アカウント、既存 Cookie、認証済み session に接続・使用しない。その権限を要求しない。Playwright 管理の専用 Chromium 等と隔離 profile/context、ローカル接続先を利用。Browser Context は OS sandbox の代替ではない。Storage State、session、test screenshots に機密を残さない。実験用 ID/password は固定でよいが本番で使えないことを保証する。

Web E2E は Playwright を第一候補。すべての E2E を毎コミットに強制しない。通常は近い test、境界変更では関連 E2E、リリース前は必要な全 E2E。認証・認可、Workspace 切替・越境、非同期 job、公開 API と UI の統合、エラー、version を実際に操作する。AI は隔離されたローカル Dex の実験アカウントでログイン・試験・権限変更・削除を自律的に行ってよい。

認証付き SPA では [ログアウトと再認証](../capabilities/authentication.md#spa-の認証状態と画面遷移) を次の条件で試す。

- 初回アクセスとログイン失敗で転送ループがない。入力中に取得・更新・polling で同時に 401 が返っても失効表示は一度で、通常の Toast や非互換版の更新要求が重ならない。未保存の注意、再ログイン、復帰先の検証と再送の有無を確認する。
- 明示的ログアウトでは旧セッションの失効とページ全体の遷移を確認する。失効確認に失敗した場合も試す。戻る操作、別タブ、別ユーザーでの再ログイン、旧通信の遅延応答で保護データが再表示されず、新しいセッションが失効しない。
- 権限取消、外部連携先の 401、認証基盤の障害は区別し、現在の利用者を誤ってログアウトさせない。

## データとアカウント

デモ・テスト用の架空だが現実的な data を LLM 等で初回生成し、固定 fixture として Git 管理。毎回 LLM を呼ばない。実在の顧客/個人情報は使用禁止。最小 test fixtures と現実的 demo fixtures を分ける。例：dev/fixtures/test、dev/fixtures/demo、dev/seed、dev/e2e。投入は SQL/DB seed（高速）、API/CLI（公開契約）、UI（操作シナリオ）を使い分け、業務上不正な状態を作らない。再現性、初期化・reset、時刻・ID・random seed、環境 guard を設ける。

Dex などに固定の実験用アカウントを用意：Workspace A の Owner/Admin/Member/必要なら Viewer、Workspace B の別ユーザー、どの workspace にも所属しない Outsider、まだサービスに未登録の New User、必要なら個人 workspace。越境、招待前後、role 変更、共有、削除、サービスアカウント等に利用。実験 credential 以外を記録しない。複数 user は別 browser context。

## マニュアル生成

同じ demo 環境をスクリーンショット・使い方の動画マニュアルにも活用。Playwright の撮影 script と固定 fixtures を Git に入れる。Markdown は docs/ に当該 commit の最新版。軽量画像は必要なら Git、大量画像・動画は Release Artifact / Object Storage 等の外部保管を検討し commit SHA/リリースに紐付ける。過去 docs が最新版画像へすり替わらないようにする。submodule は容量・運用上の必要性が生じた時の選択肢で、最初から docs のコミット連動を断念しない。生成方法と成果物を分け、必要なら docs:screenshots、docs:videos、docs:build task を設ける。撮影時に秘密・実データが映らないことを検証する。

動画などの大容量資産をバージョン管理する場合は [Git LFS と .gitattributes](../core/documentation.md) の採用条件、実体取得、配布・復元の検査を適用する。
