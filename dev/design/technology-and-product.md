# 技術選定・製品設計の背景

ここには、配布規範の要約ではなく選択の理由と、どこまで確定しているかを残す。利用先には配布文書から必要な知識を具体化する。

## 本番から逆算する理由

「脳に収まるコードの書き方」で触れられたデプロイファーストの発想を採用。本番の制約が DB、認証、Storage、ジョブ、ネットワーク、開発環境を左右する。指定なしでは閉域 Kubernetes を第一候補にするのは、実際に想定する環境に制約があるため。選択は固定しない。AWS は managed services、Cloudflare は ecosystem 内に閉じるのが合理的。共同編集などで状態を共有する場合は Durable Objects も候補。

Go+SPA は一つの binary に埋め込めて取り回しがよい。Go のフラットな api/web/worker/cli は TS の共有 packages を無理に作らないため。Go の自然な internal/module は許容。Yjs の利用や Cloudflare runtime では TS + Hono が合理的な場合がある。Python は固有のライブラリ等が必要な稀な場合だけ FastAPI。Rust は Wasm 等の選択肢、GUI はまだ経験に基づく固定方針がないので未定。CLI は AI の自動利用と人間の操作の両方に便利で、大きな Web サービスから自然に生まれる。Web と共通の公開 API を使う。

## データと API

業務 API はネットワークによって PUT/DELETE が制限される想定から GET/POST に限定。GET resource と POST verb を統一し、親階層を省略しない。Web/API/S3 の path の対応は理解しやすさが目的。cursor pagination は可変件数、全件は構造上上限がある場合のみ。既定50/max100を標準案とし、負荷に応じて小さくできる。RFC 9457 と Huma の相性から Problem Details、英語 code/detail/params、UI 日本語。OpenAPI が言語間契約。エラー拡張フィールドは RFC の必須項目ではない。
