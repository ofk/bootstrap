# ADR 0012 本番環境から逆算し Web では Go を第一候補にする

Status: Accepted（2026-12-14）

## 背景

Web サービスを主に開発するが Cloudflare、Yjs、Python 固有機能、CLI、GUI など構成が異なる。認証や永続化は本番制約で変わる。

## 決定

本番を正にして逆算する。未指定の本番は閉域 Kubernetes を仮の第一候補として確認する。Web は Go/Huma/chi + SPA embed、PostgreSQL/pgx/sqlc/River を基本にし、Cloudflare/Yjs 等で TS/Hono、稀に FastAPI。Go/Python はフラット、TS は必要に応じモノレポ。GUI の技術選定、製品の通知機能、SBOM は未定。ローカルは本番の契約を軽く再現する。

## 代替案・影響

一律 TS モノレポや全デプロイ先の adapter を実装する方式は不要な複雑さを作る。対象環境の制約は初期化時に調査。採用・不採用を ADR に残し、条件付き機能は必要時だけ。デプロイ先の好みが変われば選定規範を再評価する。
