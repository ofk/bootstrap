# 保守手順

ルートの [作業指示](../AGENTS.md) と [保守索引](README.md)、該当 ADR、[配布入口](../bootstrap/README.md) を確認する。保守環境は macOS/Linux と Git、POSIX シェル、unzip を想定する。

## 初回と更新

[mise 2026.12.5](https://github.com/jdx/mise/releases/tag/v2026.12.5) を用意し、設定、タスク、hook と検査コードを読んでから実行する。

```sh
mise trust
mise install --locked
mise run setup
mise tasks
mise run check:changed --help
mise run check
```

[固定版](../mise.toml) と [mise.lock](../mise.lock) は macOS/Linux 各 arm64・x64。setup が uv.lock に従って .venv を同期し、dprint のプラグインを取得し、ローカルの core.hooksPath を .githooks にする。他の hook があれば停止する。既存の処理と統合する方法を検討してから進める。元が未設定で、この設定だけを取り消す場合は `git config --local --unset core.hooksPath`。初回・更新・キャッシュ消失時は通信可能な環境で setup を行う。

## 日常の検証

- `mise run fmt` は作業ツリーの Markdown、JSON、検査用 Python を整形。原本4点は対象外。`fmt:check` は確認だけ。
- `check:changed` は stage・未 stage・未追跡の和を作業ツリーの内容で検査する。`check:staged` は pre-commit と同じく index を一時展開する。検査コード・設定の未 stage 変更は先に分離する。自動 stage / stash しない。
- 配布・保守の文書だけなら対象の整形・JSON・秘密検査と全体の参照構造・Markdown・原本を確認する。削除・改名の旧パスも考慮する。ルート、ツール、その他の変更は全検査。`check` は常に全体。Gitleaks は検出補助なので差分の目視確認も行う。
- `test` は正常・違反と README の ZIP 設置。仕様・スクリプト変更は先に失敗を確認。整形の再実行、部分 stage を含む実コミットと [代表シナリオ](evaluations/scenarios.md) も確認する。外部 URL 全件の疎通は通常コミットから分離する。

更新時は mise 本体の照合、各ツール版、`mise lock`、`uv lock`、[プラグイン](../dprint.json) と原本の組合せを再確認。[調査](research/compatibility.md) と再評価条件を更新する。配布先の実行仕様は保守者の設定から独立させる。GitHub Actions は作らない。push・公開には個別の指示が必要。
