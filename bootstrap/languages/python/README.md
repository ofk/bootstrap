# Python 品質規約（採用時生成）

Python は固有の必要性がある時のみ。Python の版と依存の互換性を調べ、uv、Ruff（lint・format）、[ty](https://docs.astral.sh/ty/)、pytest を第一候補として固定する。具体設定は採用時に生成する。FastAPI は OpenAPI を生成し共通 Problem Details を実装する。DB/queue は本番先に適合させる。

型検査は厳格にする。ty の診断対象と重大度を確認し、警告も失敗させる。[未注釈の検出](https://docs.astral.sh/ty/reference/typing-faq/) は Ruff の ANN 系等で補う。型不一致・注釈漏れ・危険な Any を別々の違反例で検証し、依存ライブラリの型や必要な診断に不足があれば Pyright / mypy 等と比較する。

未処理例外、非同期 await と blocking I/O、context manager、リソース解放、外部入力の実行時 validation、security、import/unused、テストを重視。Ruff のカテゴリーを選択的に厳しくし、全ルール有効化や低価値な一律制限を避ける。警告ゼロ、型と lint を緩めない。設定の正常例・違反例を実測する。依存ロックと runtime の再現性、module layout は自然な慣例。共通 coverage/mock/TDD 方針を用途・計測に適応。参考：[Ruff](https://docs.astral.sh/ruff/)、[FastAPI](https://fastapi.tiangolo.com/)。
