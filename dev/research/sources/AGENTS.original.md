# AGENTS.md

AI が判断を誤りやすい領域だけを書く。
一般的な開発知識、コード・型・lint・format から分かることは書かない。

## AI の絶対原則

### 推測しない

仕様、公開挙動、データモデル、権限、永続化、外部副作用に関わる不明点は、実装前に人間へ確認する。

既存コード、テスト、型から明確に分かる局所的で可逆な修正だけは、前提を明示して最小差分で進めてよい。

### TDD

実行時の振る舞いを変更する場合は、先に失敗するテストで期待挙動を固定してから実装する。

小さな修正で先に実装した場合でも、完了前に対応するテストを追加・更新する。

### YAGNI / 最小差分

今要求されているタスクに必要な変更だけを行う。

将来必要になるかもしれないという理由で、不要な export、汎用化、ラッパー、追加ライブラリを作らない。
無関係なリファクタリング、リネーム、フォーマット修正をしない。

### 既存の制約を弱めない

型、lint、format、test、CI、coverage の設定を、変更を通すために弱めない。

必要に見える場合は、実装前に人間へ確認する。

### 不変条件

実行時の不変条件は、Node.js 専用コードでは `import assert from "node:assert/strict"`、ブラウザ向けコードでは `es-toolkit` の `invariant` で表現する。

## 正とする情報源

判断に迷ったら、コードで How、co-located test で What、git log で Why を確認する。

コメントは Why not / 不変条件 / 危険だけを書く場所とする。

それでも分からない仕様・設計理由・運用判断は、推測せず人間へ確認する。

## 探索順序

実装方針を決める前に、変更対象のファイル、co-located test、近くの類似実装を読む。

理由が分からない場合だけ git log を確認する。

構成境界に触る変更では、先にこのファイルの「構成境界」を読む。

大きな設計変更や、公開挙動・データモデル・権限・永続化・外部副作用に関わる不明点は、実装前に人間へ確認する。

## 構成境界

### 原則

- `apps/*` は言語やTurbo管理の有無を問わない実行・デプロイ単位であり、他の `apps/*` に直接依存しない
- `packages/*` は共有単位であり、`apps/*` に依存しない
- app 間で共有する型や関数は、適切な `packages/*` に置く
- `packages/*` 同士の依存は、より基盤的な package へ向ける
- UI 専用 package は server / DB package に依存しない
- DB package は UI / HTTP / queue の都合に依存しない

禁止:

- `packages/*` から `apps/*` への import
- `apps/*` 間の直接 import
- `apps/web` から DB への直接接続
- `apps/web` から job / queue への直接 enqueue

### `apps/web`

- React Router は `ssr: false` を前提にする
- SSR 前提の loader / server runtime 依存の実装を入れない
- API 呼び出しは generated client 経由で行う
- generated client は手で編集しない
- DB へ直接接続しない
- job / queue へ直接 enqueue しない
- React hooks は `import { useState } from "react"` のように named import する
- `createContext` や React の型は `import React from "react"` して `React.createContext` / `React.ReactNode` のように参照する

### `apps/api`

- 認証・認可・入力検証・API response shape を担当する
- DB アクセスは DB 用 package 経由で行う
- 長時間処理を request 内で実行しない
- 非同期処理は、durable job は background worker、即応 job は interactive worker に積み分ける
- worker の永続的な処理結果は DB から返す
- 公開 API contract を変更した場合は、ルートの `pnpm gen` で generated client を更新する

### `apps/background-worker`

- RDB に保存された durable job を poll して処理する
- BullMQ / Redis に依存しない
- retry / duplicate execution / lease timeout 後の再実行を前提に設計する
- 外部副作用を持つ処理は、重複実行時の影響を考慮する
- 永続的に必要な結果は DB に保存する
- API の実装詳細に依存しない

### `apps/interactive-worker`

- BullMQ / Redis に積まれた、ユーザー操作に近い即応性の高い job を処理する
- retry / duplicate execution を前提に設計する
- 外部副作用を持つ処理は、重複実行時の影響を考慮する
- 永続的に必要な結果は DB に保存する
- Redis は queue と一時状態にだけ使い、永続データの正本にしない
- API の実装詳細に依存しない

### `packages/db`

- PostgreSQL を永続データの正本とする
- Drizzle schema、migration、DB client、DB に近い helper を管理する
- app 固有の HTTP / UI / queue の都合を持ち込まない
- API 境界では `public_id` を使い、DB 内部や worker payload では内部 ID を使う
- 所有関係のある FK は原則 `on delete cascade` とする
- user 参照は原則 `on delete restrict` とし、user は物理削除せず無効化する
- schema を変更した場合は Drizzle migration も更新する
- 既に適用済みの migration を雑に書き換えない

```sh
pnpm drizzle-kit generate
```

migration 適用後にだけ保証できる DB 挙動は、最小限の integration test で確認する。

確認すること:

- schema に定義されたテーブルに `SELECT` できること
- cascade delete など、設計上期待する DB 制約が機能すること
- 冪等性や重複防止に使う unique constraint が機能すること

確認しないこと:

- 全 column の存在確認
- Drizzle schema と DB column の逐語的な一致
- 通常 index の存在確認
- migration ファイルの実装詳細

DB integration test は、該当 migration が存在してから追加する。
schema だけを先に書いた段階で、migration 適用後の DB 挙動テストを無理に追加しない。

### `packages/*`

- 共有する価値がある責務だけを置く
- app 固有の HTTP / UI / queue の都合を持ち込まない
- `apps/*` に依存しない
- 新しい package は、既存 package に置くより依存方向が明確になる場合だけ追加する
- package の公開入口は既存の慣例どおり `export * from` による barrel とする
- barrel から再 export する file には package 外へ公開するものだけを置く
- package 内だけで使うものは public contract と同じ file に置かず、barrel から export しない file へ分割して relative import する
- 実際の package 外 consumer がない subpath export を先に追加しない

## 言語方針

開発者だけが読むものは日本語で書く。
利用者、外部システム、運用監視、ログ、永続データなど、アプリケーションの外側に出うる文字列は英語で書く。

日本語で書くもの:

- ドキュメント
- コメント
- テスト名
- コミットメッセージ

英語で書くもの:

- UI ラベル・メッセージ
- API response message / error
- 利用者や外部システムに見える job / process status
- 利用者や外部システムに見える job / process error reason
- 例外メッセージ
- ログ・メトリクス・トレースに出るメッセージ
- 永続化され、後から運用・監視・外部連携で参照されうる文字列

開発者だけが読む日本語の説明を、そのまま API response、UI、ログ、永続データに露出しない。

## ドキュメント・コメント

同じ説明を複数の場所に重複して書かない。
コード、型、テスト、ディレクトリ構造から分かることを、コメントや文書に書かない。

役割:

- コード: How
- テスト: What
- コメント: Why not / 不変条件 / 危険
- コミットメッセージ: Why

コメントは、Why not / 不変条件 / 危険を書くためにだけ使う。
実装の手順説明、型の言い換え、処理名の説明をコメントに書かない。
How はコードで表現する。

通常コメントでは `// Why:` や `// Why not:` のような機械的なラベルを付けず、自然な日本語で短く書く。

悪い例:

```ts
// Why not: retry すると二重課金になるため
await charge(order);
```

良い例:

```ts
// retry しない。ここで再実行すると外部課金が二重に発生しうる。
await charge(order);
```

背景説明が長くなる場合は、コメントではなくコミットメッセージに移す。

## テスト

実行時の振る舞いを変更する場合は、先に失敗するテストで期待挙動を固定してから実装する。
小さな修正で先に実装した場合でも、完了前に対応するテストを追加・更新する。

既存テストは仕様の正本として扱う。
既存テストの期待値を変更する場合は、仕様変更として扱い、理由を説明する。

テストは人間向けの仕様書として書く。
実装詳細ではなく、公開挙動、境界値、失敗時の挙動、データ変換、冪等性、外部副作用の重複防止を重視する。

避けるテスト:

- 実装詳細を固定するテスト
- 型定義、環境変数 binding、schema 定義そのもののテスト
- coverage を満たすためだけのテスト
- 壊れやすい snapshot

Zod などの schema は、定義である限りテストしない。
公開 API の入力検証など、実行時の公開挙動を保証する場合はテストする。
`refine` / `superRefine` / `transform` や独自関数による validation は、必ずテストする。

### テスト名

`it` の第一引数には、何を保証しているかを日本語で書く。

悪い例:

```ts
it("returns 400", async () => {
  // ...
});
```

良い例:

```ts
it("必須項目が欠けている場合は作成せず、400 を返す", async () => {
  // ...
});
```

### テスト内コメント

テストの保証内容は原則として `it` の第一引数で表す。

補足コメントは、複数ステップ、重複実行、外部副作用など、前提や対象外が名前だけでは伝わらない場合に限る。
コメントは対象の `it` または `describe` の近くに置く。

例:

```ts
it("処理済み job を再実行しても外部通知を二重送信しない", async () => {
  // このテストは重複実行時の副作用抑止だけを保証する。
  // queue driver の retry 実装や Redis 障害は対象外。
  // ...
});
```

### テストの責務境界

各実装ファイルの公開挙動と coverage は、対応する unit test が責任を持つ。

呼び出し元の test は呼び出し元の公開挙動だけを検証し、内部で使う別ファイルの挙動や coverage を保証しない。
呼び出し先の保証は、呼び出し先自身の test に置く。

integration test は複数 unit の結合後の公開挙動を保証するために書き、個別ファイルの coverage を埋める目的で書かない。

### 検証対象

ユーザーや呼び出し元から見える結果を検証する。
実装詳細や内部呼び出し回数を仕様として固定しない。

悪い例:

```ts
expect(repository.create).toHaveBeenCalledTimes(1);
```

良い例:

```ts
expect(response.status).toBe(201);
expect(await db.query.jobs.findFirst(...)).toMatchObject({
  status: "queued",
});
```

### Mock

原則として mock を使わない。

mock を使ってよいのは、外部サービス、時刻、乱数、ネットワーク、重い I/O、障害注入、テスト対象の責務ではない境界に限る。

mock を使う場合は、テスト内に理由を書く。
mock の呼び出し回数だけで仕様を検証しない。
coverage を満たすためだけの mock は書かない。

### Coverage

原則として coverage は 100% を維持する。
これは網羅性そのものを品質指標にするためではなく、未テストコードの混入を検知する gate として使う。

coverage を満たすためだけのテストを書かない。

coverage 除外は最後の手段とし、次の順で判断する。

1. 通常動作、失敗、競合として到達しうるなら、障害注入や責務境界の test を含めて公開挙動を検証する
2. 正しい事前条件や外部契約の下で到達不能なら、不要な分岐を削除するか実行時の不変条件として表現する
3. それでも残す必要があり、次のいずれかに該当する最小範囲だけを除外する

除外してよいもの:

- test process を終了する処理など、安全に実行するとテスト自体が成立しない runtime 境界
- framework や logger に渡す instrumentation callback で、返却値がアプリケーションの公開挙動を変えず、その配線を固定するテストにしかならないもの
- framework、driver、外部SDK由来の未知の値や例外を、そのまま再throwまたは既定の内部エラーへ丸めるだけの defensive path
- 発生させるには依存先の契約違反が必要で、自コードの結果ではなく依存先の実装詳細だけを検証することになるもの

除外してはいけないもの:

- 発生頻度が低い、競合時間が短い、再現が難しいというだけの分岐
- 呼び出し先で同じ条件をテストしているだけで、呼び出し元の公開挙動を検証していない分岐
- 到達不能な条件を念のため処理する `if`。不要なら削除し、必要なら実行時の不変条件として表現する
- coverage を通すためだけに追加されたログ、空配列、`return`、rethrow

除外指示の直前には、なぜコードを残すのか、なぜこの責務ではテストしないのか、隣接する公開挙動をどこで保証しているのかを書く。
将来テスト可能にする具体的な条件がある場合は、それも書く。

coverage 計測方式は原則 v8 とする。
除外コメントは Istanbul 形式を使い、`istanbul ignore next` を優先する。
行数指定や `ignore start` / `ignore stop` は、範囲がずれたり広がったりしやすいため避ける。

悪い例:

```ts
/* istanbul ignore next 3 */
// difficult to test
cleanup();
process.exit(0);
```

良い例:

```ts
// process終了を実行するとtest process自体が終了する。
// signal受信からcleanup完了まではentrypoint integration testで保証する。
/* istanbul ignore next */
process.exit(0);
```

## 検証

変更後は、近い範囲から順に必要な検証を実行する。

1. 変更箇所に最も近い test
2. 関連 package の `pnpm --filter <package> test`
3. 関連 package の `pnpm --filter <package> typecheck`
4. ルートの `pnpm lint`
5. ルートの `pnpm fmt --check`

`test` と `typecheck` は関連 package ごとに実行してよい。
`lint` と `fmt --check` はルートで実行する。

coverage に影響する変更、coverage 除外、未テスト分岐を扱う変更では、対応する package の `test:cov` を実行する。

必要な場合だけ、全体の `pnpm test` / `pnpm typecheck` / `pnpm test:cov` を実行する。

検証できなかった場合は、完了報告で理由を明示する。

## 実行環境の既知制約

- `fd` は入っていない。ファイル探索は `rg --files` を使う
- `bat` は入っていない。ファイルの一部を読むときは `sed -n` を使う
- `python` は入っていない。ワンショットのスクリプトは `python3` を使う
- `yq` は入っていない。単純な YAML 確認は `sed -n` で読む
- 管理 sandbox では `apply_patch` や通常の `exec_command` が `bwrap` の namespace 制約で失敗することがある。その場合は権限付き `exec_command` で最小編集・読み取りを行う
- lockfile や workspace importer の同期だけが目的の場合は、`pnpm install --lockfile-only` を使う
- lockfile 更新だけのために、`pnpm install` で `node_modules` を再作成しない
- 非対話環境で `ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY` が出ても、回避策として `CI=true pnpm install` を実行しない
- 依存パッケージの実体が必要な場合、`pnpm install --offline` は人間の承認なしで実行してよい
- オンラインでの install が必要な場合だけ、人間に意図を説明し、承認を得てから実行する
- sandbox や非対話環境で必ず失敗すると分かっているコマンドは、試行せず人間へ確認する

新しく判明した制約は、この節へ追記する。

## 完了報告

完了報告は簡潔にし、レビューに必要な情報だけを書く。

未実行の検証、追加・更新したテスト、例外的判断、人間に確認してほしい点があれば必ず明示する。

## Git コミット規約

### コミット操作

AI は、指示なしに commit しない。

人間からコミットメッセージ案を求められた場合は、`git diff` を確認して案だけを提示する。
人間から commit を要求された場合だけ、対象差分を確認して commit する。

commit 前には `git diff --staged` または対象 diff を確認し、message が実際の差分を表していることを確認する。

### コミットメッセージ

Conventional Commit を使う。

基本の type:

- `feat`: ユーザーや呼び出し元から見える挙動を追加する
- `fix`: 壊れていた挙動を修正する
- `refactor`: 挙動を変えずに構造を改善する
- `test`: テストだけを追加・更新する
- `docs`: ドキュメントだけを追加・更新する
- `chore`: 挙動に影響しない雑務

scope は原則として使わない。
ただし、運用上注意が必要な変更では次の scope を使う。

- `db`: schema / migration / DB 操作が必要な変更
- `deps`: 依存の追加・更新・削除
- `ci`: CI や build pipeline の変更

例:

```txt
feat: レポートの CSV 出力を追加する
fix: 期限切れセッションで再ログインへ遷移する
refactor: 通知送信の重複判定を整理する
test: ジョブ再実行時の冪等性を固定する
docs: ローカル起動手順を更新する
chore(deps): Hono を更新する
feat(db): 通知既読状態を保存するテーブルを追加する
fix(ci): migration 検証の実行順を修正する
```

subject は、その commit の主要な意図を正確に表す。
本文には、diff だけでは分からない Why、背景、意図を書く。
何を変更したかの列挙や、コードを読めば分かる How だけを書かない。

本文を書く場合は、subject の後に空行を 1 行入れ、その後は空行を入れずに自然な日本語の文章で書く。
英語ラベル付きの見出しを付けない。

良い例:

```txt
feat: 通知設定をユーザーごとに変更できるようにする

通知の受け取り方は利用者ごとに異なるため、ユーザー自身がメール通知とアプリ内通知を切り替えられる状態にする。
既定値は既存の通知挙動と同じにし、設定前のユーザーで通知が止まらないようにする。
```

良い例:

```txt
feat(db): ジョブの重複実行を DB 制約で防ぐ

worker は retry や duplicate execution が起きる前提のため、アプリケーション側の事前確認だけでは同じ job の二重確定を防ぎきれない。
冪等性の境界を DB の unique constraint に置き、再実行時も同じ結果へ収束するようにする。
```

良い例:

```txt
fix: 権限がないレポートを一覧に表示しない

一覧 API で organization scope の条件が不足していたため、同じ ID を知っている別 organization のレポートが候補に混ざりうる状態だった。
詳細取得側の認可だけに依存せず、一覧の時点で呼び出し元が参照できるレポートだけを返す。
```

### コミット分割

1 commit は、単体で review 可能な 1 つの意図を表す。
各 commit は、その commit 単体を checkout した状態で、存在する検証コマンドが green になる単位にする。

`db` / `deps` / `ci` を伴う変更は、可能な範囲で通常の機能開発や修正と分ける。
ただし、分けると途中 commit が壊れる場合は、壊れない最小単位として同じ commit にまとめてよい。

無関係な機能変更、リファクタリング、フォーマット修正を同じ commit に混ぜない。

依頼時点で複数の意図が working tree に混ざっている場合は、diff を確認し、必要なら `git add -p` などで意図ごとに staging する。
