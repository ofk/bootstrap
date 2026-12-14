# ADR 0009 プロジェクト構成ごとに整形と検査の担当を決める

Status: Accepted（2026-12-14）

## 決定

[ADR 0006](0006-quality-and-testing.md) の品質基準を実現するため、利用先の構成ごとに整形の担当を決める。TypeScript モノレポでは Markdown・JSON を含め Oxfmt を優先する。それ以外では共通文書・JSON に dprint、言語固有の対象に各言語の formatter を使う。一つのファイルの整形担当は一つとする。

新規案件は Git 標準 hook から mise の検査を呼ぶ。TypeScript は型情報を使う Oxlint と独立した型検査を継続する。Python では uv、Ruff、ty を優先して検証する。

## 理由と影響

一律に dprint を追加すると、Oxfmt が十分な構成でも対象範囲が重なる。二重設定や整形の往復を避ける。新規では単一の検査入口を mise に集約できるため、Lefthook 等の追加ランナーを前提にしない。警告ゼロ、変更範囲の検査、既存 hook の保護は維持する。形式の対応、型診断、部分 stage の検査を採用版で確かめる。既存案件の一括移行は要求しない。[キット自体の保守環境](0001-maintenance-checks.md) と提供原本は変更しない。
