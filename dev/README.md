# bootstrap 自体の開発・保守文書

ここではキットの判断と検証記録を管理する。初期化に使うのは [配布入口](../bootstrap/README.md) 以下の文書だけで、保守側への依存を作らない。

## 作業の入口

- [保守手順](maintenance.md) と [レビュー手順](review-prompt.md)
- [知識モデルと配布](design/knowledge-model.md)

## 設計判断

- [0001 保守検査と原本の境界](adr/0001-maintenance-checks.md)
- [0002 キットの CC0 と利用先のライセンスを分ける](adr/0002-license.md)
- [0003 初期化の判断基準と手順を配布する](adr/0003-distribute-knowledge.md)

## 根拠と検証

- [保守環境と大容量資産](research/maintenance.md)

製品ごとの構成は利用先で再検証する。提供者が明示した好みと相談時の提案を区別し、採否の根拠を ADR と設計に記す。未確定の領域を無理に確定しない。
