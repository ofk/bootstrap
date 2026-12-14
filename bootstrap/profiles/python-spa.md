# Python + SPA（例外）

Python 固有の ML、データ処理、ライブラリ等に明確な採用理由がある場合のみ。API は FastAPI、SPA は共通仕様。api/、web/、worker/、cli/ を必要な範囲でフラットに配置する。共通コードは自然な Python package に置く。ルート VERSION を正本とする。DB・migration・queue は本番環境に適合する実装を選定し、Go の pgx/sqlc/River を強制しない。OpenAPI を生成し、クライアントの言語横断契約を維持する。Python から静的配信するか CDN 等かは本番に合わせる。開発は Vite proxy を利用する。

uv、Ruff、ty、pytest 等の設定は [Python](../languages/python/README.md) に従って採用時に調査・具体化する。
