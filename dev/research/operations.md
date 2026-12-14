# 並列開発と運用の確認（2026-12-14）

## 作業ブランチの命名

[命名規約](../adr/0008-worktree-integration.md) の例を Git 2.55.0 の一時リポジトリで確認した。`feat/workspace-invitation`、`fix/123-session-expiration`、`codex/docs/deployment-guide` は [git check-ref-format --branch](https://git-scm.com/docs/git-check-ref-format) とブランチ作成に成功した。main を進めてから最初の名前で再び [git branch](https://git-scm.com/docs/git-branch) を実行すると拒否され、元の先端は変わらなかった。別件を `feat/workspace-invitation-reminder` として新しい先端から開始できた。利用先の命名規約・保護規則・実行環境の接頭辞が変われば再確認する。

## 統合と片付け

[git worktree](https://git-scm.com/docs/git-worktree) の通常削除は変更のある作業ツリーを保護する。無視ファイルや作業者の意図も別途確認する。[git branch -d](https://git-scm.com/docs/git-branch) の判定先は upstream の有無で変わるため、実際の統合先も照合する。

Git 2.55.0 の一時リポジトリで、同じ main から分岐した A・B を確認した。A の [fast-forward](https://git-scm.com/docs/git-merge) と通常のブランチ削除は成功。更新後の main に対する B の --ff-only と未統合の B の通常削除は拒否された。これは競合し得る順序の確認で、統合方式を固定するものではない。

GitHub の [Issue 連携](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) は既定ブランチを確認する。[マージキュー](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request-with-a-merge-queue) の待機と完了を区別し、[ブランチ自動削除](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches) と保護規則を確認する。実 PR、リモート操作、複数 worktree の実運用は未実施。利用先の権限、統合方式、ホスティング変更時に再検証する。

## ローカル資源

[配布例](../../bootstrap/development/local-resources.md) の18個の値を計算式と照合し、2案件×10スロット×幅10で全200番号が範囲内かつ一意であることを確認した。検証機の macOS の net.inet.ip.portrange.first / last は 49152–65535。[Linux の既定範囲](https://docs.kernel.org/networking/ip-sysctl.html) は 32768–60999。どのホストでも例示した番号が空いているとは限らない。

[mise の設定優先順位](https://mise.jdx.dev/configuration/environments.html)、[Compose の project name](https://docs.docker.com/compose/how-tos/project-name/)、[Cookie のポート間共有](https://www.rfc-editor.org/rfc/rfc6265.html#section-8.5) を確認した。端末、同時実行数、依存サービス、認証構成を変更したら予約範囲と分離を見直す。実際の同時起動・割り当て競合・停止は利用先で検証する。
