# DB・非同期・Go で確認した境界（2026-12-14）

再現の目的は利用先で何を検証するかを絞ること。以下のバージョンを製品へ強制しない。macOS arm64、Go 1.27.4。

## 公開契約

- [Huma](https://huma.rocks/features/response-errors/) v2.41.0 と chi v5.5.0 の httptest で Error409Conflict は 409、application/problem+json、status・title・detail を返し、独自 code/params はなかった。OpenAPI の JSON 出力と [embed](https://pkg.go.dev/embed) の package 下の HTML 読み込みも確認。

## Huma と chi のルーティング

同じ Go、Huma、chi の版で [Huma のグループ](https://huma.rocks/features/groups/) とルーターの担当を比較した。httptest の通常 GET は ServeMux と chi の双方で 200 JSON、操作内の 404 は Problem Details、未登録パスの 404 は text/plain。GET だけを登録したパスの HEAD は ServeMux が 200、chi が 405。不許可メソッドの 405 の本文は前者が text/plain、後者は空だった。

[chi](https://github.com/go-chi/chi) の NotFound と MethodNotAllowed で業務 API の応答を統一できるが、独自の 405 では Allow が自動付与されなかった。[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.6) に従い実際の許可メソッドを返す。ルーター・middleware・運用経路を変更したら HEAD、OPTIONS、Allow、SPA fallback を再検証する。
