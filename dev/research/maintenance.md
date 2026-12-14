# 保守ツールの実測 2026-12-14

macOS arm64、Git 2.55.0。既存の導入版で必要な機能と公式の設定仕様を確認して固定した。最新版への自動追随はしない。

- [mise のタスク](https://mise.jdx.dev/tasks/task-configuration) と [lockfile](https://mise.jdx.dev/dev-tools/mise-lock.html)。2026.12.5 の min_version は下限。versions で本体の完全一致を確認。引数なしでも description と usage の before_help を表示できる。トップレベル help は構文エラー。mise lock で4ツール×4環境の配布 URL とチェックサムを解決。ほかの OS・CPU での実行は未確認。
- [dprint CLI](https://dprint.dev/cli/) 0.57.0、[公式一覧](https://plugins.dprint.dev/info.json) の Markdown 0.31.1 と JSON 0.28.3 を固定。対象一覧と二度目の差分を確認する。ファイルの選択だけでは部分 stage の内容を保証できないため [Git hook](https://git-scm.com/docs/githooks) から [checkout-index](https://git-scm.com/docs/git-checkout-index) で隔離する。単一 hook で完結する。
- Python 3.13.17、[uv](https://docs.astral.sh/uv/concepts/projects/sync/) 0.13.5 と uv.lock。markdown-it-py 4.3.0 の table を有効化し、リンクとコードブロックを分ける。Ruff 0.17.7 と ty 1.4.0。見出しアンカーは単純なものに限定し、GitHub 固有の重複見出しや任意の HTML の解釈までは保証しない。
- [Gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 の dir --redact で選択内容を検査。合成文字列で失敗と非表示を確認。履歴全体の審査や秘密の完全検出とは区別する。

更新時は新規 setup、help、原本 SHA-256、整形冪等性、依存・削除・部分 stage、オフラインの hook 成否、ZIP の失敗保護を再試験。実施手順は [保守手順](../maintenance.md)。
