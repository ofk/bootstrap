# 保守手順

ルートの [作業指示](../AGENTS.md) と [保守索引](README.md)、該当 ADR、配布入口 を確認する。保守環境は macOS/Linux と Git、POSIX シェル、unzip を想定する。

## 初回と更新

mise 2026.12.5 を用意し、[タスク](../mise.toml) と [プラグイン](../dprint.json) を確認する。

```sh
mise trust
mise install --locked
mise run setup
mise tasks
mise run check --help
mise run check
```

`mise run fmt` は作業ツリーを整形する。`mise run fmt:check` は書式の確認だけを行う。
