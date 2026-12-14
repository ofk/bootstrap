# プロファイル選定

以下は新規選定時の指針。既存案件は実際の言語、UI、ディレクトリ構成、本番環境に沿って比較する。技術の一部だけが異なる場合も [未掲載の言語・フレームワークへの適用](../languages/other.md) を参照する。

Web はデプロイ先を確認してから Go + SPA を DEFAULT として検討する。Go は配布と運用が簡単。Cloudflare Workers などのランタイム制約、Yjs の多用、JS 固有の技術に明確な利点がある場合は TypeScript モノレポ + Hono。Python 固有のライブラリが不可欠な稀な場合は FastAPI。Rust は Wasm 等で必要な部分だけ。単体 CLI は Go を自然な候補にするが用途・配布先で決める。GUI/Desktop は固定スタックなし。

デプロイ先が指定されていなければ閉域 Kubernetes を仮の標準にし、製品要件からより適切な候補があれば確認・ADR。AWS では適切なマネージドサービスを、Cloudflare ではエコシステム内のサービスを優先する。[閉域 Kubernetes](../deployment/kubernetes.md) では割り当てられた namespace の権限と提供済みの DB・ストレージを確認して構成を決める。Cloudflare を CDN として使うだけなら TS にする理由にはならない。

プロファイルは組み合わせ可能。API、Worker、CLI、SPA、Storage、検索等の各機能を要件により選択する。Web サービスの Foundation は Workspace、認証、認可、監査、Service Account。各段階で実際に必要な構成だけを作る。単体 CLI に Web の Foundation は不要。将来の技術選定の原則はプロジェクト内に残す。

SPA があるときはバックエンド言語にかかわらず [SPA](../frontend/spa-ui.md) と [TypeScript](../languages/typescript/README.md) の両方を読む。永続化では [復元](../deployment/backup-restore.md)、RDB では [移行](../capabilities/migrations.md) を初期設計から扱う。
