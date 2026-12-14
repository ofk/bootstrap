# Object Storage・二段階 Upload

ファイルが必要な場合は S3 を第一候補。Cloudflare R2、閉域 Kubernetes で権限上 PV しか使えない場合は FS/PV に適応。アプリが必要とする最小契約（IssueUploadURL、Stat、Open、Copy、Delete、必要なら IssueDownloadURL）だけ用意し、未採用アダプタや S3 互換サーバーを自作しない。PV では期限付き token の専用 upload endpoint で転送を受け、path traversal、symlink、atomic write、サイズ、共有 PV の access mode を考慮。S3 への直接転送と異なり API 側の帯域・負荷が発生する。

## 転送方式の選択

- 通常は短期の署名付き PUT で一時領域へ直接転送する。
- S3 で受信時点のサイズ範囲を制限したい場合は [署名付き POST のポリシー](https://docs.aws.amazon.com/AmazonS3/latest/developerguide/sigv4-HTTPPOSTConstructPolicy.html) の `content-length-range` を検討する。
- 大容量や中断再開には [multipart upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) を検討する。完了・中止の権限、未完了パートの回収も決める。S3 の単一 CopyObject は 5 GB まで。超える場合は永続化も multipart copy にし、各パートが同じ検証済みの版に由来することを保証する。

転送方式を変えても二段階の検証と所有境界を維持する。R2 やエミュレーター等の対応範囲・上限は個別に確認する。

## Upload の規約（署名付き PUT の場合）

1. Client が汎用 upload 先取得 API を呼ぶ。API が key と短い期限の signed PUT URL を発行。発行主体・workspace・用途と紐付ける。
2. Client は一時 upload bucket に直接 PUT。bucket は 24 時間相当で消える lifecycle（S3 の lifecycle は厳密な即時削除ではないため、アプリでも利用期限を検証）。ユーザーの content type 指定を業務 API で受け取らず、PUT の metadata も信用しない。
3. ファイルが必要な業務 API には upload key を渡す。API 側は所有・期限・サイズ・実体の形式・用途に応じた安全性を検証し、一時 bucket から永続 bucket にコピーする。必要なら非同期化。S3 直接転送の場合、クライアントからのファイル転送を業務 API で中継しない。検証した object と copy 元の同一性を version/条件付き操作等で保証し、signed URL の再利用・上書きに耐える。[CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html) は既定の metadata コピーに注意し、必要な metadata を明示して置換する。HTTP 200 でも本文中の失敗を確認する。確実な Content-Type をサーバー側で設定、必要なら attachment/sandbox を使用。
4. DB と storage の非原子的な操作に対し status、retry、孤児 cleanup、同一 key の再利用防止等を設計。永続 object は private、download も認可後に期限付き URL 等で提供。

Storage key は Web/API と同じ省略なしのリソース階層（例 `workspaces/{workspaceId}/projects/{projectId}/files/{fileId}/content`）、公開 ID を使う。親の移動・削除、旧 version、派生物の削除も考慮。キーを知っていることは認可ではない。workspace 越境・別ユーザーの key、期限切れ、サイズ不一致、形式偽装、copy 前上書き、失敗再実行をテスト。必要な emulator 機能は署名付き PUT、copy、metadata、条件付き操作、認証など実際の契約で確認する。
