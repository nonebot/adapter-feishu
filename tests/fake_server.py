import base64
import json
from pathlib import Path
import time
from typing import TypeVar

from werkzeug import Request, Response
from werkzeug.datastructures import MultiDict

K = TypeVar("K")
V = TypeVar("V")


def json_safe(string, content_type="application/octet-stream") -> str:
    try:
        string = string.decode("utf-8")
        json.dumps(string)
        return string
    except (ValueError, TypeError):
        return b"".join(
            [
                b"data:",
                content_type.encode("utf-8"),
                b";base64,",
                base64.b64encode(string),
            ]
        ).decode("utf-8")


def flattern(d: "MultiDict[K, V]") -> dict[K, V | list[V]]:
    return {k: v[0] if len(v) == 1 else v for k, v in d.to_dict(flat=False).items()}


def http_echo(request: Request) -> Response:
    try:
        _json = json.loads(request.data.decode("utf-8"))
    except (ValueError, TypeError):
        _json = None

    return Response(
        json.dumps(
            {
                "url": request.url,
                "method": request.method,
                "origin": request.headers.get("X-Forwarded-For", request.remote_addr),
                "headers": flattern(MultiDict((k, v) for k, v in request.headers.items())),
                "args": flattern(request.args),
                "form": flattern(request.form),
                "data": json_safe(request.data),
                "json": _json,
                "files": flattern(
                    MultiDict(
                        (
                            k,
                            json_safe(
                                v.read(),
                                request.files[k].content_type or "application/octet-stream",
                            ),
                        )
                        for k, v in request.files.items()
                    )
                ),
            }
        ),
        status=200,
        content_type="application/json",
    )


def json_response(body: dict, status: int = 200, headers: dict | None = None) -> Response:
    return Response(json.dumps(body), status=status, headers=headers, content_type="application/json")


def handle_get_tenant_access_token(request: Request):
    if json.loads(request.data)["app_id"] == "app_id_invalid":
        return json_response({"code": 10003, "msg": "invalid param"}, status=400)

    return Response(
        json.dumps(
            {
                "code": 0,
                "msg": "ok",
                "tenant_access_token": "tenant_access_token",
                "expire": 7200,
            }
        ),
        status=200,
        content_type="application/json",
    )


def handle_get_isv_app_access_token(request: Request):
    body = json.loads(request.data)
    if body.get("app_id") == "app_id_invalid" or body.get("app_ticket") == "ticket_invalid":
        return json_response({"code": 10003, "msg": "invalid param"}, status=400)

    return json_response(
        {
            "code": 0,
            "msg": "ok",
            "app_access_token": f"app_access_token:{body['app_ticket']}",
            "expire": 7200,
        }
    )


def handle_get_isv_tenant_access_token(request: Request):
    body = json.loads(request.data)
    app_token = body.get("app_access_token", "")
    tenant_key = body.get("tenant_key", "")
    if not app_token.startswith("app_access_token:") or tenant_key == "tenant_invalid":
        return json_response({"code": 10003, "msg": "invalid param"}, status=400)

    return json_response(
        {
            "code": 0,
            "msg": "ok",
            "tenant_access_token": f"tenant_access_token:{tenant_key}",
            "expire": 7200,
        }
    )


def handle_resend_app_ticket(request: Request):
    body = json.loads(request.data)
    if body.get("app_id") == "app_id_invalid":
        return json_response({"code": 10003, "msg": "invalid param"}, status=400)

    return json_response({"code": 0, "msg": "ok"})


def handle_get_bot_info(request: Request):
    with open(Path(__file__).parent.joinpath("data", "bots_info.json")) as f:
        bots_info = json.load(f)

    auth = request.headers.get("Authorization", "")
    prefix = "Bearer tenant_access_token:"
    if auth.startswith(prefix):
        tenant_key = auth.removeprefix(prefix)
        bots_info["bot"]["open_id"] = f"open_id_{tenant_key}"

    return Response(
        json.dumps(bots_info),
        status=200,
        content_type="application/json",
    )


def handle_slow():
    time.sleep(0.3)
    return json_response({"code": 0, "msg": "success", "data": {}})


ROUTES = {
    "/open-apis/test/http_error": lambda: json_response(
        {"code": 230001, "msg": "invalid"}, status=400, headers={"x-tt-logid": "log_1"}
    ),
    "/open-apis/test/business_error": lambda: json_response({"code": 230002, "msg": "bot not in chat"}),
    "/open-apis/test/binary": lambda: Response(b"\x89PNG\xff\xfe", content_type="image/png"),
    "/open-apis/test/empty": lambda: Response(b"", content_type="application/json"),
    "/open-apis/test/slow": handle_slow,
    "/open-apis/im/v1/messages/om_invalid": lambda: json_response({"code": 230001, "msg": "invalid"}, status=400),
}


@Request.application
def request_handler(request: Request) -> Response:
    if request.path == "/open-apis/auth/v3/tenant_access_token/internal":
        return handle_get_tenant_access_token(request)

    elif request.path == "/open-apis/auth/v3/tenant_access_token":
        return handle_get_isv_tenant_access_token(request)

    elif request.path == "/open-apis/auth/v3/app_access_token":
        return handle_get_isv_app_access_token(request)

    elif request.path == "/open-apis/auth/v3/app_ticket/resend":
        return handle_resend_app_ticket(request)

    elif request.path == "/open-apis/bot/v3/info":
        return handle_get_bot_info(request)

    elif handler := ROUTES.get(request.path):
        return handler()

    return http_echo(request)
