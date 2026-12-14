# Go 品質規約（第一選択）

Go 最新安定版と module/toolchain 互換性を確認して mise で固定。Go modules、標準 go test、go vet、golangci-lint、gofmt/gofumpt を第一候補。gofumpt や import 整列（goimports 等）の責務を重複させず、採用バージョンの golangci-lint schema（major 差に注意）を確認する。参考候補であって全 linter 一括有効化ではない。

特にエラーの未処理・握り潰し（errcheck、errorlint）、staticcheck/govet、unused/ineffassign、context 伝播と cancellation（contextcheck 等）、body/rows/close の漏れ（bodyclose、sqlclosecheck 等）、並行処理・race、SQL/HTTP、危険な型変換、不要な抽象化を防ぐ。gosec 等は対象と誤検知を評価し導入。採用版で各ルールの名前・機能・有効範囲を実測し、警告ゼロ。数値だけの関数行数・複雑度制限で不要分割を誘発しない。標準の型検査と重複する診断を無理に足さない。generated sqlc 等は手編集禁止、所有権に沿って lint 範囲を決定。

自然な Go module/internal/package layout。API + Worker が実際に共有する処理だけ内部 package に置く。context は request/worker から依存先へ伝播。error wrapping と errors.Is/As を適切に使い、通常の error を panic にしない。外部入力を検証し、本当に成立すべき不変条件は型・制約等で表現。interface は consumer の必要に応じ小さく。早すぎる汎用 repository/DI framework は避ける。

Unit は標準 testing、table-driven/subtest を必要に応じ活用。実 DB の integration、race 検査（対象 OS・依存・時間に応じ）、並行処理・境界・冪等性を検証。coverage は自作の testable logic について原則100%の意図を維持し、Go の実際の計測単位に合わせ gate を決める。通常コミットの時間を測り、変更 package と逆依存を検証する。全検証は別タスク。

Web は Huma + chi、PostgreSQL 採用時は pgx + sqlc、さらに永続 job が必要なら River を第一候補。Go embed の build 順、OpenAPI の生成、migration/DB の再現性を mise で統一。公式：[Go](https://go.dev/doc/)、[golangci-lint](https://golangci-lint.run/)、[Huma](https://huma.rocks/)、[chi](https://github.com/go-chi/chi)、[sqlc](https://sqlc.dev/)。
