from typing import Literal, Self

from pydantic import BaseModel, Field, HttpUrl, model_validator


class BotConfig(BaseModel):
    """
    飞书适配器机器人配置类

    :配置项:

      - ``app_id``: 飞书开放平台后台“凭证与基础信息”处给出的 App ID
      - ``app_secret``: 飞书开放平台后台“凭证与基础信息”处给出的 App Secret
      - ``encrypt_key``: 飞书开放平台后台“事件订阅”处设置的 Encrypt Key
      - ``verification_token``: 飞书开放平台后台“事件订阅”处设置的 Verification Token
      - ``is_lark``: 是否使用 Lark（飞书海外版），默认为 false
      - ``is_isv``: 是否为应用商店应用（ISV），默认为 false
      - ``api_base``: 自定义开放平台 API Endpoint（用于私有化部署等场景）
      - ``protocol``: 连接方式，`http` 为 Webhook 回调，`ws` 为 WebSocket 长连接（仅企业自建应用）

    """

    app_id: str
    app_secret: str
    encrypt_key: str | None = None
    verification_token: str
    is_lark: bool = False
    is_isv: bool = False
    api_base: HttpUrl | None = None
    protocol: Literal["http", "ws"] = "http"

    @model_validator(mode="after")
    def _check_isv_protocol(self) -> Self:
        if self.is_isv and self.protocol == "ws":
            raise ValueError(
                "Store apps (`is_isv=True`) do not support WebSocket long connections; use `protocol='http'`"
            )
        return self


class Config(BaseModel):
    """
    飞书适配器全局配置类

    :配置项:

      - ``feishu_api_base``: 飞书国内版开放平台 API Endpoint
      - ``feishu_lark_api_base``: 飞书海外版（lark）开放平台 API Endpoint
      - ``feishu_bots``: 飞书适配器 Bot 配置列表，具体配置项参阅 BotConfig 类

    """

    feishu_api_base: HttpUrl = Field(HttpUrl("https://open.feishu.cn"))
    feishu_lark_api_base: HttpUrl = Field(HttpUrl("https://open.larksuite.com"))
    feishu_bots: list[BotConfig] = Field(default_factory=list)
