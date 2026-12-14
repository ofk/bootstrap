# 品質・開発運用の背景

## AI と品質

提供された Oxc README の割れ窓理論：AI は既存コードを実例として使うため、初期の品質の下限が後続の実装を決める。設定の少なさではなく、必要十分な規律を最小限の設定で維持する。TypeScript では型消去・unsound な操作があるため type-aware lint、unsafe、Promise、named export、React Hooks など特に厳格。Go/Rust は同じ意図を自然な型システム・標準ツールで実現。Python は uv、Ruff、ty を優先し、未注釈の検出など型検査と lint の分担を採用時に検証する。数値制限だけの品質評価は不要な抽象化を誘発する。

提供 AGENTS の TDD、仕様としてのテスト、mock の制限、100% coverage を未検証コードの gate として使う思想を引き継いだ。coverage のための無意味な test/branch は禁止。Go や GUI 等は計測範囲を ADR で決める。元文書の「小さな修正なら先に実装」は、今回の ADR→TDD を優先し曖昧な逃げ道にしない。ファイル単位 unit test は言語に合わせ自然な責務単位へ一般化。原本の厳格さを弱めないが全ルールを一対一で移植しない。

AI は毎回承認を求めずコミットする。以前の AGENTS の無断コミット禁止は今回の明示要件で置換。通常開発とリモート操作の指示を区別する。利用先では [作業ごとの worktree](../adr/0008-worktree-integration.md) と統合の直列化を採用する。正式リリースの宣言を境にローカル統合から PR 経由へ切り替える。マージの完了には片付けと解決済み Issue の確認まで含む。配布元の push・公開の権限は変わらない。コメント・ADR・コミット・テスト名は日本語。元資料の英語 UI は今回の指定で日本語に変更した。API/CLI の機械向け英語は維持。docs はコミット時点の利用方法、dev は内部設計・運用、ADR は判断履歴。

並列作業の一覧から目的を読み取れるよう、[作業ブランチの命名](../adr/0008-worktree-integration.md) ではコミットの type と短い説明を組み合わせる。対応する Issue があれば番号も含める。統合方式が変わっても名前は維持し、担当やローカル資源の割り当ては別に確認する。

mise を自己説明的な操作 API にし、Git 標準 hook から呼び出す。[整形の担当](../adr/0009-project-tooling.md) は TS モノレポなら Markdown・JSON を含め Oxfmt、それ以外は共通文書・JSON に dprint とし、言語用 formatter と重複させない。CI は必要になったら、初期化で GitHub Actions を作らない。変更ディレクトリと依存グラフを用いた検証でコミットを速くする。部分 stage、root/lock/OpenAPI などの取りこぼしを防ぐのは具体化の提案。E2E は重要だが常時全件は不要。

## 運用・セキュリティ

監査は初期から安全な設計で実施したいという要件。RFC 9457 相当の唯一の汎用監査形式は想定せず、ECS を参考にした最小イベント、OTel 相関、PostgreSQL 追記専用を第一案にした。重要更新と同一 transaction、拒否等は別経路、未分類 operation のテストを組み合わせる。独立 Object Lock 等は DB 管理者に対する改ざん耐性が必要な場合。完全 ECS 準拠を保証しない。クラウド監査は業務監査の代替でない。物理削除と監査保持を両立するため個人情報を最小化する。

AI が分析しやすいことから構造化ログ、OpenTelemetry/W3C Trace Context、CLI からログ検索を提案。メトリクス、trace、request ID、Worker まで相関。高 cardinality や秘密を出さない。全監視 stack を最初から立てない。キャッシュは計測して導入。

Hard Limit が最優先。Rate Limit、Quota、Concurrency、workspace allocation、Owner 内部制限を別概念として設計する。LLM の token・cost 等に備える。数値は製品ごとに決める。429/Retry-After と RFC 9457、IETF 仕様は採用時調査。バックアップは設定だけでなく実演習と運用マニュアルを初期に行う。[サービスの撤収](../adr/0025-decommissioning.md) も初回デプロイから管理し、一時環境での演習と本番削除の承認を分ける。Health/Graceful Shutdown/Timeout/Idempotency は標準的手法を採用するが stream や本番に合わせる。

age + SOPS を Git 管理の第一選択にする理由は別の場所も必ずしも安全でないから。平文・秘密鍵を保存しない、開発と本番の鍵を分離。クラウド基盤に適合する secrets を利用してもよい。K8s etcd の暗号化や RBAC まで考慮。意図的な iframe/CORS/外部 API 例外は確認・ADR・テスト。厳格な設定をむやみに解除しない。

## ローカル実験と docs

本番の依存契約から軽い local を作る。[プロジェクト別の範囲と worktree 別のスロット](../adr/0010-local-resources.md) で競合を減らす。待受を持たない案件のポート確保は不要。mise のみ、Compose、k3d、Wrangler、AWS emulator 等は実際の再現要件によって選ぶ。AWS の代替環境は必要な API、配布条件、再現できる失敗例で都度選ぶ。ローカル OIDC は使い捨てやすい Dex を優先する。固定実験 user を複数用意すると AI がログイン・共有・越境を安全に実験できる。日常の Chrome には他サービスの認証情報があるため使用・権限要求を禁止する。Playwright の独立 browser を使う。固定 synthetic fixture を Git 管理し、test と demo のデータを区別。SQL/API/CLI/UI を適宜使い分ける。

同じデモ環境でスクリーンショット・動画マニュアルを再現できる。軽量画像は Git、大容量は commit/release と結びついた外部保管と Git LFS を比較。docs を submodule に移す案は容量が問題になってから判断する。コミットごとの利用文書を維持する意図を失わない。
