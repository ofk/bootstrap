# 保守ツールの実測 2026-12-14

macOS arm64、Git 2.55.0。既存の導入版で必要な機能と公式の設定仕様を確認して固定した。最新版への自動追随はしない。

- [mise のタスク](https://mise.jdx.dev/tasks/task-configuration) と [lockfile](https://mise.jdx.dev/dev-tools/mise-lock.html)。2026.12.5 の min_version は下限。versions で本体の完全一致を確認。引数なしでも description と usage の before_help を表示できる。トップレベル help は構文エラー。mise lock で4ツール×4環境の配布 URL とチェックサムを解決。ほかの OS・CPU での実行は未確認。
- [dprint CLI](https://dprint.dev/cli/) 0.57.0、[公式一覧](https://plugins.dprint.dev/info.json) の Markdown 0.31.1 と JSON 0.28.3 を固定。対象一覧と二度目の差分を確認する。ファイルの選択だけでは部分 stage の内容を保証できないため [Git hook](https://git-scm.com/docs/githooks) から [checkout-index](https://git-scm.com/docs/git-checkout-index) で隔離する。単一 hook で完結する。
- Python 3.13.17、[uv](https://docs.astral.sh/uv/concepts/projects/sync/) 0.13.5 と uv.lock。markdown-it-py 4.3.0 の table を有効化し、リンクとコードブロックを分ける。Ruff 0.17.7 と ty 1.4.0。見出しアンカーは単純なものに限定し、GitHub 固有の重複見出しや任意の HTML の解釈までは保証しない。
- [Gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 の dir --redact で選択内容を検査。合成文字列で失敗と非表示を確認。履歴全体の審査や秘密の完全検出とは区別する。

更新時は新規 setup、help、原本 SHA-256、整形冪等性、依存・削除・部分 stage、オフラインの hook 成否、ZIP の失敗保護を再試験。実施手順は [保守手順](../maintenance.md)。

## Python の型検査の分担

[ty の FAQ](https://docs.astral.sh/ty/reference/typing-faq/) と上記の固定版で確認。架空の関数で `ty check --error-on-warning` は int を返すと宣言して str を返す例を検出した。一方、未注釈の `def f(x): return x` は通った。同じ関数に `ruff check --select ANN` を実行すると ANN001 と ANN201 が報告された。Python の採用時には実際の依存、動的な型、明示的な Any、警告の終了値も調べる。保守用の設定をそのまま配布先に固定しない。

## 既存案件での部分導入

2026-12-14、macOS arm64 の一時リポジトリで [既存案件の手順](../../bootstrap/existing.md) の一部を実行した。例に使った言語やツールの版は採用の推奨値ではない。

- 独自配置の Ruby 2.6.10 の小さな CLI と Makefile を用意した。mise 2026.12.5 の setup・check タスクがないことを確認後、既存の make setup・make check を呼ぶタスクと help を追加した。Makefile とソースの差分はゼロ。配布入力のない clone で両方の入口が成功した。構文は正しいまま CLI の出力を変えると、従来の検査と mise 経由の検査がともに失敗した。ランタイム更新や実製品の CI は対象外。
- 別の最小例で Ruff 0.17.7 の F401 を使い、片方のファイルで未使用 import を解消し、もう一方で発生させた。前後とも違反は1件で、診断対象のパスが変わった。解消後は0件。総件数だけでは新規違反を識別できない。既知の違反と照合する仕組みの実装は利用先で判断する。

既存タスク、ランタイム、検査ツール、対象ファイルの区分が変わったら、旧手順の互換性、失敗時の終了値、違反の入れ替わりと再発を再検証する。

## 大容量資産

[Git LFS](https://git-lfs.com/) と [GitHub の登録手順](https://docs.github.com/en/repositories/working-with-files/managing-large-files/configuring-git-large-file-storage) を確認。3.8.1 の一時 repo で install --local、track、.gitattributes と架空 mp4 の登録を実施。check-attr は lfs、index はポインタ、commit 後 fsck は成功。ローカル git archive には実体が入った。[GitHub の source archive 設定](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-git-lfs-objects-in-archives-of-your-repository) は既定でポインタ。ホスト変更・導入時に別 clone、課金、アーカイブ、バックアップ実体を再検査する。リモート転送は未実施。
