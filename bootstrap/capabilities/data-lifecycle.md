# 削除・データライフサイクル

Delete は最終的な物理削除を原則とする。単なる deleted_at/非表示を削除完了にしない。Deactivate/Suspend/Archive は保持したまま利用停止・通常利用から外す別操作。必要に応じ猶予期間 X 日後に必ず削除する。削除不可・所有権移譲が必要なら明示的に拒否または Deactivate を用意する。Workspace と User も最終的な物理削除を目指す。共有 workspace の所有権、個人 workspace、作成者参照、監査保持はリソースごとに判断。

削除要求は認可・必要な確認・監査、status=deleting で新規処理を停止、必要なら DB transaction と job を登録。Worker が DB、Storage（旧 version・派生・孤児も）、検索 index、cache、未処理 job、export、連携先を削除する。古い job がデータを復活させないようにする。失敗で完了扱いせず retry・再開・残存確認。最後に本体を削除し、必要な公開 Operation は適切に保持する。cascade は所有関係と lifecycle に合う場合のみ、他 workspace の資源を消さない。

Backup は個別削除が即時にできない場合があるため最大保持期間と期限後の消去、復元後の再削除手順を定義する。法令・監査・安全上保存が必要な最小情報は理由・期限・権限を ADR/運用文書で明記し、個人情報を不要に残さない。監査の保持は [監査](audit.md)。物理削除の意味、時期、失敗時の扱いを docs に書く。実データ破棄を AI が独断で行わない。
