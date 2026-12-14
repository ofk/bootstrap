# Web API client・TanStack Query

バックエンドから生成した [OpenAPI](../contracts/http-api.md) を言語間契約とし、同じ仕様から TypeScript の型、HTTP client、型付き Query Key と options、入力用 Zod schema を生成する。出力先は原則 src/api。生成コードは手編集禁止、lint 除外、意味を変えない fmt・型検査・build は実施する。修正は生成元・設定・自作 wrapper で行う。

## 利用側の要件

生成されたフックに依存せず、アプリが必要な options を組み合わせられること。フックも一緒に出力される場合は使わなくてよい。新規 SPA では次の利用例で生成器を比較する。比較用の API を製品に追加する必要はない。

| 利用先                           | 選定時に確かめること                                                                                                                            |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `useQuery`                       | path・query 引数から型付きの key と取得関数を含む options を作れ、応答型が推論される                                                            |
| `useSuspenseQueries`             | 例として Workspace と件数の options を一つの `queries` 配列に渡す。片方の応答を待たずにもう片方も開始し、分割代入した各結果がそれぞれの型を保つ |
| `useMutation`                    | 生成した options に成功時のキャッシュ更新等を合成でき、入力・応答の型を保つ。HTTP 409 等は失敗として処理される                                  |
| `useInfiniteQuery`               | 一覧の options に初回の値と次ページの判定を指定できる。初回の cursor 省略、次の cursor の送信、終端での停止を確認する                           |
| [TanStack Form](forms-tables.md) | 作成・更新リクエストの Zod schema を validator に渡せる。不正入力で送信せず、正常入力を mutation に渡せる                                       |

同一コンポーネントで独立した取得を複数の `useSuspenseQuery` に分けると、最初の suspend で後続の開始が遅れる。[並行取得](https://tanstack.com/query/latest/docs/framework/react/guides/parallel-queries) には `useSuspenseQueries` を使う。先行する応答が必要な取得は依存関係を明示する。

## 生成器の選定と再検証

1. 第一候補は [Kubb](https://www.kubb.dev/plugins/plugin-react-query/reference/options)。OpenAPI、TypeScript、client、React Query、Zod の各機能を組み合わせる。対象操作ごとに通常取得・無限取得・更新の出力を確認する。フックの生成を無効にすると無限取得の options も消える版がある。
2. 最新安定版 TypeScript と生成器の安定版から始める。実際の OpenAPI で生成器の起動、必要な export、生成物・利用例を含む [厳格な型検査](../languages/typescript/README.md)、実行、再生成差分を別々に確認する。特に `exactOptionalPropertyTypes`、省略と null、空 cursor と未指定、JSON の整数と安全に表現できる範囲を照合する。
3. 合わなければ [Hey API](https://heyapi.dev/docs/openapi/typescript/plugins/tanstack-query) や [Orval](https://orval.dev/docs/reference/configuration/output/) も同じ条件で比較する。旧 compiler API に依存する場合は生成環境だけの分離を検討し、必要な場合だけ next 等を試す。可変タグを避け、選定理由、具体版、lock、再生成手順を残す。型検査の除外・手編集・基準の緩和はしない。満たせない要件は明示して相談する。

## アプリ側の責務

TanStack Query を使う SPA に適用する。DEFAULT は `src/api/` に生成物、`src/hooks/api/use-*.ts` に業務操作の hooks、`src/lib/` 等に HTTP client、QueryClient、エラー変換、認証、App-Version の共通処理を置く。既存案件では配置や採用済みライブラリの違いだけで移行しない。

- **読み取り**。生成した options を画面から直接組み合わせてよい。取得ごとに薄い hook を作る必要はない。
- **書き込み（MUST）**。生成した options と `useMutation`、`useQueryClient` を使い、同じ業務操作はどの画面からも同じ mutation hook を経由する。関連キャッシュの更新は hook の `onSuccess` 等で保証する。更新対象が共通なら関数にまとめ、実行時の variables や応答から Workspace と対象を特定する。完了時に選択中の Workspace を使わない。
- **画面側**。ダイアログを閉じる、入力をリセットする、次の画面へ移るなどの処理は `mutate` の呼び出し側に置ける。連続実行や画面を離れた場合にも必要な処理をここに置かない。hook は原則として通知用の meta だけをオプションで受け取る。任意の options の展開で必須の callback を上書きさせない。

## キャッシュの更新範囲と完了条件

1. **範囲を決める（MUST）**。操作ごとに変わる詳細、親子の一覧、件数、集計、検索結果を特定する。生成した Query Key に Workspace、対象、filter、sort 等の取得条件を反映し、通常取得と無限取得でキーを共有しない。実際のキーで一致範囲を確認し、条件違いの関連一覧も更新する。無関係な Workspace や全キャッシュを一律に無効化しない。
2. **更新方法を選ぶ**。DEFAULT は `invalidateQueries`。更新後の完全な詳細が返り、取得値と同じ形式であれば `setQueryData` で直接置き換え、一覧だけを無効化できる。削除済みの値を残せない場合は該当データを除去する。楽観的更新は必要な場合に限り、競合する取得の停止、失敗時の復元と再同期まで設計する。
3. **何を待つか決める**。直後の表示や次の操作に必要な再取得は原則として `onSuccess` から Promise を返し、再取得中も `isPending` を維持する。独立した複数の更新は `Promise.all` でまとめられる。遅れてよい集計はバックグラウンドで更新できる。既定では無効化時にアクティブな Query を再取得する。未表示の遷移先の値が必要なら明示的に取得する。
4. **保存と再取得を区別する（MUST）**。無効化を待っても取得成功は保証されない。後続処理が最新値に依存する場合は取得結果まで確認する。保存成功後の再取得エラーを mutation の失敗として伝播させない。「保存しましたが、最新の一覧を取得できませんでした」などと伝え、読み取りだけを再試行できるようにする。

例として、Import に項目を追加したら詳細・項目一覧と件数を表示する一覧を更新する。分割送信では毎回の全件再取得を避け、まとめて同期する。[非同期処理](../capabilities/jobs.md) なら受付時は進捗を反映し、完了時に実際に変わったフォルダ内容や使用量を更新する。影響範囲が複雑なら操作と更新対象の対応を設計に残す。例のために Import やジョブを導入しない。

## 共通エラーと通知

HTTP client の interceptor 等で App-Version の送受信、認証、エラー正規化を共通化する。Query を経由しない通信も同じ契約を通す。再試行は型を確認した通信障害や一時的な失敗に絞り、未知のエラーを一律に 500 とみなさない。GET の性質と [POST の冪等性](../contracts/http-api.md) を考慮する。

- `QueryCache` と `MutationCache` の両方に共通のエラー処理を設ける。[API エラー](../contracts/http-api.md#エラー) の code・params を日本語に変換し、未知のエラーには安全な定型文を用意する。英語の detail を解析せず、[Base UI Toast](spa-ui.md) に通知を集約する。
- DEFAULT は `queryMeta` と `mutationMeta` を `Register` に型登録し、通常のエラー通知を調整できるようにする。例として `errorToast` を省略すれば既定文、`false` なら抑制、文字列なら差し替え、関数なら `(error: unknown, defaultMessage: string)` を受け取り日本語の文または抑制を表す `null` を返す。共有する Query の通知方針はキーごとに揃える。
- [フォーム](forms-tables.md) で項目に表示したエラーだけを抑制し、他の失敗まで隠さない。meta でキャッシュ更新、認証・認可や [バージョン互換性](../contracts/client-compatibility.md) の処理を無効にできないようにする。
- [認証必須の業務 API](../contracts/http-api.md#認証必須の業務-api) の 401 は HTTP client から [共通の認証処理](../capabilities/authentication.md#spa-の認証状態と画面遷移) に渡す。保存後の再取得でも失効処理を優先し、QueryCache・MutationCache で再び遷移したり通常の Toast を出したりしない。403 は権限不足として扱う。ログアウト・主体変更・権限変更時は古いデータを表示しない。

## 採用時の検証

- 実際の OpenAPI の正常・エラー応答から生成し、再生成差分、型検査、URL 結合、非 2xx の例外化、必要な export、契約同期、version header を確認する。
- 同じ更新を複数画面、連続送信、画面離脱で試す。詳細と条件違いの一覧、非表示の Query、別 Workspace、再取得の遅延・失敗を含め、更新漏れ・越境・二重送信がないことを確認する。非同期なら完了時の反映と polling 停止も検証する。
- Query と mutation の両方で既定通知・変更・抑制、項目エラーとの重複、未知エラー、401/403、ログアウト・主体変更・権限変更後の旧データの非表示を検証する。[TanStack Query](https://tanstack.com/query/latest) と生成器の採用版で再確認する。
