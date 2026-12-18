# nonebot.adapters.feishu.adapter

## _def_ `translate_errors()` {#translate-errors}

- **说明:** 把 larkify 的异常转换为 NoneBot 的异常。

- **参数**

  empty

- **返回**

  - Generator[None, None, None]

## _class_ `Dispatcher(adapter, bot_config)` {#Dispatcher}

- **说明**

  把事件交给 NoneBot。

  Webhook 的校验、解密和长连接的确认都由 larkify 完成，这里收到的事件已通过校验。

- **参数**

  - `adapter` (Adapter)

  - `bot_config` ([BotConfig](config.md#BotConfig))

### _async method_ `adispatch(data)` {#Dispatcher-adispatch}



- **参数**

  - `data` (Mapping[str, Any])

- **返回**

  - None

## _class_ `Adapter(driver, *, cache_strategy=None, **kwargs)` {#Adapter}



- **参数**

  - `driver` (Driver)

  - `cache_strategy` (BaseCacheStrategy | None)

  - `**kwargs` (Any)

### _class-var_ `event_models` {#Adapter-event-models}

- **类型:** StringTrie

- **说明:** 所有事件模型索引

### _classmethod_ `get_name()` {#Adapter-get-name}

- **说明:** 适配器名称: `Feishu`

- **参数**

  empty

- **返回**

  - str

### _staticmethod_ `get_bot_id(app_id, tenant_key=None)` {#Adapter-get-bot-id}

- **说明:** 获取 Bot 的 `self_id`。自建应用为 `app_id`，商店应用按租户区分，为 `{app_id}:{tenant_key}`。

- **参数**

  - `app_id` (str)

  - `tenant_key` (str | None)

- **返回**

  - str

### _async method_ `save_app_ticket(bot_config, app_ticket)` {#Adapter-save-app-ticket}

- **说明:** 保存商店应用的 `app_ticket` 到缓存。

- **参数**

  - `bot_config` ([BotConfig](config.md#BotConfig) | str)

  - `app_ticket` (str)

- **返回**

  - None

### _async method_ `get_app_ticket(app_id)` {#Adapter-get-app-ticket}

- **说明:** 从缓存读取商店应用的 `app_ticket`。

- **参数**

  - `app_id` ([BotConfig](config.md#BotConfig) | str)

- **返回**

  - str | None

### _async method_ `resend_app_ticket(bot_config)` {#Adapter-resend-app-ticket}

- **说明:** 主动触发飞书重新推送商店应用的 `app_ticket`。

- **参数**

  - `bot_config` ([BotConfig](config.md#BotConfig) | str)

- **返回**

  - None

### _async method_ `connect_tenant(bot_config, tenant_key)` {#Adapter-connect-tenant}

- **说明:** 连接并返回商店应用在指定租户下的 Bot 实例，已连接时直接复用。

- **参数**

  - `bot_config` ([BotConfig](config.md#BotConfig) | str)

  - `tenant_key` (str)

- **返回**

  - [Bot](bot.md#Bot)

### _async method_ `disconnect_tenant(app_id, tenant_key)` {#Adapter-disconnect-tenant}

- **说明:** 断开商店应用在指定租户下的 Bot 实例并清理该租户的 token 缓存。

- **参数**

  - `app_id` ([BotConfig](config.md#BotConfig) | str)

  - `tenant_key` (str)

- **返回**

  - None

### _async method_ `startup()` {#Adapter-startup}



- **参数**

  empty

- **返回**

  - untyped

### _method_ `setup()` {#Adapter-setup}



- **参数**

  empty

- **返回**

  - None

### _method_ `create_task(coroutine)` {#Adapter-create-task}

- **说明:** 运行后台任务，并持有其引用直至结束。

- **参数**

  - `coroutine` (Coroutine[Any, Any, None])

- **返回**

  - None

### _method_ `get_api_base(bot_config)` {#Adapter-get-api-base}



- **参数**

  - `bot_config` ([BotConfig](config.md#BotConfig))

- **返回**

  - URL

### _method_ `create_client(bot_config, *, tenant_key=None)` {#Adapter-create-client}



- **参数**

  - `bot_config` ([BotConfig](config.md#BotConfig))

  - `tenant_key` (str | None)

- **返回**

  - Feishu[AppAuthStrategy | IsvAppAuthStrategy]

### _async method_ `get_bot_info(bot_config, *, tenant_key=None)` {#Adapter-get-bot-info}



- **参数**

  - `bot_config` ([BotConfig](config.md#BotConfig))

  - `tenant_key` (str | None)

- **返回**

  - BotInfoResponse

### _classmethod_ `json_to_event(json_data)` {#Adapter-json-to-event}

- **说明:** 将 json 数据转换为 Event 对象。

- **参数**

  - `json_data` (Any): json 数据

  - `self_id`: 当前 Event 对应的 Bot

- **返回**

  - [Event](event.md#Event) | None: Event 对象，如果解析失败则返回 None

### _classmethod_ `add_custom_model(model)` {#Adapter-add-custom-model}

- **说明:** 插入或覆盖一个自定义的 Event 类型。 需提供 `__event__` 属性，进行事件模型索引， 格式为 `{post_type}[.{sub_type}]`，如: `message.private`。

- **参数**

  - `model` (type[[Event](event.md#Event)]): 自定义的 Event 类型

- **返回**

  - None

### _classmethod_ `get_event_model(event_name)` {#Adapter-get-event-model}

- **说明:** 根据事件名获取对应 `Event Model` 及 `FallBack Event Model` 列表， 不包括基类 `Event`。

- **参数**

  - `event_name` (str)

- **返回**

  - list[type[[Event](event.md#Event)]]

### _classmethod_ `custom_send(send_func)` {#Adapter-custom-send}

- **说明:** 自定义 Bot 的回复函数。

- **参数**

  - `send_func` (([Bot](bot.md#Bot), [Event](event.md#Event), str | [Message](message.md#Message) | [MessageSegment](message.md#MessageSegment)) -> Any)

- **返回**

  - untyped
