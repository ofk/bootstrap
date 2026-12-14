# 閉域 Kubernetes

Web サービスの仮デプロイ先。クラスタ管理権限を持たず、割り当てられた namespace 内でアプリを運用する利用者を想定する。Go + SPA を基本に、DB・Storage・River・独立した Worker Pod は必要な場合だけ選ぶ。

基盤の運用分担、利用できる API と権限、ネットワークと外部接続、イメージの取得元、Ingress、IdP、StorageClass、容量・Pod の制約を確認する。証明書・秘密管理・監視も既存基盤を優先し、クラスタ単位の権限を必要とする Operator をアプリの初期化に含めない。

## PostgreSQL が必要な場合

[データ分離](../capabilities/postgresql.md)、接続条件、許容停止時間、[復旧目標と復元手順](backup-restore.md) を満たす構成を次の順で確認する。

1. 接続と利用が許可されたマネージド PostgreSQL。
2. 基盤側が運用する既存の PostgreSQL。DB・ロール・バックアップの管理者を確認する。
3. 基盤側が提供する [CloudNativePG](https://cloudnative-pg.io/)（CNPG）。自分の namespace が監視対象で必要なカスタムリソースを操作できる場合、または基盤側で DB を払い出せる場合に利用する。
4. namespace 内で自前運用し、単一インスタンスの停止を許容できる場合は、PostgreSQL 公式イメージ、[StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)（`replicas: 1`）、PVC、Service、Secret を基本とする。DB と障害範囲を分けた保存先へ定期バックアップを取り、別環境への復元を検証する。PVC の確保だけではバックアップにならない。

StatefulSet の replica 数を増やすだけでは PostgreSQL の複製や自動フェイルオーバーは実現しない。高可用性や特定時点への復旧が必要で要件を満たせない場合は、基盤担当者と構成を調整する。クラスタ単位の権限と継続運用の体制がある場合は CNPG の新規導入も比較する。

### CloudNativePG の利用可否

[AKS での導入例](https://learn.microsoft.com/ja-jp/azure/aks/postgresql-ha-overview) があっても、各クラスタでの提供状況、[対応 Kubernetes 版](https://cloudnative-pg.io/docs/1.31/supported_releases/)、ストレージの供給、Webhook への到達性を確認する。[監視範囲](https://cloudnative-pg.io/docs/1.31/operator_conf/) を限定しても CRD は共有され、導入には [クラスタ単位の権限](https://cloudnative-pg.io/docs/1.31/security/) が必要になる。リンク先は 1.31 の例。採用版の要件を確認し、プロジェクトごとに Operator を重複導入しない。

許可された環境での確認例（`NS` は割り当てられた namespace）。実際に使う操作と実行主体に合わせる。[AKS の認可](https://learn.microsoft.com/ja-jp/azure/aks/entra-id-authorization) では、通常の Deployment とカスタムリソースの操作権限を分けて調べる。

```sh
kubectl api-resources --api-group=postgresql.cnpg.io
kubectl auth can-i create clusters.postgresql.cnpg.io -n "$NS"
kubectl auth can-i create backups.postgresql.cnpg.io -n "$NS"
```

結果から分かるのは API の公開と認可の範囲。Operator の稼働、監視対象、実際の作成可否、復元成功は別に確認する。アプリからは通常の PostgreSQL 接続を使い、CRD、バックアップ設定、切替手順は運用側で管理する。

## ファイル・認証・運用

S3 等を利用できなければ必要な [Storage](../capabilities/storage.md) 操作だけを FS/PV で実装する。S3 完全互換サーバーの自作は不要。API と Worker が別 Pod なら PV の access mode と共有可能性を確認する。

認証は Entra ID、Dex + OAuth2 Proxy、既存 proxy の信頼ヘッダーなど本番に適応。proxy bypass/偽装を防ぐ。ローカルも必要な契約を再現し、通常は Compose、K8s 特有検証だけ k3d/kind。K8s で全てを再現することを目的にしない。

liveness/readiness/startup、drain、terminationGracePeriodSeconds、resource requests/limits、RBAC/network policy、secret/etcd 保護。アプリの複数 replica、migration の同時実行、job lease、DB 接続上限、共有 PV の耐障害性を考慮。監査はアプリ DB を基本、必要に応じ独立保管。ログ/metrics/trace は既存基盤を優先。大規模 operator/collector を無条件に導入しない。
