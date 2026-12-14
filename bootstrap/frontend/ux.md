# UI 文言・画面パターン・Accessibility・国際化

UI は日本語が標準。ラベル・操作名・エラーは [SmartHR UI テキスト](https://smarthr.design/products/contents/ui-text/app-writing/) を参照し、その URL をプロジェクトの設計文書にも残す。デザインは [Refactoring UI](https://refactoringui.com/) の原則、shadcn の既存 layout・Blocks・テーマを優先。border の過剰使用、無意味なカード・装飾を避け、余白・背景・視覚階層で整理。

Workspace 切替、sidebar/breadcrumb、一覧・詳細・作成・編集、メンバーと設定を基本パターンとする。Loading / Empty / Error / Forbidden、非同期進捗・失敗・再試行、破壊的操作確認、未保存 form の離脱、長時間 job 中の他操作、検索/filter/sort と URL の同期を設計。Capability を共通判定し Role の条件を散在させない。UI の表示制御は server authorization の代替ではない。

Accessibility は [WCAG](https://www.w3.org/WAI/standards-guidelines/wcag/) を参照、AA を第一候補。標準コンポーネントの keyboard navigation、focus、dialog、label、semantic HTML、contrast、screen reader、error announcement を維持する。色だけで状態を示さない。必要に応じ axe 等で機械検査と keyboard 操作を検証する。

国際化は必要時のみ Web/GUI。CLI は英語のみ。Web の多言語 URL は `/ja/workspaces/...`、`/en/workspaces/...` 等。URL 言語が最優先、言語なし URL では最後に明示選択した user preference / browser 言語 / default の順で redirect。単言語の段階で言語付き routing や i18n を導入しない。API・Storage の階層は locale と独立。フロントで翻訳を管理し、Problem Details に追加する独自の code/params から表示する。日付・時刻・数値は locale/timezone に従う。UI の最後の言語選択を必要なら user_preferences に保存する。
