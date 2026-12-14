# Web API client・TanStack Query

バックエンドから生成した [OpenAPI](../contracts/http-api.md) を言語間契約とし、同じ仕様から TypeScript の型、HTTP client、型付き Query Key と options、入力用 Zod schema を生成する。出力先は原則 src/api。生成コードは手編集禁止、lint 除外、意味を変えない fmt・型検査・build は実施する。修正は生成元・設定・自作 wrapper で行う。

## 利用側の要件

生成されたフックに依存せず、アプリが必要な options を組み合わせられること。フックも一緒に出力される場合は使わなくてよい。新規 SPA では次の利用例で生成器を比較する。比較用の API を製品に追加する必要はない。

| 利用先               | 選定時に確かめること                                                                                                                            |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `useQuery`           | path・query 引数から型付きの key と取得関数を含む options を作れ、応答型が推論される                                                            |
| `useSuspenseQueries` | 例として Workspace と件数の options を一つの `queries` 配列に渡す。片方の応答を待たずにもう片方も開始し、分割代入した各結果がそれぞれの型を保つ |
| `useMutation`        | 生成した options に成功時のキャッシュ更新等を合成でき、入力・応答の型を保つ。HTTP 409 等は失敗として処理される                                  |
| `useInfiniteQuery`   | 一覧の options に初回の値と次ページの判定を指定できる。初回の cursor 省略、次の cursor の送信、終端での停止を確認する                           |
| TanStack Form        | 作成・更新リクエストの Zod schema を validator に渡せる。不正入力で送信せず、正常入力を mutation に渡せる                                       |

同一コンポーネントで独立した取得を複数の `useSuspenseQuery` に分けると、最初の suspend で後続の開始が遅れる。[並行取得](https://tanstack.com/query/latest/docs/framework/react/guides/parallel-queries) には `useSuspenseQueries` を使う。先行する応答が必要な取得は依存関係を明示する。

## 生成器の選定と再検証

1. 第一候補は [Kubb](https://www.kubb.dev/plugins/plugin-react-query/reference/options)。OpenAPI、TypeScript、client、React Query、Zod の各機能を組み合わせる。対象操作ごとに通常取得・無限取得・更新の出力を確認する。フックの生成を無効にすると無限取得の options も消える版がある。
2. 最新安定版 TypeScript と生成器の安定版から始める。実際の OpenAPI で生成器の起動、必要な export、生成物・利用例を含む [厳格な型検査](../languages/typescript/README.md)、実行、再生成差分を別々に確認する。特に `exactOptionalPropertyTypes`、省略と null、空 cursor と未指定、JSON の整数と安全に表現できる範囲を照合する。
3. 合わなければ [Hey API](https://heyapi.dev/docs/openapi/typescript/plugins/tanstack-query) や [Orval](https://orval.dev/docs/reference/configuration/output/) も同じ条件で比較する。旧 compiler API に依存する場合は生成環境だけの分離を検討し、必要な場合だけ next 等を試す。可変タグを避け、選定理由、具体版、lock、再生成手順を残す。型検査の除外・手編集・基準の緩和はしない。満たせない要件は明示して相談する。
