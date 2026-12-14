# SPA・CLI バージョン互換性

目的は利用者に手作業のリロードを頼まないこと、古い CLI に分かりやすい通知を出すこと。リポジトリの製品 version は一つ（VERSION または TS root package.json）、初期値 1.0.0、リリース宣言まで変更しない。詳細は [リリース](../core/release.md)。API の response header `App-Version` と、Web/CLI に build 時埋め込み。request にも自動で App-Version を付ける。HTTP client の共通処理で送受信・判定、ページ別に同じ処理を書かない。CORS がある場合 header の許可・公開を設定する。

同一 version は通常動作。App-Version は互換性の情報であり、認証・認可に使わない。新しい互換 version は SPA の次の安全な画面遷移を full document navigation に切り替え、自然に更新する。古い JS のまま非互換 API を使えない場合は共通 root のダイアログ（日本語、更新ボタン）で reload を要求し、危険な mutation を実行しない。CLI は互換差異を stderr に notice（JSON stdout を壊さない）、非互換なら明示エラー・非ゼロ終了。サーバー側で非互換 request を適切な Problem Details で拒否する。リロード可能な SPA と即更新できない CLI を区別する。

SemVer は判定の第一候補だが実際の wire compatibility は version だけでは保証できない。Major 非互換、Minor/Patch 互換を運用するか、サポート範囲を別の互換ポリシーとして定義する。/api/v1 の互換性とリリース後の運用を ADR。ローリングデプロイ、rollback、古い server、新しい client、欠落・不正 header、多数同時リクエスト、未保存フォーム、reload loop、build assets の混在をテスト。未リリース同 version の差異が必要なら自動 build ID（Git SHA 等）、手動 version を増やさない。

React Router の link（reloadDocument 等）とプログラム遷移の共通機構に集約する。index.html は再検証、hash 付き assets は長期 cache を検討。旧 asset が展開途中に消えない運用も考慮。HTTP client、QueryCache、MutationCache から独立に遷移させない。表示が競合したときの優先順位は [明示的ログアウト、セッション失効](../capabilities/authentication.md#spa-の認証状態と画面遷移)、非互換版の更新要求、通常画面の順を原則とする。認証処理後も互換性を確認し、非互換のまま業務操作を再開しない。
