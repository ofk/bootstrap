# TypeScript・SPA の採否を変える実測（2026-12-14）

Node 24.24.0、npm の公開タグを確認し、一時ディレクトリで比較。製品の固定値は作らない。

## 原本と適用範囲

- [Oxlint](https://oxc.rs/docs/guide/usage/linter/config-file-reference) 1.97.0、[型解析](https://oxc.rs/docs/guide/usage/linter/type-aware) oxlint-tsgolint 7.0.2009、[Oxfmt](https://oxc.rs/docs/guide/usage/formatter/config-file-reference) 0.82.0。原本 JSON 2点をインストール版の schema に照合。原本相当の paths、stylesheet と tsconfig を用意。自作の正常例、route の default、生成パス除外で lint・整形・再検査・tsc に成功。通常ファイルの default、void Promise、unsafe assignment/return/member access、未使用の抑制を検出。console.log の警告単独で終了値1。同じ Oxfmt と原本設定の一時コピーで Markdown のリストと JSON 配列を整形し、2件とも再検査に成功。別 backend の tsrs は未実測。更新時は backend 選択、カテゴリ、個別 rule と override の範囲を再確認。
- [Vitest](https://vitest.dev/guide/coverage) 5.1.2 と同版 coverage-v8。未実行関数があると100% gate で失敗（行・関数50%）。同じ例で直前の istanbul ignore next と v8 ignore next はそれぞれ @preserve 付きで対象だけを除外。変換器・provider 変更時は必ず対照例と比較する。
