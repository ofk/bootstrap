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

## サービス撤収

[AWS の撤収プロセス](https://docs.aws.amazon.com/wellarchitected/2024-06-27/framework/cost_decomissioning_resources_implement_process.html) と [Kubernetes の PV 回収](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#reclaiming) を参照。PVC の削除だけで実体の消去・保持を判断しない。共有 DB・専有資源・保持中の監査記録を含むケースで、対象の識別から残存確認までを机上確認した。実環境へのデプロイ・削除は未実施。初回デプロイ、所有者・ストレージ設定・外部契約の変更時に実際の計画と照合する。

## Kubernetes と PostgreSQL の運用権限

[CloudNativePG](https://github.com/cloudnative-pg/cloudnative-pg) は Apache License 2.0 の [CNCF プロジェクト](https://www.cncf.io/projects/cloudnativepg/)。[PostgreSQL 本体のライセンス](https://www.postgresql.org/about/licence/) とは別に確認する。[接続には PostgreSQL を使う](https://cloudnative-pg.io/docs/1.31/architecture/) ためアプリの移行負担は小さい。CRD、フェイルオーバー、[バックアップ](https://cloudnative-pg.io/docs/1.31/backup/) と復元の手順は移行先への移植が必要。標準の移行手段で取り出せるか、権限や拡張も含めて確認する。

- [Microsoft の AKS 構築例](https://learn.microsoft.com/ja-jp/azure/aks/postgresql-ha-overview) はクラスタの準備を含む。[CNPG 1.31 の対応表](https://cloudnative-pg.io/docs/1.31/supported_releases/) では upstream の公式テスト対象は標準 Kubernetes。個々のディストリビューションでは対応版、ストレージ、イメージ、Webhook の通信を確認する。
- [Operator の権限](https://cloudnative-pg.io/docs/1.31/security/) と利用者の権限は別。[WATCH_NAMESPACE](https://cloudnative-pg.io/docs/1.31/operator_conf/) を限定しても Node 等の参照が必要。複数 Operator は CRD を共有し、同一クラスタでの併用はこの版の公式サポート外。
- [AKS の Microsoft Entra ID 認可](https://learn.microsoft.com/ja-jp/azure/aks/entra-id-authorization) では、カスタムリソースの操作とグループ・種類ごとの条件を確認する。通常の Deployment を作成できても CNPG の Cluster 作成権限は推定できない。[kubectl auth can-i](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/) は認可の確認に使える。
- [StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) による永続ストレージと PostgreSQL の複製・復旧は別に設計する。権限、配布版、バックアップ方式、復旧目標の変更時に [選定手順](../../bootstrap/deployment/kubernetes.md) を見直す。AKS 等の実クラスタでの導入、障害切替、復元試験は未実施。
