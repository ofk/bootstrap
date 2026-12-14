# TypeScript・SPA の採否を変える実測（2026-12-14）

Node 24.24.0、npm の公開タグを確認し、一時ディレクトリで比較。製品の固定値は作らない。

## 原本と適用範囲

- [Oxlint](https://oxc.rs/docs/guide/usage/linter/config-file-reference) 1.97.0、[型解析](https://oxc.rs/docs/guide/usage/linter/type-aware) oxlint-tsgolint 7.0.2009、[Oxfmt](https://oxc.rs/docs/guide/usage/formatter/config-file-reference) 0.82.0。原本 JSON 2点をインストール版の schema に照合。原本相当の paths、stylesheet と tsconfig を用意。自作の正常例、route の default、生成パス除外で lint・整形・再検査・tsc に成功。通常ファイルの default、void Promise、unsafe assignment/return/member access、未使用の抑制を検出。console.log の警告単独で終了値1。同じ Oxfmt と原本設定の一時コピーで Markdown のリストと JSON 配列を整形し、2件とも再検査に成功。別 backend の tsrs は未実測。更新時は backend 選択、カテゴリ、個別 rule と override の範囲を再確認。
- [Vitest](https://vitest.dev/guide/coverage) 5.1.2 と同版 coverage-v8。未実行関数があると100% gate で失敗（行・関数50%）。同じ例で直前の istanbul ignore next と v8 ignore next はそれぞれ @preserve 付きで対象だけを除外。変換器・provider 変更時は必ず対照例と比較する。
- [React Router](https://reactrouter.com/how-to/spa) 8.5.4、同版 dev と [fs-routes](https://reactrouter.com/how-to/file-route-conventions)、Vite 8.4.2。ESM、ssr:false、flatRoutes、root と _index で typegen、build/client/index.html を確認。追加で React 19.3.1、同じ Router と Vite、TypeScript 7.0.2 を使用。明示した app/routes.ts で prefix に workspaces/:workspaceId、layout に Outlet を置き、index と members を登録。typegen、生成型の params.workspaceId を使う tsc、SPA ビルドで build/client/index.html を確認した。[明示ルート](https://reactrouter.com/start/framework/routing) を第一候補とする。ビルド中にローカル待受が必要だった。別の appDirectory、CDN、embed 採用時は直リンク・asset 404・API 404 も確認。
- [shadcn CLI](https://ui.shadcn.com/docs/cli) 4.24.1。preset decode bYOe で nova / neutral / noto-sans / tabler / small を確認。Base UI は init の --base base で別指定。コードの固定は不要。実導入時に registry と取得物、CSS・配置・型検査を確認する。
