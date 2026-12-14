# 検索（条件付き）

実データに近い件数、言語、短い検索語、表記揺れを含む fixture で、必要な結果が返るか、応答時間と更新負荷が許容範囲かを測る。要件に合う段階から選ぶ。

1. 完全一致、絞り込み、単純な部分一致は PostgreSQL を使う。対象言語と要件に合えば標準の全文検索も使える。
2. 部分一致の高速化や類似検索には [pg_trgm](https://www.postgresql.org/docs/current/pgtrgm.html) を優先する。公式配布の contrib 拡張であり、本番・復元先での提供、導入権限、短い語での索引の効き方を確認する。
3. 日本語の形態素解析、表記揺れ、関連度順、複数項目の横断、ハイライト、ファセット、サジェスト等が重要なら [OpenSearch](https://opensearch.org/) を第一候補にする。先に PostgreSQL 拡張を試す必要はない。必要な解析プラグイン、運用権限、コストを確認する。

[PGroonga](https://pgroonga.github.io/) や pg_bigm は OpenSearch を運用できない場合や明確な利点を確認した場合の比較候補。DB イメージ、マネージド DB での提供、メジャー更新、索引再構築、バックアップからの復元まで運用可能か確かめる。

OpenSearch は業務 DB（原則 PostgreSQL）を正本として再構築可能な projection。更新と同期 job の登録（外部 queue なら送信意図の記録）を同一 DB transaction で行い、HTTP 中に同期 index を更新しない。差分同期、delete、冪等な update、version/順序逆転対策、retry、全件 reindex、失敗調査、alias 切替等を設計する。

共有 index は document の workspace ID と server-side scope filter を必須にし、client 入力の scope を信用しない。検索結果、count、aggregation、autocomplete、suggestion、highlight、直接 get から越境しないことをテストする。認可・削除の反映遅延が問題なら最新 DB 権限を確認して返す。Workspace 単位 index か共有 index かは規模・運用・安全性で決める。RLS は PostgreSQL の境界であり検索に自動伝播しない。
