# mise・Formatter・Git hooks・変更範囲検証

全プロジェクトで [mise](https://mise.jdx.dev/) を統一インターフェースにする。runtime、tool、version を pin。各言語の依存 manager と lockfile は自然な慣例を利用する。コンテナ等も必要なら mise タスクから操作する。`mise install` と `mise run setup` から再現できるようにする。すべてを mise 自身で代替する必要はない。タスクに description、usage、引数、危険操作の確認を定義し AI が `mise tasks` / help で発見できるようにする。

| タスク（名前の第一案）                      | 役割                           |
| ------------------------------------------- | ------------------------------ |
| setup                                       | 依存・hook・開発環境の初期構築 |
| dev / dev:stop                              | 必要なプロセスの起動・停止     |
| test / lint / fmt / fmt:check / typecheck   | 品質検証と整形                 |
| check                                       | 全品質検証                     |
| check:changed                               | 変更の影響範囲に限定した検証   |
| gen / build                                 | 生成・本番 build               |
| db:migrate / db:reset / db:seed             | DB を採用した場合              |
| test:e2e / test:e2e:smoke / demo:reset      | Web の検証                     |
| logs / logs:errors / logs:trace             | AI の調査                      |
| secrets:edit / deploy                       | 必要時のみ、対象・権限を明示   |
| docs:screenshots / docs:videos / docs:build | 必要時のみ                     |

実際に意味のある task だけ定義。並列時は [資源の割り当て](local-resources.md) を setup と起動・停止・検査で共有し、現在の環境と接続先を秘密抜きで確認できるようにする。危険な db:reset はローカル限定と明示確認、本番 deploy は別承認。[撤収](../deployment/decommissioning.md) の一覧・計画確認と削除を分ける。task の正確なコマンド、依存、exit code を検証する。非対話で失敗する操作を繰り返さず環境を調査する。

## Formatter と Linter

- TypeScript モノレポでは Markdown・JSON・package.json も含めて [Oxfmt](https://oxc.rs/docs/guide/usage/formatter/) を優先する。対応範囲を確認し、足りる場合は共通 formatter を追加しない。
- その他の構成は共通の Markdown・JSON に [dprint](https://dprint.dev/) を使う。例えば Go + SPA では web/ の TS・JS・JSX・TSX・package.json は Oxfmt、Go は Go 用 formatter が担当する。
- Go/Rust/Python は各言語の自然な formatter と厳格な linter を使う。ファイルごとに整形担当を一つに決め、対象一覧・除外・整形順・再実行時の差分を確認する。生成・外部コードの所有権に沿った除外と型検査、警告ゼロを維持する。採用バージョンの設定で検証する。

## Git hooks

新規は [Git 標準 hook](https://git-scm.com/docs/githooks) から mise の検査タスクを呼ぶ。例として実行可能な `.githooks/pre-commit` を管理し、setup で既存の hook と設定を確認した上で `git config --local core.hooksPath .githooks` を設定する。既存の hook や Git LFS の pre-push を無効化せず、必要なら統合する。pre-commit で index の内容を検査し、失敗時は終了値を伝える。必要に応じ secret scan、commit message check。指示されるまで GitHub Actions を作成しない。

## 変更範囲の判定

通常開発は変更近傍の test → 影響 package の test/typecheck → 必要な lint/fmt check。commit は staged change と依存グラフを基準に適切な検査だけ実行し、多大な時間をかけない。単純な directory filter による取りこぼしに注意。api/worker/web/cli の局所差分、packages/internal の逆依存、OpenAPI や migration、root 設定・tool/lockfile、rename/delete、複数 component の変更を扱う。docs/dev の Markdown のみなら関連文書検査。OpenAPI は生成と Web/CLI の検証、migration は [破壊的変更のレビュー](../capabilities/migrations.md)、migration lint と実 DB での新設・旧版からの移行検証。unknown な影響は安全側で全検証。

hook が未 stage の変更を勝手に stage/上書きしない。部分 stage と working tree の相違で検査がすり抜けないよう staged snapshot で検査、または安全に拒否・明示する。hook で fmt を実行する場合も対象と stage の扱いを明記し、検査モードを第一候補にする。全 E2E やネットワーク依存の外部リンクチェックは毎コミットで強制しない。関連 E2E は重要境界の変更時・リリース前に実施。`check` は全体検証の共通入口で将来 CI に載せられるようにする。

初期化時は正しい入力と違反入力、変更ごとの実行/スキップ、部分 stage、警告での失敗、生成物の除外、fmt 冪等性を実測する。tool の runtime/version や環境固有の制約は対象プロジェクトにだけ記録する。
