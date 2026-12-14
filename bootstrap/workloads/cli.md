# CLI（単体または Web と統合）

AI がサービスを利用する場合や大きなサービスで CLI が有用なら導入。Web とは別の cli/（TS モノレポなら apps/cli）、必要になるまで作らない。単体 CLI は Web、Workspace、DB を要件なしに導入しない。言語は配布先・依存・用途で選定、Go を自然な候補とする。

単体でも英語の help と error、適切な終了コード、安定した機械可読出力と stderr の分離を適用する。以下の認証・Workspace・Operation は連携先に存在するときだけ扱う。

Web 統合 CLI は公開 HTTP API の client。DB や worker を直接操作せず OpenAPI から HTTP client/型/error を生成する。コマンドは API endpoint の1対1 mapping ではなく利用者の自然な操作にする。auth login/status/logout、workspace selection、operation wait 等。英語 help と error、自己説明的な command/flag、非対話モード、安定した終了コード、`--json` 等の機械可読 stdout、notice/progress/error は stderr、shell composition。破壊的操作に必要な確認と dry-run、非対話の意図的な許可。秘密を argv/log に出さない。CLI の国際化は不要。必要に応じ AI 用 Skill や docs を作る。

```sh
myapp auth login
myapp auth login --device
myapp auth status
myapp workspaces list --json
myapp projects list --workspace 3DKmNXtCs4Vu9R
myapp operations wait 4Vc6Kvq2fbxW9T
```

認証は [正規 OAuth/OIDC](../capabilities/authentication.md)、無人利用は [Service Account](../capabilities/service-accounts.md)。OS keyring 等の安全な credential 保管。バージョン不一致は [互換性](../contracts/client-compatibility.md)（互換なら stderr notice、非互換なら非ゼロ終了）。CLI 自身が workspace/resource scope を指定し server が検証する。

Test は command 入出力・exit code・stdout/stderr 分離・JSON 契約・認証/認可・offline failure・noninteractive・非同期完了。API 生成の同期も検証。CLI の help は実行可能な定義を正とし docs/cli.md と整合させる。
