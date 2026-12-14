# 提供資料・取り込みの記録

## AGENTS.md

ユーザー提供 `AGENTS(2).md` を [原本](sources/AGENTS.original.md) として保守側に保存。内容はそのまま（原本は現行規範ではない）。以下を現行配布用の文書へ再構成した。

| 原本の領域                                 | 反映・変更                                                                                                                |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| AI の絶対原則・探索順序                    | 汎用方針、ADR を重要判断の正本として追加。TDD の小修正例外は今回の方針に合わせ狭めた                                      |
| 構成境界                                   | TS モノレポの apps/packages を維持。Go/Python のフラット構成を標準にした                                                  |
| React/Node/Zod/DB/worker                   | 言語/技術ごとの実例と条件付き知識。Go/River が第一候補、BullMQ 等は条件付き                                               |
| public_id、cascade/restrict、user の無効化 | 公開 ID の共通仕様。ユーザーの物理削除禁止は今回の物理削除方針で置換、cascade/restrict は lifecycle ごとに判断            |
| 言語・コメント・テスト名・コミット         | 日本語 UI に変更、英語 API/CLI、ADR と docs/dev 分離、コメントの思想は維持                                                |
| test/mock/coverage                         | 公開挙動、100% gate の目的、除外条件を採用。言語・計測方式に応じ具体化                                                    |
| 実行環境制約                               | fd/bat/python/yq の有無、bwrap、権限・pnpm の特定トラブルは元プロジェクト固有。現行規範として持ち込まない。原本を参照可能 |
| Git 規約                                   | Conventional Commits、粒度、green、diff、scope を採用。無断 commit 禁止は自律 commit に変更                               |

## Oxc

提供 ZIP `oxc-config(2).zip` の README.md、.oxlintrc.json、.oxfmtrc.json を `bootstrap/languages/typescript/references/oxc/` にバイト単位で保存した。README の運用意図、カテゴリと例外、所有権、設定更新の規律を共通品質文書にも反映した。原本のモノレポパス・tailwind stylesheet・ルート override は例であり、採用バージョンに調整する。配布文書の中の TypeScript ガイドが読み方を規定している。原本は動作保証ではない。元 ZIP の再取得は行っていない。

## 同一性の確認

受領時の照合で元資料とのバイト一致を確認した。保存した原本4点の SHA-256 を [検査コード](../checks/check.py) に固定し、変更や欠落を検出する。

## 公開条件の確認（2026-12-14）

提供者は両資料の原本と履歴の再配布を追加条件なしで認め、原本を含む全体に CC0 1.0 を適用する権限と意思を確認した。[ADR 0002](../adr/0002-license.md) を参照。[公式本文](https://creativecommons.org/publicdomain/zero/1.0/legalcode.txt) を [LICENSE](../../LICENSE) に収録。外部へのリンク先や第三者の資産を再許諾するものではない。将来の提供資料は別途確認する。
