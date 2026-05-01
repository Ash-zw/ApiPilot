import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from common.token_manager import TokenManager


VALID_TOKEN = "mock-token-123456"


class MockApiHandler(BaseHTTPRequestHandler):
    server_version = "ApiPilotMock/1.0"

    def do_GET(self) -> None:
        if self.path == "/api/user/info":
            if not self._is_authorized():
                self._send_json(401, {"code": 401, "message": "unauthorized"})
                return
            self._send_json(
                200,
                {
                    "code": 0,
                    "message": "success",
                    "data": {"user_id": 10001, "username": "test_user", "role": "tester"},
                },
            )
            return

        self._send_json(404, {"code": 404, "message": "not found"})

    def do_POST(self) -> None:
        if self.path == "/api/login":
            body = self._read_json_body()
            if body.get("username") == "test_user" and body.get("password") == "123456":
                self._send_json(
                    200,
                    {"code": 0, "message": "success", "data": {"token": VALID_TOKEN}},
                )
                return
            self._send_json(200, {"code": 1001, "message": "用户名或密码错误", "data": None})
            return

        if self.path == "/api/order/create":
            if not self._is_authorized():
                self._send_json(401, {"code": 401, "message": "unauthorized"})
                return

            body = self._read_json_body()
            quantity = body.get("quantity", 0)
            if not isinstance(quantity, int) or quantity <= 0:
                self._send_json(200, {"code": 2001, "message": "quantity must be greater than 0"})
                return

            self._send_json(
                200,
                {
                    "code": 0,
                    "message": "success",
                    "data": {
                        "order_id": "ORDER-202605010001",
                        "sku_id": body.get("sku_id"),
                        "quantity": quantity,
                    },
                },
            )
            return

        self._send_json(404, {"code": 404, "message": "not found"})

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _is_authorized(self) -> bool:
        return self.headers.get("Authorization") == f"Bearer {VALID_TOKEN}"

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw_body = self.rfile.read(length).decode("utf-8")
        return json.loads(raw_body or "{}")

    def _send_json(self, status_code: int, body: dict[str, Any]) -> None:
        response = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--env", action="store", default=None, help="Run cases with env: dev/test/pre/prod")


@pytest.fixture(scope="session", autouse=True)
def env_option(request: pytest.FixtureRequest) -> None:
    env = request.config.getoption("--env")
    if env:
        os.environ["APIPILOT_ENV"] = env


@pytest.fixture(scope="session", autouse=True)
def mock_api_server() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 18080), MockApiHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    TokenManager.clear()

    yield

    server.shutdown()
    server.server_close()
    TokenManager.clear()

