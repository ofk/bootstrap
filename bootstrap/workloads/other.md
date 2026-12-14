# GUI・Desktop・Library・その他

GUI/Desktop/Mobile の技術 stack は UNDECIDED。Tauri/Electron/native 等を無条件に採用しない。製品・配布・OS・デプロイ・セキュリティの要件を調査し ADR で決める。GUI の UI は指定なしで日本語。国際化は必要時のみ。Web と統合する場合は OpenAPI 等の公開契約・認証・認可を維持。業務ロジックを特定 UI に過度に依存させないが、将来を先回りした層を作らない。

Library は公開 interface、version/compatibility、配布形態、自然な言語構成、テストを重視。単体 CLI/Library/GUI へ Web の Workspace、DB、認証、queue を強制しない。共通 ADR、TDD、品質、mise、文書、秘密情報、ブラウザ分離等は適用する。未定技術は必要時の公式仕様調査と検証で決める。
