# ローカル環境（本番から逆算）

本番の全インフラを再現するのではなく、アプリが依存する契約をローカルで再現する。AI がログ、DB、HTTP、認証、job を自律的に安全に調査できる環境を優先。mise は統一インターフェース。単体 CLI は mise のみ、DB/Dex 等複数依存なら Docker Compose、Kubernetes 固有の PV/network/proxy の検証が必要なら k3d/kind、Cloudflare は Wrangler 等。本番サービスを開発用に直接利用しない。

Go + SPA は Vite proxy で `/api` を独立 API に転送、HMR を利用し dev 時 embed 不要。本番は Go embed または適切な CDN。`mise run dev` で必要な依存起動→readiness→migration→API/worker/Vite 起動、log、終了処理。個別起動・停止・ログ調査も可能にする。[プロジェクトのポート範囲と worktree ごとの資源](local-resources.md) を決め、競合、失敗時 cleanup、複数 process の終了を考慮。秘密の注入は SOPS 等、実際の秘密を平文で Git に置かない。隔離した実験専用のダミー値、公開設定と [暗号化済み設定](../core/security.md) は区別する。

ローカル OIDC は [Dex](../capabilities/authentication.md) を第一候補とし、固定 ID/password の複数 test user、必要な OIDC/proxy 境界を再現。実験用構成が本番で有効にならないことを保証。OAuth2 Proxy を本番で使うなら必要に応じローカルでも header/trust を再現する。E2E は [専用ブラウザ](e2e.md)。

AWS emulator は製品を固定せず、使う API と検証したい挙動から都度選ぶ。[AWS Emulator](https://docs.aws.amazon.com/emulator/latest/userguide/what-is-service.html)、[Ministack](https://github.com/ministackorg/ministack)、[Moto](https://docs.getmoto.org/en/latest/docs/services/s3.html)、S3 特化 emulator 等が比較候補。採用時に配布元・保守状況・ライセンス・機能互換性を確認する。対応数だけで選ばず、署名付き URL の正常利用と期限切れ、CopyObject、metadata 置換、条件付き操作、必要時の multipart upload や認証・queue の挙動を検証する。AWS Emulator では IAM やリソースポリシーの判定を本番と同等とみなさない。実 DB や必要なサービスの実物が軽ければそれを優先する。エミュレータで保証できない本番固有の契約は別途検証項目にする。

local seed、demo reset、backup/restore、logs などを mise 経由にし、タスク help と dev/development.md または利用者向け docs/deployment.md にセットアップ・停止・トラブルシューティングを記す。
