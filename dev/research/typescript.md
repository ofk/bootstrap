# TypeScript・SPA の採否を変える実測（2026-12-14）

Node 24.24.0、npm の公開タグを確認し、一時ディレクトリで比較。製品の固定値は作らない。[画面の構成](../adr/0021-spa-ui.md)、[生成器の選定](../adr/0022-generated-clients.md) と [利用先の手順](../../bootstrap/frontend/api-query.md) を参照。

## 生成と型検査を分離する

[Hey API](https://heyapi.dev/openapi-ts/get-started) の [公開タグ](https://registry.npmjs.org/-/package/@hey-api/openapi-ts/dist-tags) と [TypeScript](https://registry.npmjs.org/-/package/typescript/dist-tags) を確認。GET の 200 と 409 を持つ OpenAPI 3.1、defaultPlugins、[fetch](https://heyapi.dev/openapi-ts/clients/fetch)、Query、Zod で試験した。

| 生成環境                                  | 観測                                                                  |
| ----------------------------------------- | --------------------------------------------------------------------- |
| stable 0.99.0 + TS 7.0.2                  | peer は許容するが起動時に SyntaxKind.AnyKeyword で失敗                |
| 同じ stable + TS 6.0.3 を隔離             | 生成成功                                                              |
| next 0.0.0-next-20260930190945 + TS 7.0.2 | 生成成功。index の再 export と client の baseUrl、throwOnError を確認 |

後二者の生成ソースを個別に TS 7.0.2、ESNext、bundler、[配布の厳格な設定](../../bootstrap/languages/typescript/README.md) で検査。どちらも同梱 client/core の optional 値に関して12件のエラー。設定ファイルを含めた場合は別途任意 plugin の型解決にも注意。設定緩和・生成物除外は採用しない。

比較例として openapi-typescript 7.13.0（生成は TS 5.9.3 に隔離）で paths、Hey API stable + TS 6.0.3 で型と Zod のみを生成。openapi-fetch 0.17.0、openapi-react-query 0.5.4 で queryOptions を構成し TS 7.0.2 の同条件で型検査成功。実 API の認証・エラー・mutation は未検証。実際の契約、TS、plugin 更新時は安定版から生成、型、実行、再生成を確認する。

## TanStack Query と Form を利用する比較

前節の単発 GET で残った課題を調べた。Huma 2.41.0 から Workspace、件数、cursor 付き一覧、作成を含む OpenAPI 3.1 を生成。TypeScript 7.0.2、TanStack React Query 5.108.7、React Form 1.33.6、Zod 4.6.7 を使い、生成物も含めて厳格な設定で検査した。比較条件は [並行取得](https://tanstack.com/query/latest/docs/framework/react/guides/parallel-queries) と [フォーム検証](https://tanstack.com/form/latest/docs/framework/react/guides/validation) を含む。

| 構成                                                                                                             | 結果と注意点                                                                                                                                                      |
| ---------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Kubb](https://www.kubb.dev/plugins/plugin-react-query/reference/options) CLI 5.41.5、plugin-react-query 5.14.12 | 通常・更新・無限取得の options、Zod、異なる結果型を保つ useSuspenseQueries、生成物を含む型検査が通った。hooks を無効にすると無限取得の options も出力されなかった |
| [Hey API](https://heyapi.dev/docs/openapi/typescript/plugins/tanstack-query) の上記 stable と next               | 利用側に必要な options と Zod は生成できた。生成環境を分けても client/core の型エラー12件が再現した                                                               |
| [Orval](https://orval.dev/docs/reference/configuration/output/) 8.53.0                                           | 通常の options では skipToken の型が干渉し、Suspense 専用出力でも推論を維持できなかった。共通変換関数を介すと型アサーションなしで通った                           |
| [openapi-react-query](https://openapi-ts.dev/openapi-react-query/) 0.5.4                                         | 前節の queryOptions だけでは不足。更新・無限取得の options と Zod に別の実装や生成手段が必要。全操作の実行比較は対象外                                            |

上の3構成では模擬 HTTP で独立した GET 2件の並行開始、次ページ取得と終端停止、不正入力の拒否、正常入力での更新、409 の失敗処理を確認。実行と型検査の成否は独立に判定した。実環境の認証、権限変更時のキャッシュ破棄、再生成の再現性は採用する契約で再検証する。

- Kubb は `hooks: true` で生成し、アプリでは options を使った。[TypeScript plugin](https://kubb.dev/plugins/plugin-ts/reference/options) の `optionalType: "questionTokenAndUndefined"` を利用。初回 cursor が空文字なら仕様に応じて serializer で省略する。Huma の int64 は既定で bigint になった。安全な整数範囲の件数に限って number を選び、範囲を保証できない列には一律適用しない。
- Orval は tsconfig を指定し、Zod の `exactOptional: true` と fetch の `forceSuccessResponse: true` を使用。エラー応答が成功値にならないことを確認する。
- 生成器・plugin・コンパイラ・利用ライブラリの更新時に同じ入出力で比較する。フックの副生成や補助関数の要否は版に依存する。

## 更新後の再取得と通知

[更新後の無効化](https://tanstack.com/query/latest/docs/framework/react/guides/invalidations-from-mutations) と [QueryClient](https://tanstack.com/query/latest/docs/framework/react/reference/classes/QueryClient) の挙動を `@tanstack/query-core` 5.108.7 で確認した。QueryObserver と MutationObserver を使い、再試行を止め、更新成功後の取得を手動で解決・拒否した。以下の `throwOnError` は `invalidateQueries` の第2引数。

| hook の onSuccess に相当する処理          | 再取得中 | 再取得後の mutation | エラーを受けた Cache |
| ----------------------------------------- | -------- | ------------------- | -------------------- |
| 無効化の Promise を返さず、取得成功       | success  | success             | なし                 |
| Promise を返し、取得成功                  | pending  | success             | なし                 |
| Promise を返し、取得失敗（既定）          | pending  | success             | Query                |
| `throwOnError: true` で拒否をそのまま返す | pending  | error               | Query と Mutation    |

同一 Workspace・対象のページ違いを含む模擬キーを部分一致で無効化した。購読中のページは再取得され、非購読のページは旧値を保持したまま無効になり、別 Workspace は影響を受けなかった。[連続実行](https://tanstack.com/query/latest/docs/framework/react/guides/mutations#consecutive-mutations) 2回では observer 設定の onSuccess は2回、各 mutate に渡したものは最後の1回だけ実行された。

[応答での直接更新](https://tanstack.com/query/latest/docs/framework/react/guides/updates-from-mutation-responses) と [meta の型登録](https://tanstack.com/query/latest/docs/framework/react/typescript#registering-global-meta) は公式仕様を確認した。errorToast の値と意味はキットの例。Query・生成器・API・通知方法の変更時は実際の生成キー、React の画面離脱、再取得の成否、項目エラーと Toast の重複を利用先で再検証する。

## 原本と適用範囲

- [Oxlint](https://oxc.rs/docs/guide/usage/linter/config-file-reference) 1.97.0、[型解析](https://oxc.rs/docs/guide/usage/linter/type-aware) oxlint-tsgolint 7.0.2009、[Oxfmt](https://oxc.rs/docs/guide/usage/formatter/config-file-reference) 0.82.0。原本 JSON 2点をインストール版の schema に照合。原本相当の paths、stylesheet と tsconfig を用意。自作の正常例、route の default、生成パス除外で lint・整形・再検査・tsc に成功。通常ファイルの default、void Promise、unsafe assignment/return/member access、未使用の抑制を検出。console.log の警告単独で終了値1。同じ Oxfmt と原本設定の一時コピーで Markdown のリストと JSON 配列を整形し、2件とも再検査に成功。別 backend の tsrs は未実測。更新時は backend 選択、カテゴリ、個別 rule と override の範囲を再確認。
- [Vitest](https://vitest.dev/guide/coverage) 5.1.2 と同版 coverage-v8。未実行関数があると100% gate で失敗（行・関数50%）。同じ例で直前の istanbul ignore next と v8 ignore next はそれぞれ @preserve 付きで対象だけを除外。変換器・provider 変更時は必ず対照例と比較する。
- [React Router](https://reactrouter.com/how-to/spa) 8.5.4、同版 dev と [fs-routes](https://reactrouter.com/how-to/file-route-conventions)、Vite 8.4.2。ESM、ssr:false、flatRoutes、root と _index で typegen、build/client/index.html を確認。追加で React 19.3.1、同じ Router と Vite、TypeScript 7.0.2 を使用。明示した app/routes.ts で prefix に workspaces/:workspaceId、layout に Outlet を置き、index と members を登録。typegen、生成型の params.workspaceId を使う tsc、SPA ビルドで build/client/index.html を確認した。[明示ルート](https://reactrouter.com/start/framework/routing) を第一候補とする。ビルド中にローカル待受が必要だった。別の appDirectory、CDN、embed 採用時は直リンク・asset 404・API 404 も確認。
- [shadcn CLI](https://ui.shadcn.com/docs/cli) 4.24.1。preset decode bYOe で nova / neutral / noto-sans / tabler / small を確認。Base UI は init の --base base で別指定。コードの固定は不要。実導入時に registry と取得物、CSS・配置・型検査を確認する。
- [Base UI Dialog](https://base-ui.com/react/components/dialog)・[Toast](https://base-ui.com/react/components/toast) と [overlay-kit](https://github.com/toss/overlay-kit) の役割を照合。入れ子、キャンセル、画面遷移時の待機解除、フォーカス復帰は実ブラウザでは未検証。
