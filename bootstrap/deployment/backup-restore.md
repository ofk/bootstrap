# Backup / Restore（永続化の採用時）

永続データを採用したら、バックアップ方式を定義するだけでなく、初期段階にモックデータから別の空環境への復元演習を実施する。復元できることを確認して運用マニュアルに残す。RPO/RTO、周期、保持期間、暗号化、アクセス権、保管先、失敗検知、復元担当を決める。本番 DB を実験のために破壊しない。

小規模 PostgreSQL は pg_dump/pg_restore、必要に応じ WAL/PITR、RDS managed backup、K8s の PostgreSQL 適合ツール、PV snapshot/file backup、S3 version/backup 等を要件で選定。PVC は backup ではない。DB、Storage、暗号鍵、IdP 設定、queue、監査等の整合性を考慮する。検索は再構築可能な projection、必要に応じ reindex。復元で古いジョブが外部副作用を二重実行しないようにする。

演習：固定 seed（複数 user/workspace、業務データ、ファイル、必要なら job）→本番予定方式の backup→別の空 DB/storage→復元→migration/起動→データ件数・制約・認証/認可・ファイル整合・操作 smoke・削除済みデータ再削除を確認。時刻、結果、所要、未検証を記録。復元の再実行可能な手順と障害時の判断を dev/operations/backup-restore.md（セルフホスト利用者向けは docs/）に記す。定期的な再演習は運用に合わせ設定する。backup の保持終了・削除ポリシーも設計する。

[サービス終了時](decommissioning.md) は最終退避・照合を済ませ、保持するバックアップと復号手段の管理を引き継ぐ。復元演習と撤収演習の結果はそれぞれ記録する。
