# SPA・UI の標準構成

SSR なしの SPA。React Router の Framework Mode（`ssr: false`）を明示された好みとして優先し、採用時点の最新安定版を使う。SPA mode でも build 時に root の prerender がある。モジュール評価・初期描画で window 等に依存しない。サーバー常駐を前提にせず、実行時の取得は clientLoader や Query に寄せる。

[ルート定義](https://reactrouter.com/start/framework/routing) は原則 `app/routes.ts` に明示する。`layout` で URL を増やさず共通画面を挟み、`prefix` でレイアウトを増やさず Workspace 等の URL をまとめる。ファイル配置に合わせて URL を変えない。[ファイル規約](https://reactrouter.com/how-to/file-route-conventions) は既存慣例や画面構成に合う場合の選択肢。app/root.tsx、各 layout の Outlet、生成型と build 出力を確認する。SPA 配信、API との分離、Vite proxy は [HTTP 運用](../contracts/http-runtime.md)。TypeScript は採用時点の最新版を基準に、関連 tool の互換性を確認して固定。

## UI ライブラリ・好み

shadcn/ui + Tailwind CSS。shadcn preset は Base UI / Nova / Neutral / Noto Sans / Tabler Icons / Small radius。指定・技術変更があれば更新できる好み。monorepo は packages/ui、その他は公式の標準配置。採用バージョンの CLI・registry で実際の preset を確認する。Base UI の指定と見た目の preset は別の指定になり得る。生成後の components.json、alias、CSS、フォントと日本語の fallback、アイコンを確認する。通知は [Base UI Toast](https://base-ui.com/react/components/toast) に集約する。

## モーダル

[Base UI Dialog](https://base-ui.com/react/components/dialog) にフォーカスとキーボード操作を任せる。単独のダイアログはその場で制御できる。複数のダイアログ、一覧の各行からの起動、確認結果を待つ処理には [overlay-kit](https://github.com/toss/overlay-kit) を第一候補とし、呼び出し、対象データ、開閉、結果の返却、破棄をまとめる。各画面にモーダルごとの useState と選択対象を増やさない。取消・Escape・画面遷移でも待機中の Promise を解決し、二重実行の防止、閉じるアニメーション後の破棄、入れ子のフォーカス復帰をテストする。必要になるまで依存を入れない。

## プロトタイプからカスタマイズまで

1. プロトタイプでは画面配置と導線を優先する。shadcn/ui の取得ソースは生成コード扱いで手編集禁止。意味を変えない整形のみ許可する。lint 対象外（自作コードを混ぜない）、型検査・build は対象。更新は再取得・整形する。
2. 業務機能の構築中は公式テーマ、props、合成、アプリ側 wrapper、既存 Blocks を優先する。
3. 画面構成が固まった後、必要な部品だけカスタマイズを検討する。直接編集は明示的な承認と ADR を経て対象を自作管理に移し、lint・テストの対象に戻す。再取得で上書きせず、上流の修正を取り込む手順を決める。

まず shadcn の layout、component、field、table、sidebar 等で構築。独自デザインから始めない。余白・背景・文字の階層を使い、border・カードの多重化や不必要な装飾で区切らない。UI 文言は指定なしでは日本語。以下の外部 URL を生成先の UI 設計文書にも残し更新に追随する。

- [SmartHR Design System: UI テキスト](https://smarthr.design/products/contents/ui-text/app-writing/)
- [Refactoring UI](https://refactoringui.com/)（Adam Wathan / Steve Schoger。特に border の多用を避ける等の原則）
- [React Router SPA Mode](https://reactrouter.com/how-to/spa)
- [shadcn/ui](https://ui.shadcn.com/)

詳細：[UX](ux.md)、[API/Query](api-query.md)、[Form/Table](forms-tables.md)。
