# 品質・開発運用の背景

## AI と品質

提供された Oxc README の割れ窓理論：AI は既存コードを実例として使うため、初期の品質の下限が後続の実装を決める。設定の少なさではなく、必要十分な規律を最小限の設定で維持する。TypeScript では型消去・unsound な操作があるため type-aware lint、unsafe、Promise、named export、React Hooks など特に厳格。Go/Rust は同じ意図を自然な型システム・標準ツールで実現。Python は uv、Ruff、ty を優先し、未注釈の検出など型検査と lint の分担を採用時に検証する。数値制限だけの品質評価は不要な抽象化を誘発する。

提供 AGENTS の TDD、仕様としてのテスト、mock の制限、100% coverage を未検証コードの gate として使う思想を引き継いだ。coverage のための無意味な test/branch は禁止。Go や GUI 等は計測範囲を ADR で決める。元文書の「小さな修正なら先に実装」は、今回の ADR→TDD を優先し曖昧な逃げ道にしない。ファイル単位 unit test は言語に合わせ自然な責務単位へ一般化。原本の厳格さを弱めないが全ルールを一対一で移植しない。
