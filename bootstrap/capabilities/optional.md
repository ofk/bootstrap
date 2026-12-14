# 条件付き／未定の機能

- 課金：必要なら Stripe を原則使用。決済・カード処理を手実装しない。webhook 署名、重複・順序、契約 entitlement の同期、利用 quota の別管理を設計。
- 通知：UNDECIDED。メール、アプリ内、Webhook 等は要求が出た時に AI と相談・ADR。機密・再送・重複・認可を考慮。Workspace 追加時の招待メールは初期不要。
- リアルタイム：要件に応じ SSE/WebSocket/Yjs 等を選ぶ。connection scope・再接続・順序・認可変更・timeout を設計。Yjs 多用は TS 採用の理由になり得る。
- Cache：計測して必要性を判断する。hit/miss、遅延、invalidation、workspace/user scope、認可変更、TTL を考慮。キャッシュをデータ正本にしない。
- Feature Flags：初期は専用管理システム不要。Role・Entitlement・Feature availability の結果を effective capabilities として返す。認可・契約・実行時 quota は内部で区別する。
- Import/Export：後回し可。大容量は upload/storage + job/Operation、streaming archive ZIP 等で memory を制限。format/schema version、認可、エラー、原子性・部分成功、期限付き download、削除を設計。全業務資源で初期実装しない。
- 国際化：必要時のみ Web/GUI。CLI は英語のみ。詳細は [UX](../frontend/ux.md)。
- SBOM/署名：未定。配布・供給網・運用要件で標準（例 SPDX/CycloneDX、署名方式）を調査する。初期から複雑な基盤を導入しない。
- マイクロサービス・大規模分散・multi-region：要求がなければ採用しない。独自認証基盤を作らない。
