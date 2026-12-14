# Form・Table

テーブルが必要なら TanStack Table を第一候補にし、shadcn/ui Table と合成。独自表コンポーネントを先に作らない。cursor pagination の backend 契約を優先し、件数・filter・sort・loading/empty/error・row selection を必要な範囲で扱う。filter/sort の変更時に cursor をリセット。全件取得を前提にした table にしない。

Form は好みとして TanStack Form を第一候補にする。shadcn/ui の Field 等と layout を利用。[API client と同じ OpenAPI から生成したリクエストの Zod schema](api-query.md) を validators.onSubmit 等に渡し、制約を各フォームに重複して書かない。バックエンドが validation の正本。OpenAPI で表現できない業務制約や相関 validation はサーバーで保証し、フロントは必要な入力支援のみ。生成 schema の対応範囲は採用バージョンで確認。文字列入力から数値への変換、空欄・未指定・null の扱いを明示する。検証だけでフォームの値が変換されると仮定せず、実際に送る request を確認する。独自 refine/superRefine/transform 等はテストする。

公開エラーの code/params/field errors を日本語へ変換。未保存・二重送信・submit 中・失敗時入力保持・フォーカス・アクセシビリティを考慮。[業務 hook](api-query.md#アプリ側の責務) にキャッシュ更新を任せ、項目に表示したエラーは [meta](api-query.md#共通エラーと通知) で共通通知との重複を防ぐ。保存後に一覧の再取得だけが失敗した場合は、フォームの再送を促さない。必要な UI をまず標準コンポーネントで組み、独自デザインを作り込まない。

参照：[TanStack Table](https://tanstack.com/table/latest)、[TanStack Form](https://tanstack.com/form/latest/docs/framework/react/guides/validation)。
