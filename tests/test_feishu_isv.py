import asyncio
import copy
import json
from pathlib import Path
from typing import Any

from larkify import IsvAppAuthStrategy
from larkify.auth.app import IsvAppAuth
from larkify.cache import MemCacheStrategy
from larkify.webhooks import sign
from larkify.webhooks.crypto import encrypt
from nonebug import App
from pydantic import ValidationError
import pytest

import nonebot
from nonebot.adapters.feishu import ActionFailed, Adapter, Bot, Event, GroupMessageEvent
from nonebot.adapters.feishu import adapter as adapter_module
from nonebot.adapters.feishu.adapter import Dispatcher
from nonebot.adapters.feishu.bot import _check_at_me
from nonebot.adapters.feishu.config import BotConfig, Config
from nonebot.config import Env
from nonebot.drivers.none import Driver as NoneDriver

with (Path(__file__).parent.joinpath("data", "events.json")).open("r", encoding="utf8") as f:
    test_events = json.load(f)

ISV_APP_ID = "app_id_isv"
ISV_TOKEN = "verification_token_isv"
ISV_ENCRYPT_KEY = "encrypt_key_isv"

isv_config = BotConfig(
    app_id=ISV_APP_ID,
    app_secret="app_secret_isv",
    verification_token=ISV_TOKEN,
    is_isv=True,
)
encrypted_isv_config = BotConfig(
    app_id="app_id_isv_encrypted",
    app_secret="app_secret_isv_encrypted",
    verification_token=ISV_TOKEN,
    encrypt_key=ISV_ENCRYPT_KEY,
    is_isv=True,
)
self_built_config = BotConfig(
    app_id="app_id_self_built",
    app_secret="app_secret_self_built",
    verification_token="token_self_built",
)


def v1_event(event_body: dict[str, Any], token: str = ISV_TOKEN) -> dict[str, Any]:
    return {
        "ts": "1700000000.000000",
        "uuid": "uuid_1",
        "token": token,
        "type": "event_callback",
        "event": event_body,
    }


def app_ticket_v1(ticket: str, app_id: str = ISV_APP_ID, token: str = ISV_TOKEN) -> dict[str, Any]:
    return v1_event({"app_id": app_id, "type": "app_ticket", "app_ticket": ticket}, token=token)


def message_v2(tenant_key: str, *, app_id: str = ISV_APP_ID, token: str = ISV_TOKEN, index: int = 0) -> dict[str, Any]:
    event = copy.deepcopy(test_events[index])
    event.pop("_model", None)
    event["header"]["token"] = token
    event["header"]["app_id"] = app_id
    event["header"]["tenant_key"] = tenant_key
    return event


def encrypted(payload: dict[str, Any], encrypt_key: str = ISV_ENCRYPT_KEY) -> bytes:
    plaintext = json.dumps(payload).encode()
    return json.dumps({"encrypt": encrypt(encrypt_key, plaintext, b"0123456789abcdef")}).encode()


def signed(body: bytes, encrypt_key: str = ISV_ENCRYPT_KEY) -> dict[str, str]:
    return {
        "X-Lark-Request-Timestamp": "1700000000",
        "X-Lark-Request-Nonce": "nonce",
        "X-Lark-Signature": sign(encrypt_key, "1700000000", "nonce", body),
    }


async def flush_tasks(adapter: Adapter) -> None:
    while adapter.tasks:
        await asyncio.gather(*list(adapter.tasks))


@pytest.fixture
def adapter(monkeypatch: pytest.MonkeyPatch) -> Adapter:
    adapter = nonebot.get_adapter(Adapter)
    monkeypatch.setattr(adapter, "bots", {})
    monkeypatch.setattr(adapter, "bot_apps", {isv_config.app_id: isv_config})
    monkeypatch.setattr(adapter, "dispatchers", {})
    monkeypatch.setattr(adapter, "cache_strategy", MemCacheStrategy())
    monkeypatch.setattr(adapter, "tasks", set())
    monkeypatch.setattr(adapter, "bot_connect", lambda bot: adapter.bots.__setitem__(bot.self_id, bot))
    monkeypatch.setattr(adapter, "bot_disconnect", lambda bot: adapter.bots.pop(bot.self_id))
    return adapter


def test_isv_bot_config_validation():
    assert isv_config.is_isv is True
    assert isv_config.protocol == "http"

    with pytest.raises(ValidationError, match="WebSocket"):
        BotConfig(
            app_id="app_id_isv_ws",
            app_secret="secret",
            verification_token="token",
            is_isv=True,
            protocol="ws",
        )


def test_isv_requires_asgi_driver(monkeypatch: pytest.MonkeyPatch):
    driver = nonebot.get_driver()
    monkeypatch.setattr(adapter_module, "get_plugin_config", lambda _: Config(feishu_bots=[isv_config]))

    with pytest.raises(RuntimeError, match="ASGI"):
        Adapter(NoneDriver(Env(environment=driver.env), driver.config))


def test_create_client_uses_isv_auth_and_shared_cache(adapter: Adapter):
    client = adapter.create_client(isv_config, tenant_key="tk_a")

    assert isinstance(client.auth, IsvAppAuthStrategy)
    assert client.auth.app_id == isv_config.app_id
    assert client.auth.tenant_key == "tk_a"
    assert client.config.cache_strategy is adapter.cache_strategy


def test_adapter_accepts_custom_cache_strategy(monkeypatch: pytest.MonkeyPatch):
    driver = nonebot.get_driver()
    custom_cache = MemCacheStrategy()
    monkeypatch.setattr(adapter_module, "get_plugin_config", lambda _: Config(feishu_bots=[]))

    custom_adapter = Adapter(driver, cache_strategy=custom_cache)

    assert custom_adapter.cache_strategy is custom_cache
    assert custom_adapter.create_client(isv_config).config.cache_strategy is custom_cache


@pytest.mark.anyio
async def test_startup_registers_isv_webhook_and_requests_app_ticket(adapter: Adapter, monkeypatch: pytest.MonkeyPatch):
    setups: list[Any] = []
    resent: list[str] = []

    async def resend(bot_config: BotConfig | str) -> None:
        config = bot_config if isinstance(bot_config, BotConfig) else adapter.bot_apps[bot_config]
        resent.append(config.app_id)

    monkeypatch.setattr(adapter, "setup_http_server", setups.append)
    monkeypatch.setattr(adapter, "resend_app_ticket", resend)
    monkeypatch.setattr(adapter.feishu_config, "feishu_bots", [isv_config])

    await adapter.startup()
    await flush_tasks(adapter)

    # 再次启动时幂等跳过，不重复注册路由或重复请求 app_ticket
    await adapter.startup()
    await flush_tasks(adapter)

    assert isv_config.app_id in adapter.dispatchers
    assert not adapter.bots
    assert [str(setup.path) for setup in setups] == [f"/feishu/{isv_config.app_id}"]
    assert resent == [isv_config.app_id]


@pytest.mark.anyio
async def test_startup_skips_resend_when_app_ticket_cached(adapter: Adapter, monkeypatch: pytest.MonkeyPatch):
    resent: list[str] = []

    async def resend(bot_config: BotConfig | str) -> None:
        resent.append(str(bot_config))

    await adapter.save_app_ticket(isv_config, "cached_ticket")
    monkeypatch.setattr(adapter, "setup_http_server", lambda _: None)
    monkeypatch.setattr(adapter, "resend_app_ticket", resend)
    monkeypatch.setattr(adapter.feishu_config, "feishu_bots", [isv_config])

    await adapter.startup()
    await flush_tasks(adapter)

    assert resent == []


@pytest.mark.anyio
async def test_startup_survives_resend_failure(adapter: Adapter, monkeypatch: pytest.MonkeyPatch):
    invalid_isv = BotConfig(
        app_id="app_id_invalid",
        app_secret="secret",
        verification_token=ISV_TOKEN,
        is_isv=True,
    )
    monkeypatch.setattr(adapter, "setup_http_server", lambda _: None)
    monkeypatch.setattr(adapter.feishu_config, "feishu_bots", [invalid_isv])

    await adapter.startup()
    await flush_tasks(adapter)

    assert invalid_isv.app_id in adapter.dispatchers


@pytest.mark.anyio
async def test_resend_app_ticket_calls_endpoint(adapter: Adapter):
    await adapter.resend_app_ticket(isv_config)

    invalid_isv = BotConfig(
        app_id="app_id_invalid",
        app_secret="secret",
        verification_token=ISV_TOKEN,
        is_isv=True,
    )
    with pytest.raises(ActionFailed):
        await adapter.resend_app_ticket(invalid_isv)


@pytest.mark.anyio
async def test_webhook_saves_v1_and_v2_app_ticket(adapter: Adapter):
    dispatcher = Dispatcher(adapter, isv_config)

    body = json.dumps(app_ticket_v1("ticket_1")).encode()
    resp = await dispatcher.ahandle(body, {})
    assert resp.status_code == 200
    assert await adapter.get_app_ticket(ISV_APP_ID) == "ticket_1"

    # 新推送的 app_ticket 覆盖旧值
    body = json.dumps(app_ticket_v1("ticket_2")).encode()
    resp = await dispatcher.ahandle(body, {})
    assert resp.status_code == 200
    assert await adapter.get_app_ticket(isv_config) == "ticket_2"

    # 兼容 V2 格式的 app_ticket
    v2_body = json.dumps(
        {
            "schema": "2.0",
            "header": {
                "event_id": "evt_1",
                "event_type": "app_ticket",
                "create_time": "1700000000000",
                "token": ISV_TOKEN,
                "app_id": ISV_APP_ID,
            },
            "event": {"app_id": ISV_APP_ID, "app_ticket": "ticket_3"},
        }
    ).encode()
    resp = await dispatcher.ahandle(v2_body, {})
    assert resp.status_code == 200
    assert await adapter.get_app_ticket(ISV_APP_ID) == "ticket_3"


@pytest.mark.anyio
async def test_webhook_saves_encrypted_app_ticket(adapter: Adapter):
    dispatcher = Dispatcher(adapter, encrypted_isv_config)
    payload = app_ticket_v1("secret_ticket", app_id=encrypted_isv_config.app_id)
    body = encrypted(payload)

    # 缺少签名被拒绝
    resp = await dispatcher.ahandle(body, {})
    assert resp.status_code == 401
    assert await adapter.get_app_ticket(encrypted_isv_config.app_id) is None

    # 带正确签名解密并保存
    resp = await dispatcher.ahandle(body, signed(body))
    assert resp.status_code == 200
    assert await adapter.get_app_ticket(encrypted_isv_config.app_id) == "secret_ticket"


@pytest.mark.anyio
@pytest.mark.parametrize(
    "payload",
    [
        pytest.param(v1_event({"app_id": ISV_APP_ID, "type": "app_ticket"}), id="v1 app_ticket missing ticket"),
        pytest.param(
            {
                "schema": "2.0",
                "header": {"event_type": "app_ticket", "token": ISV_TOKEN},
                "event": {},
            },
            id="v2 app_ticket missing ticket",
        ),
        pytest.param(
            {
                "schema": "2.0",
                "header": {"event_type": "im.message.receive_v1", "token": ISV_TOKEN},
                "event": {},
            },
            id="v2 missing tenant_key",
        ),
        pytest.param(v1_event({"app_id": ISV_APP_ID, "type": "app_open"}), id="app_open missing tenant_key"),
        pytest.param(
            v1_event({"app_id": ISV_APP_ID, "type": "app_status_change", "status": "stop_by_tenant"}),
            id="app_status_change missing tenant_key",
        ),
        pytest.param(
            v1_event({"app_id": ISV_APP_ID, "type": "app_uninstalled"}),
            id="app_uninstalled missing tenant_key",
        ),
        pytest.param(v1_event({"type": "unknown_v1_event"}), id="unknown v1 event"),
        pytest.param({"token": ISV_TOKEN, "event": {}}, id="missing header and type"),
    ],
)
async def test_webhook_rejects_malformed_isv_deliveries(adapter: Adapter, payload: dict[str, Any]):
    dispatcher = Dispatcher(adapter, isv_config)

    resp = await dispatcher.ahandle(json.dumps(payload).encode(), {})

    assert resp.status_code == 400


@pytest.mark.anyio
async def test_multi_tenant_events_connect_isolated_bots_and_call_api(
    adapter: Adapter, monkeypatch: pytest.MonkeyPatch
):
    handled: list[tuple[Bot, Event]] = []

    async def handle_event(self: Bot, event: Event) -> None:
        handled.append((self, event))

    monkeypatch.setattr(Bot, "handle_event", handle_event)
    dispatcher = Dispatcher(adapter, isv_config)
    await adapter.save_app_ticket(isv_config, "ticket_multi")

    for tenant in ("tenant_a", "tenant_b", "tenant_a"):
        resp = await dispatcher.ahandle(json.dumps(message_v2(tenant)).encode(), {})
        assert resp.status_code == 200
        await flush_tasks(adapter)

    bot_a_id = Adapter.get_bot_id(ISV_APP_ID, "tenant_a")
    bot_b_id = Adapter.get_bot_id(ISV_APP_ID, "tenant_b")
    assert set(adapter.bots) == {bot_a_id, bot_b_id}

    bot_a = adapter.bots[bot_a_id]
    bot_b = adapter.bots[bot_b_id]
    assert isinstance(bot_a, Bot)
    assert isinstance(bot_b, Bot)
    assert bot_a.tenant_key == "tenant_a"
    assert bot_b.tenant_key == "tenant_b"
    assert bot_a.bot_info.open_id == "open_id_tenant_a"
    assert bot_b.bot_info.open_id == "open_id_tenant_b"

    # 第二条 tenant_a 消息复用了同一个 Bot 实例
    assert [bot for bot, _ in handled] == [bot_a, bot_b, bot_a]
    assert all(isinstance(event, GroupMessageEvent) for _, event in handled)

    # 不同租户的 API 调用携带各自的 tenant_access_token
    echo_a = await bot_a.call_api("test/echo", method="GET")
    echo_b = await bot_b.call_api("test/echo", method="GET")
    assert echo_a["headers"]["Authorization"] == "Bearer tenant_access_token:tenant_a"
    assert echo_b["headers"]["Authorization"] == "Bearer tenant_access_token:tenant_b"

    # 类型化 rest API 也携带对应租户的 tenant_access_token
    rest_resp = await bot_a.rest.im.v1.message.async_create(
        receive_id_type="chat_id",
        receive_id="oc_1",
        msg_type="text",
        content="{}",
    )
    assert rest_resp.json()["headers"]["Authorization"] == "Bearer tenant_access_token:tenant_a"


@pytest.mark.anyio
async def test_concurrent_events_for_same_tenant_connect_once(adapter: Adapter, monkeypatch: pytest.MonkeyPatch):
    handled: list[Bot] = []
    info_calls = 0
    connect_calls = 0

    real_get_bot_info = adapter.get_bot_info

    async def slow_get_bot_info(bot_config: BotConfig, *, tenant_key: str | None = None):
        nonlocal info_calls
        info_calls += 1
        await asyncio.sleep(0.02)
        return await real_get_bot_info(bot_config, tenant_key=tenant_key)

    def track_connect(bot: Bot) -> None:
        nonlocal connect_calls
        connect_calls += 1
        adapter.bots[bot.self_id] = bot

    async def handle_event(self: Bot, event: Event) -> None:
        handled.append(self)

    monkeypatch.setattr(adapter, "get_bot_info", slow_get_bot_info)
    monkeypatch.setattr(adapter, "bot_connect", track_connect)
    monkeypatch.setattr(Bot, "handle_event", handle_event)

    dispatcher = Dispatcher(adapter, isv_config)
    await adapter.save_app_ticket(isv_config, "ticket_concurrent")

    body = json.dumps(message_v2("tenant_concurrent")).encode()
    responses = await asyncio.gather(*(dispatcher.ahandle(body, {}) for _ in range(5)))
    await flush_tasks(adapter)

    assert all(resp.status_code == 200 for resp in responses)
    assert info_calls == 1
    assert connect_calls == 1
    assert len(handled) == 5
    assert len({id(bot) for bot in handled}) == 1


@pytest.mark.anyio
async def test_event_before_app_ticket_does_not_crash_webhook(adapter: Adapter, monkeypatch: pytest.MonkeyPatch):
    handled: list[Event] = []

    async def handle_event(self: Bot, event: Event) -> None:
        handled.append(event)

    monkeypatch.setattr(Bot, "handle_event", handle_event)
    dispatcher = Dispatcher(adapter, isv_config)

    # 尚未收到 app_ticket 时收到事件，Webhook 仍正常返回 200，后台记日志并跳过
    resp = await dispatcher.ahandle(json.dumps(message_v2("tenant_early")).encode(), {})
    await flush_tasks(adapter)
    assert resp.status_code == 200
    assert not adapter.bots
    assert not handled

    # 收到 app_ticket 后，后续事件自动完成连接并分发
    await dispatcher.ahandle(json.dumps(app_ticket_v1("ticket_ready")).encode(), {})
    resp = await dispatcher.ahandle(json.dumps(message_v2("tenant_early")).encode(), {})
    await flush_tasks(adapter)
    assert resp.status_code == 200
    assert Adapter.get_bot_id(ISV_APP_ID, "tenant_early") in adapter.bots
    assert len(handled) == 1


@pytest.mark.anyio
async def test_isv_check_at_me_uses_each_tenants_open_id(adapter: Adapter):
    await adapter.save_app_ticket(isv_config, "ticket_at")
    bot_a = await adapter.connect_tenant(isv_config, "tenant_a")
    bot_b = await adapter.connect_tenant(isv_config, "tenant_b")

    raw = message_v2("tenant_a", index=1)
    raw["event"]["message"]["mentions"][0]["id"]["open_id"] = "open_id_tenant_a"

    event_for_a = Adapter.json_to_event(copy.deepcopy(raw))
    event_for_b = Adapter.json_to_event(copy.deepcopy(raw))
    assert isinstance(event_for_a, GroupMessageEvent)
    assert isinstance(event_for_b, GroupMessageEvent)

    _check_at_me(bot_a, event_for_a)
    _check_at_me(bot_b, event_for_b)

    assert event_for_a.to_me is True
    assert event_for_b.to_me is False


@pytest.mark.anyio
async def test_app_open_and_app_uninstalled_manage_tenant_bot(adapter: Adapter):
    dispatcher = Dispatcher(adapter, isv_config)
    await adapter.save_app_ticket(isv_config, "ticket_lifecycle")
    bot_id = Adapter.get_bot_id(ISV_APP_ID, "tenant_life")

    # 首次启用 -> 自动连接租户 Bot
    resp = await dispatcher.ahandle(
        json.dumps(v1_event({"app_id": ISV_APP_ID, "tenant_key": "tenant_life", "type": "app_open"})).encode(),
        {},
    )
    await flush_tasks(adapter)
    assert resp.status_code == 200
    assert bot_id in adapter.bots

    cache = await adapter.cache_strategy.get_async_cache_storage()
    tenant_cache_key = IsvAppAuth.TENANT_KEY.format(app_id=ISV_APP_ID, tenant_key="tenant_life")
    assert await cache.aget(tenant_cache_key) == "tenant_access_token:tenant_life"

    # 卸载 -> 断开租户 Bot 并清理该租户的 token 缓存
    resp = await dispatcher.ahandle(
        json.dumps(v1_event({"app_id": ISV_APP_ID, "tenant_key": "tenant_life", "type": "app_uninstalled"})).encode(),
        {},
    )
    await flush_tasks(adapter)
    assert resp.status_code == 200
    assert bot_id not in adapter.bots
    assert await cache.aget(tenant_cache_key) is None

    # 重复卸载未连接的租户不报错
    resp = await dispatcher.ahandle(
        json.dumps(v1_event({"app_id": ISV_APP_ID, "tenant_key": "tenant_life", "type": "app_uninstalled"})).encode(),
        {},
    )
    await flush_tasks(adapter)
    assert resp.status_code == 200


@pytest.mark.anyio
async def test_app_status_change_starts_and_stops_tenant_bot(adapter: Adapter):
    dispatcher = Dispatcher(adapter, isv_config)
    await adapter.save_app_ticket(isv_config, "ticket_status")
    bot_id = Adapter.get_bot_id(ISV_APP_ID, "tenant_status")

    async def send_status(status: str) -> int:
        payload = v1_event(
            {
                "app_id": ISV_APP_ID,
                "tenant_key": "tenant_status",
                "type": "app_status_change",
                "status": status,
            }
        )
        resp = await dispatcher.ahandle(json.dumps(payload).encode(), {})
        await flush_tasks(adapter)
        return resp.status_code

    assert await send_status("start_by_tenant") == 200
    assert bot_id in adapter.bots

    assert await send_status("unknown_future_status") == 200
    assert bot_id in adapter.bots

    assert await send_status("stop_by_tenant") == 200
    assert bot_id not in adapter.bots

    assert await send_status("start_by_tenant") == 200
    assert bot_id in adapter.bots

    assert await send_status("stop_by_platform") == 200
    assert bot_id not in adapter.bots


@pytest.mark.anyio
async def test_app_open_before_app_ticket_logs_safely(adapter: Adapter):
    dispatcher = Dispatcher(adapter, isv_config)

    resp = await dispatcher.ahandle(
        json.dumps(v1_event({"app_id": ISV_APP_ID, "tenant_key": "tenant_no_ticket", "type": "app_open"})).encode(),
        {},
    )
    await flush_tasks(adapter)

    assert resp.status_code == 200
    assert not adapter.bots


@pytest.mark.anyio
async def test_connect_and_disconnect_tenant_proactively(adapter: Adapter):
    await adapter.save_app_ticket(ISV_APP_ID, "ticket_proactive")

    bot = await adapter.connect_tenant(ISV_APP_ID, "tenant_pro")
    assert bot.self_id == f"{ISV_APP_ID}:tenant_pro"
    assert bot.tenant_key == "tenant_pro"
    assert await adapter.connect_tenant(isv_config, "tenant_pro") is bot

    await adapter.disconnect_tenant(isv_config, "tenant_pro")
    assert bot.self_id not in adapter.bots


@pytest.mark.anyio
async def test_isv_helpers_validate_arguments(adapter: Adapter):
    with pytest.raises(ValueError, match="app_ticket"):
        await adapter.save_app_ticket(isv_config, "")

    with pytest.raises(ValueError, match="not found"):
        await adapter.connect_tenant("unknown_app_id", "tk_1")

    with pytest.raises(ValueError, match="is_isv=True"):
        await adapter.connect_tenant(self_built_config, "tk_1")

    with pytest.raises(ValueError, match="tenant_key"):
        await adapter.connect_tenant(isv_config, "")

    with pytest.raises(ValueError, match="tenant_key"):
        await adapter.disconnect_tenant(ISV_APP_ID, "")

    await adapter.save_app_ticket(isv_config, "ticket_valid")
    with pytest.raises(ActionFailed, match="tenant"):
        await adapter.get_bot_info(isv_config)


@pytest.mark.anyio
async def test_isv_end_to_end_http_webhook(app: App, monkeypatch: pytest.MonkeyPatch):
    handled: list[tuple[Bot, Event]] = []

    async def handle_event(self: Bot, event: Event) -> None:
        handled.append((self, event))

    monkeypatch.setattr(Bot, "handle_event", handle_event)
    live_adapter = nonebot.get_adapter(Adapter)
    http_isv = BotConfig(
        app_id="app_id_isv_http",
        app_secret="app_secret_isv_http",
        verification_token="token_isv_http",
        is_isv=True,
    )
    monkeypatch.setattr(live_adapter.feishu_config, "feishu_bots", [*live_adapter.feishu_config.feishu_bots, http_isv])
    monkeypatch.setattr(live_adapter, "cache_strategy", MemCacheStrategy())

    bot_id = Adapter.get_bot_id(http_isv.app_id, "tenant_http")
    try:
        async with app.test_server() as ctx:
            await live_adapter.startup()
            await flush_tasks(live_adapter)
            client = ctx.get_client()
            url = f"/feishu/{http_isv.app_id}"

            # 1. URL challenge 验证
            resp = await client.post(
                url,
                json={"challenge": "ch_1", "token": http_isv.verification_token, "type": "url_verification"},
            )
            assert resp.status_code == 200
            assert resp.json() == {"challenge": "ch_1"}

            # 2. 接收 app_ticket
            resp = await client.post(
                url,
                json=app_ticket_v1("ticket_http", app_id=http_isv.app_id, token=http_isv.verification_token),
            )
            assert resp.status_code == 200
            assert resp.json() == {"msg": "success"}

            # 3. 接收租户消息事件
            resp = await client.post(
                url,
                json=message_v2("tenant_http", app_id=http_isv.app_id, token=http_isv.verification_token),
            )
            assert resp.status_code == 200
            await flush_tasks(live_adapter)

            assert bot_id in live_adapter.bots
            assert len(handled) == 1
            assert handled[0][0].self_id == bot_id
            assert isinstance(handled[0][1], GroupMessageEvent)

            # 4. 接收卸载事件并断开
            resp = await client.post(
                url,
                json=v1_event(
                    {"app_id": http_isv.app_id, "tenant_key": "tenant_http", "type": "app_uninstalled"},
                    token=http_isv.verification_token,
                ),
            )
            assert resp.status_code == 200
            await flush_tasks(live_adapter)
            assert bot_id not in live_adapter.bots
    finally:
        live_adapter.dispatchers.pop(http_isv.app_id, None)
        live_adapter.bot_apps.pop(http_isv.app_id, None)
        if (leftover := live_adapter.bots.get(bot_id)) is not None:
            live_adapter.bot_disconnect(leftover)
