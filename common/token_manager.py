from __future__ import annotations

import requests

from common.config import Config
from common.logger import get_logger


class TokenManager:
    _token: str | None = None
    _logger = get_logger("TokenManager")

    @classmethod
    def get_token(cls) -> str:
        if cls._token:
            return cls._token

        env = Config.env()
        url = f"{env.base_url}/api/login"
        payload = {"username": env.username, "password": env.password}
        cls._logger.info("Requesting token from %s", url)
        response = requests.post(url, json=payload, timeout=env.timeout)
        response.raise_for_status()

        data = response.json()
        if data.get("code") != 0 or "token" not in data.get("data", {}):
            raise RuntimeError(f"Failed to get token: {data}")

        cls._token = data["data"]["token"]
        return cls._token

    @classmethod
    def auth_header(cls) -> dict[str, str]:
        return {"Authorization": f"Bearer {cls.get_token()}"}

    @classmethod
    def clear(cls) -> None:
        cls._token = None

