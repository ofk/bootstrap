# bootstrap

AI エージェントが新規プロジェクトの開発基盤を構築し、既存プロジェクトを段階的に改善するためのキット。開発方針と技術選定・検証の手順を配布する。

## セットアップ

POSIX 系のシェルと Git、curl、unzip を使う。取得対象はその時点の main。実行前に取得元と内容を確認する。

- **新規**では以下をすべて実行する。
- **既存**ではプロジェクトのルートへ移動し、`(` から `)` までを括弧ごと実行する。すでに `.bootstrap/` があれば上書きせずに停止する。再評価には手元の入力を使える。更新したい場合は既存の内容を確認し、必要なものを退避してから配置する。

```sh
mkdir my-project &&
cd my-project &&
git init &&

(
  set -eu
  if [ -e .bootstrap ] || [ -L .bootstrap ]; then
    printf '%s\n' '.bootstrap already exists; remove or move it explicitly.' >&2
    exit 1
  fi
  tmpdir=$(mktemp -d)
  trap 'rm -rf -- "$tmpdir"' EXIT
  curl -fL -o "$tmpdir/bootstrap.zip" https://github.com/ofk/bootstrap/archive/refs/heads/main.zip
  unzip -q "$tmpdir/bootstrap.zip" -d "$tmpdir"
  test -f "$tmpdir/bootstrap-main/bootstrap/README.md"
  printf '*\n' > "$tmpdir/bootstrap-main/bootstrap/.gitignore"
  mv "$tmpdir/bootstrap-main/bootstrap" .bootstrap
)
```

[ZIP を直接ダウンロード](https://github.com/ofk/bootstrap/archive/refs/heads/main.zip)して、展開した `bootstrap-main/bootstrap/` だけを `.bootstrap/` として配置し、その中の `.gitignore` に `*` を記述してもよい。配布元の開発文書や設定をコピーしない。

## 新規プロジェクトの初期化

プロジェクトのルートで Codex などの AI エージェントを起動し、新規プロジェクトでは次のように指示する。

> `.bootstrap/README.md` を読み、プロジェクトを初期化してください。必要な製品要件を確認し、ADR、開発環境、AGENTS.md、最小構成を作成・検証し、initial commit を作成してください。以降の開発もその方針に従って進めてください。
>
> 作りたいもの: （サービス・アプリケーションの説明）

## 既存プロジェクトの診断と改善

このキットを使ったことがない案件、掲載されていない言語やフレームワークを使う案件も対象。プロジェクトのルートで AI エージェントに依頼する。

### 全体を診断する

> `.bootstrap/README.md` を読み、既存プロジェクトとして診断してください。現在の技術、構成、ADR、開発・運用手順を尊重し、維持するものと改善候補を根拠付きで示してください。未掲載の技術でも、その環境に合う方法を検討してください。候補ごとに効果、影響範囲、リスク、依存関係、検証方法、戻し方を整理し、最初に着手する一件を提案してください。今回はファイルの変更やコミットを行わないでください。

### 一部だけを診断する

調べたい範囲が決まっていれば、全体診断を省いてもよい。

> `.bootstrap/README.md` を読み、既存の lint・整形・型検査だけを診断してください。現在の検査で保証できることと不足を整理し、新しい違反を増やさず段階的に厳しくする手順を提案してください。変更やコミットは行わないでください。

### 選んだ項目を実施する

実施する項目を具体的に指定する。次の例では文書とセットアップだけを扱う。

> `.bootstrap/README.md` を読み、既存プロジェクトで AI 向け資料の探索順の整理と、既存のセットアップ手順を呼び出す mise タスクの追加だけを実施してください。言語、UI、ディレクトリ構成、既存の操作と品質基準を維持してください。重要な判断は先に ADR に残し、振る舞いの変更は TDD で進め、検証した単位でコミットしてください。ほかの候補は保留し、残る課題を報告してください。

### 以前の判断を再評価する

> `.bootstrap/README.md` を読み、以前の採否と現在の実装を照合してください。前提が変わった項目、未解決の課題、新たに改善する価値のある点だけを報告してください。変更やコミットは行わないでください。

初期化・改善後は `.bootstrap/` を削除しても開発を継続できる。

## ライセンス

このキットと収録した提供原本には [CC0 1.0](LICENSE) を適用します。初期化したプロジェクトのライセンスは権利者が別途決めます。キットの LICENSE を製品にコピーする必要はありません。外部から導入するコード・フォント・画像などには各提供元の条件が適用されます。
