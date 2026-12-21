---
description: Changelog
toc_max_heading_level: 2
---

# 更新日志

## 最近更新

### 💫 杂项

- :construction_worker: migrate release-drafter config to v8 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#189](https://github.com/nonebot/adapter-feishu/pull/189))

## v3.2.0

### 🚀 新功能

- :sparkles: add store app (ISV) multi-tenant support [@StarHeartHunt](https://github.com/StarHeartHunt) ([#187](https://github.com/nonebot/adapter-feishu/pull/187))

## v3.1.1

### 🐛 Bug 修复

- :bug: match mention keys and nicknames literally and longest first [@StarHeartHunt](https://github.com/StarHeartHunt) ([#186](https://github.com/nonebot/adapter-feishu/pull/186))

## v3.1.0

### 🐛 Bug 修复

- :bug: parse received rich text and replied messages [@StarHeartHunt](https://github.com/StarHeartHunt) ([#181](https://github.com/nonebot/adapter-feishu/pull/181))

## v3.0.0

### 🚀 新功能

- :boom: replace the communication layer with larkify [@StarHeartHunt](https://github.com/StarHeartHunt) ([#178](https://github.com/nonebot/adapter-feishu/pull/178))

### 🐛 Bug 修复

- :bug: stop dropping received card messages [@StarHeartHunt](https://github.com/StarHeartHunt) ([#179](https://github.com/nonebot/adapter-feishu/pull/179))

## v2.8.0

### 🚀 新功能

- :sparkles: add system divider message segment [@StarHeartHunt](https://github.com/StarHeartHunt) ([#174](https://github.com/nonebot/adapter-feishu/pull/174))

### 🐛 Bug 修复

- :bug: reject sending received system messages [@StarHeartHunt](https://github.com/StarHeartHunt) ([#176](https://github.com/nonebot/adapter-feishu/pull/176))
- :bug: reject segments that feishu cannot send [@StarHeartHunt](https://github.com/StarHeartHunt) ([#173](https://github.com/nonebot/adapter-feishu/pull/173))
- :bug: follow feishu post paragraph and send field rules [@StarHeartHunt](https://github.com/StarHeartHunt) ([#172](https://github.com/nonebot/adapter-feishu/pull/172))
- :bug: follow feishu message format in serialize [@StarHeartHunt](https://github.com/StarHeartHunt) ([#170](https://github.com/nonebot/adapter-feishu/pull/170))
- :bug: do not mutate post segment in serialize [@StarHeartHunt](https://github.com/StarHeartHunt) ([#169](https://github.com/nonebot/adapter-feishu/pull/169))

### 📝 文档

- :memo: migrate docs to nonepress 3 and docusaurus 3 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#171](https://github.com/nonebot/adapter-feishu/pull/171))

### 💫 杂项

- :arrow_up: drop python 3.10 support [@StarHeartHunt](https://github.com/StarHeartHunt) ([#175](https://github.com/nonebot/adapter-feishu/pull/175))
- fix(message): do not mutate segment type in to_post (#166) [@ANO3457](https://github.com/ANO3457) ([#167](https://github.com/nonebot/adapter-feishu/pull/167))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#168](https://github.com/nonebot/adapter-feishu/pull/168))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#164](https://github.com/nonebot/adapter-feishu/pull/164))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#162](https://github.com/nonebot/adapter-feishu/pull/162))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#161](https://github.com/nonebot/adapter-feishu/pull/161))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#157](https://github.com/nonebot/adapter-feishu/pull/157))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#153](https://github.com/nonebot/adapter-feishu/pull/153))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#152](https://github.com/nonebot/adapter-feishu/pull/152))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#150](https://github.com/nonebot/adapter-feishu/pull/150))

## v2.7.2

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#145](https://github.com/nonebot/adapter-feishu/pull/145))

## v2.7.1

### 🚀 新功能

- :sparkles: Add WebSocket support for Feishu adapter [@StarHeartHunt](https://github.com/StarHeartHunt) ([#142](https://github.com/nonebot/adapter-feishu/pull/142))

### 📝 文档

- :memo: Docs: 修复文档中的示例插件 [@NoNormalCreeper](https://github.com/NoNormalCreeper) ([#111](https://github.com/nonebot/adapter-feishu/pull/111))

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#141](https://github.com/nonebot/adapter-feishu/pull/141))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#140](https://github.com/nonebot/adapter-feishu/pull/140))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#137](https://github.com/nonebot/adapter-feishu/pull/137))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#135](https://github.com/nonebot/adapter-feishu/pull/135))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#130](https://github.com/nonebot/adapter-feishu/pull/130))
- Refactor: 使用 uv [@StarHeartHunt](https://github.com/StarHeartHunt) ([#129](https://github.com/nonebot/adapter-feishu/pull/129))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#126](https://github.com/nonebot/adapter-feishu/pull/126))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#124](https://github.com/nonebot/adapter-feishu/pull/124))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#123](https://github.com/nonebot/adapter-feishu/pull/123))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#121](https://github.com/nonebot/adapter-feishu/pull/121))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#120](https://github.com/nonebot/adapter-feishu/pull/120))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#119](https://github.com/nonebot/adapter-feishu/pull/119))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#115](https://github.com/nonebot/adapter-feishu/pull/115))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#114](https://github.com/nonebot/adapter-feishu/pull/114))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#112](https://github.com/nonebot/adapter-feishu/pull/112))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci[bot]](https://github.com/apps/pre-commit-ci) ([#108](https://github.com/nonebot/adapter-feishu/pull/108))

## v2.6.2

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#106](https://github.com/nonebot/adapter-feishu/pull/106))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#105](https://github.com/nonebot/adapter-feishu/pull/105))

## v2.6.1

### 🐛 Bug 修复

- :bug: fix Interactive Template structure [@shilapi](https://github.com/shilapi) ([#104](https://github.com/nonebot/adapter-feishu/pull/104))

## v2.6.0

### 💫 杂项

- CI: 修复测试 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#103](https://github.com/nonebot/adapter-feishu/pull/103))

## v2.5.0

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#99](https://github.com/nonebot/adapter-feishu/pull/99))

## v2.4.2

### 💫 杂项

- CI: 添加测试 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#96](https://github.com/nonebot/adapter-feishu/pull/96))

## v2.4.0

### 🚀 新功能

- Feat: 添加 pydantic v2 兼容支持 [@he0119](https://github.com/he0119) ([#94](https://github.com/nonebot/adapter-feishu/pull/94))

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#93](https://github.com/nonebot/adapter-feishu/pull/93))

## v2.3.2

### 🐛 Bug 修复

- Fix: 序列化消息时检查消息长度 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#89](https://github.com/nonebot/adapter-feishu/pull/89))

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#86](https://github.com/nonebot/adapter-feishu/pull/86))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#84](https://github.com/nonebot/adapter-feishu/pull/84))
- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#82](https://github.com/nonebot/adapter-feishu/pull/82))

## v2.1.1

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#79](https://github.com/nonebot/adapter-feishu/pull/79))

## v2.0.2

### 🚀 新功能

- Feat: 更新平台消息段参数 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#75](https://github.com/nonebot/adapter-feishu/pull/75))

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#73](https://github.com/nonebot/adapter-feishu/pull/73))

## v2.0.1

### 🐛 Bug 修复

- Fix: 删除过时的 `bot.type` 定义及更新 `bot.__init__` 签名 [@StarHeartHunt](https://github.com/StarHeartHunt) ([#67](https://github.com/nonebot/adapter-feishu/pull/67))

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#65](https://github.com/nonebot/adapter-feishu/pull/65))

## v2.0.0

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#52](https://github.com/nonebot/adapter-feishu/pull/52))

## v2.0.0-beta.8

### 💫 杂项

- :arrow_up: auto update by pre-commit hooks [@pre-commit-ci](https://github.com/pre-commit-ci) ([#36](https://github.com/nonebot/adapter-feishu/pull/36))

## v2.0.0-beta.7

### 🐛 Bug 修复

- Bug: feishu `at_sender` param in group chat fail to work

## v2.0.0b3

- 修复适配器启动时 Authorization 头构造问题

## v2.0.0b2

- 添加多 Bot 实例支持，对应修改了配置格式
- 修复过期 Token 的缓存问题
