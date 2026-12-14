# ADR 0024 閉域 Kubernetes の権限と復旧要件から PostgreSQL の配置を決める

Status: Accepted（2026-12-14）

## 背景

[本番環境の選定](0012-deployment-and-profiles.md) で想定する閉域 Kubernetes では、割り当てられた namespace だけを操作できることがある。クラスタ全体の権限を前提にせず、データの分離と復旧要件を満たしたい。

## 決定

利用可能なマネージド DB、基盤提供の DB、委譲された CloudNativePG を順に確認する。自前で停止を許容できれば単一 StatefulSet と PVC を基本にする。Operator の新設はクラスタ側の権限と運用体制がある場合に限る。バックアップ、復元と撤収の責任を明確にする。

## 代替案・影響

単一の StatefulSet だけで高可用性を保証しない。要件を満たす権限や運用体制がなければ基盤提供者と調整する。ローカルは認証・転送等の必要な契約を検証し、本番との差を記録する。提供サービス、権限、復旧目標が変われば [運用上の制約](../research/operations.md#kubernetes-と-postgresql-の運用権限) と照合し、採否と復元手順を再検証する。
