---
sidebar_position: 2
description: 配置连接

options:
  menu:
    - category: guide
      weight: 30
---

# 配置连接

## 配置驱动器

飞书适配器通过 [larkify](https://github.com/StarHeartHunt/larkify) 与飞书通信，不需要正向驱动器。

使用 HTTP Webhook 接收事件时需要 ASGI 驱动器，例如安装 fastapi：

```bash
pip install nonebot2[fastapi]
```

同时需要在 .env 配置文件中启用对应的驱动器：

```dotenv
DRIVER=~fastapi
```

所有 Bot 都使用 WebSocket 长连接时不需要 ASGI 驱动器，可以配置 `DRIVER=~none`。

## 创建应用与启用应用“机器人”能力

:::tip[提示]

此部分可参考[飞书开放平台-快速开发机器人-创建应用](https://open.feishu.cn/document/home/develop-a-bot-in-5-minutes/create-an-app)部分的文档。

:::

## 在 NoneBot 配置文件中添加相应配置

复制所创建应用 **基础信息** > **凭证和基础信息** 中的 **App ID** 、 **App Secret** 和 **“事件订阅”** 中的 **Verification Token** ，替换以下配置模板中的值。

如果在飞书开发者后台的事件订阅中配置了事件上报的 Encrypt Key，也需要传入 FEISHU_BOTS 中。

当 `encrypt_key` 存在且不为空时，飞书适配器会认为用户启用了加密机制，对事件上报中的密文进行解密，并校验请求签名。

protocol 字段可以控制使用 Websocket 长连接或者 HTTP Webhook 接收飞书事件，`http` 为 HTTP Webhook，`ws` 为 Websocket 长连接。

```bash
FEISHU_BOTS='
[
  {
    "app_id": "<your app_id>",
    "app_secret": "<your app_secret>",
    "verification_token": "<your app_verification_token>",
    "protocol": "ws"
  },
  {
    "app_id": "<your app_id2>",
    "app_secret": "<your app_secret2>",
    "verification_token": "<your app_verification_token2>",
    "protocol": "http"
  }
]
```

如果不需要启用加密功能，请将配置项中的 `encrypt_key` 键值对删去，或将 `encrypt_key` 置为 `null`。

对于[Lark(飞书平台海外版)](https://www.larksuite.com)的用户，需要在配置文件中将 `is_lark` 改为 `true`。

```bash
FEISHU_BOTS='
[
  {
    "app_id": "<your app_id>",
    "app_secret": "<your app_secret>",
    "verification_token": "<your app_verification_token>",
    "encrypt_key": "<your encrypt_key>",
    "is_lark": false
  }
]
'
```

对于企业自建飞书平台的用户，可以使用 `api_base` 分 Bot 指定 API 调用地址。

```bash
FEISHU_BOTS='
[
  {
    "app_id": "<your app_id>",
    "app_secret": "<your app_secret>",
    "verification_token": "<your app_verification_token>",
    "encrypt_key": "<your encrypt_key>",
    "is_lark": false,
    "api_base":"<your feishu domain>"
  }
]
'
```

飞书适配器支持同时传入多份配置，仅需要按相同格式传入 `FEISHU_BOTS` 即可。

```bash
FEISHU_BOTS='
[
  {
    "app_id": "<your app_id>",
    "app_secret": "<your app_secret>",
    "verification_token": "<your app_verification_token>",
    "encrypt_key": "<your encrypt_key>",
    "is_lark": false
  },
  {
    "app_id": "<your app_id2>",
    "app_secret": "<your app_secret2>",
    "verification_token": "<your app_verification_token2>",
    "encrypt_key": "<your encrypt_key>",
    "is_lark": false
  }
]
```

## 商店应用（ISV / 多租户）

如需对接飞书应用商店应用，在对应的 Bot 配置中将 `is_isv` 设为 `true`（商店应用仅支持 `protocol` 为 `http` 的 Webhook 模式，不支持 WebSocket 长连接）：

```bash
FEISHU_BOTS='
[
  {
    "app_id": "<your isv app_id>",
    "app_secret": "<your isv app_secret>",
    "verification_token": "<your app_verification_token>",
    "encrypt_key": "<your encrypt_key>",
    "is_isv": true
  }
]
'
```

在飞书开发者后台配置事件上报地址 `http://$HOST:$PORT/feishu/$app_id`，并订阅 `app_ticket` 事件（以及可选的 `app_open`、`app_status_change`、`app_uninstalled` 生命周期事件）：

- 启动时适配器会自动注册 Webhook 路由，并在缓存中暂无 `app_ticket` 时主动触发一次 `app_ticket` 重推；收到飞书推送的 `app_ticket` 后会自动缓存。
- 每个租户会作为独立的 `Bot` 实例连接，`bot.self_id` 为 `{app_id}:{tenant_key}`（可通过 `Adapter.get_bot_id(app_id, tenant_key)` 构造），`bot.tenant_key` 为对应租户的 `tenant_key`，API 调用会自动使用该租户的 `tenant_access_token`。
- 收到租户的事件、首次启用（`app_open`）或启用（`app_status_change` 的 `start_by_tenant`）时会自动连接对应租户的 `Bot`；收到卸载（`app_uninstalled`）或停用（`stop_by_tenant` / `stop_by_platform`）时会自动断开并清理该租户的 token 缓存。
- 若需在收到事件前主动向某租户发送消息，可调用 `await adapter.connect_tenant(app_id, tenant_key)` 获取并连接该租户的 `Bot`。
- 多进程部署或希望跨重启保留 `app_ticket` 与 token 缓存时，可在注册适配器时传入自定义缓存策略（如 `larkify.cache.AsyncRedisCacheStrategy`）：

```python
from larkify.cache import AsyncRedisCacheStrategy
from nonebot.adapters.feishu import Adapter as FeishuAdapter

driver.register_adapter(FeishuAdapter, cache_strategy=AsyncRedisCacheStrategy(redis))
```

## 开启应用权限

应用拥有所需权限后，才能调用飞书接口获取相关信息。如果需要用到所有飞书平台的 API，请开启所有应用权限。

在仅群聊功能的情况下，需要为应用开启用户、消息、通讯录和群聊权限组所有权限，并且启用机器人角色以便获取机器人昵称。

## 配置飞书事件订阅

### 配置上报地址

在 **开发配置** > **事件与回调** 选单中使用以下地址作为事件订阅上报入口点，对应的以 `$` 开头的变量请使用 `.env.*` 文件中所定义的值进行替换，`$app_id` 替换为飞书开放平台提供的 App ID。

```bash
http://$HOST:$PORT/feishu/$app_id
```

### 配置事件订阅列表

:::tip[提示]

在添加事件订阅时请注意，带有（**历史版本**）字样的事件的格式为**不受支持的旧版事件格式**，请使用对应的**新版事件（不带历史版本字样）作为替代**。

:::

## 编写一个适用于飞书适配器的插件并加载

插件代码范例：

```python
from nonebot.plugin import on_command
from nonebot.typing import T_State
from nonebot.params import CommandArg
from nonebot.adapters.feishu import Bot as FeishuBot, MessageEvent, Message

helper = on_command("say")


@helper.handle()
async def feishu_helper(
    bot: FeishuBot,
    event: MessageEvent,
    state: T_State,
    command_arg: Message = CommandArg(),
):
    await helper.finish(command_arg, at_sender=True)
```

以上代码注册了一个对飞书平台适用的 `say` 指令，并会提取 `/say` 之后的内容发送到事件所对应的群或私聊。

大功告成！现在可以试试向机器人发送类似 `/say Hello, Feishu!` 的消息进行测试了。
