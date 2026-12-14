# TypeScript 品質規約

TypeScript は静的型検査をするが型消去・unsound な回避手段があり、実行時入力は別途検証する。TypeScript 最新安定版を基本とし、Node/pnpm/Oxc と採用するフレームワーク・生成器の互換性を確認して固定。品質の第一選択は Oxlint、Oxfmt、独立した型検査（tsc 等、採用時点の標準）、Vitest 等。型情報 lint は対応 backend（oxlint-tsgolint 等）も導入。TS モノレポでは Oxfmt に Markdown・JSON もまとめる。その他は [共通文書の整形方針](../../development/tooling.md) に従い、Oxfmt は TS/JS/JSX/TSX、package.json、import/Tailwind 整列を担当する。dprint と対象を重複させない。

## 参考原本

[Oxc ポリシー](references/oxc/README.md) と同ディレクトリの [.oxlintrc.json](references/oxc/.oxlintrc.json)、[.oxfmtrc.json](references/oxc/.oxfmtrc.json) をセットで読む。これは実際に採用された厳格な TS monorepo の水準を示す REFERENCE。丸ごと保持するが、生成先の path、schema、plugin、rule、alias、stylesheet、test/route override を採用版に合わせて具体化する。提供原本の CI 記述は既存 CI の品質を意味し、指示なしの GitHub CI 新設を意味しない。reference のディレクトリに開発時依存しない。

correctness error、perf/suspicious warn、denyWarnings、type-aware、unused suppression error を維持。any、unsafe type operations、不適切な assertion、non-null assertion、floating promises（void 回避を含む）、misused promises、switch exhaustiveness、循環 import、named export、React hooks、a11y、テスト品質を重視。個々の値は参考原本で確認し、品質の意図と実際の所有範囲を優先する。framework default export、CLI stdout、test fixture 等の例外は限定する。Oxc 自身の型情報 lint を typecheck の代替としない。

Oxlint の [型解析](https://oxc.rs/docs/guide/usage/linter/type-aware) は採用版の対応 backend と選択順を確認する。原本の options が読み込めても、型付きでしか検出できない違反、警告だけのコード、不要な抑制を別々に失敗させる。routes 配下の自作 helper や packages/ui の自作コンポーネントに除外を波及させない。実際のルートだけ default export を許可し、React Router の app/ と原本の src/ の違いに注意する。

## 型検査の出発点（採用版で実測）

動作する限り厳しい構成にする。以下を起点に未使用の検出、例外、実行環境固有の型なども lint と分担して検証する。新しい既定値や廃止設定を確認し、選んだ基準を変更を通すために緩めない。[API 生成](../../frontend/api-query.md) を採用する場合も生成物を含めて確認する。

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "forceConsistentCasingInFileNames": true
  }
}
```

module/moduleResolution/target/lib/JSX 等は実行環境で選ぶ。新しい compiler option や既定値変更を確認。ライブラリ型の問題を黙らせる設定を無条件で導入しない。

## 実装の慣例

自作 module は named export、公開契約と内部 file を分離。実 consumer のない export を増やさない。React hooks は named import、createContext と React 型は `import React from "react"` と `React.createContext` / `React.ReactNode` を好みの参考とし、型 import・lint・最新 React の慣例に適応する。Node 不変条件は node:assert/strict、browser は es-toolkit invariant 等（既存依存を優先し専用依存を無理に追加しない）。Zod 等は宣言的 schema の再テストではなく公開 validation と独自 refine/transform を検証。

Vitest は co-located test を第一候補、`it` 名は日本語で保証内容を書く。テストで条件分岐・意味のない mock を増やさない。coverage は testable な自作コードの100%を原則 gate とする。計測は V8、除外は採用版で効く Istanbul 形式の `istanbul ignore next` を第一候補として実測（provider により異なる）。行数指定や ignore start/stop の広範囲除外を避ける。process 終了等の例外は隣接挙動の保証と理由を記載する。

## 運用

pnpm workspace root なら必要に応じ -w。mise で runtime/manager、project devDependencies/lock で関連 tools を固定。通常 oxlint --fix → oxfmt → oxfmt --check / oxlint / typecheck / test。生成コードも必要な fmt、型検査、build。CLI は console の正当な出力を局所 override。ルート・generated path・shadcn の除外を実配置に調整。変更範囲は pnpm filter と workspace graph、root 設定・lock・OpenAPI の波及を考慮。原本の sandbox 固有事情は一般化しない。online install や権限操作は実際の環境・ユーザー承認に従う。
