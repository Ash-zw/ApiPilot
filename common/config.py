import os
from dataclasses import dataclass
from typing import Any

from common.yaml_util import read_yaml


@dataclass(frozen=True)
class EnvConfig:
    name: str
    base_url: str
    username: str
    password: str
    timeout: int | float = 5


class Config:
    @staticmethod
    def current_env_name() -> str:
        config = read_yaml("config/config.yaml")
        return os.getenv("APIPILOT_ENV", config.get("env", "test"))

    @staticmethod
    def env() -> EnvConfig:
        config = read_yaml("config/config.yaml")
        env_name = Config.current_env_name()
        env_config: dict[str, Any] | None = config.get(env_name)
        if not env_config:
            raise KeyError(f"Environment '{env_name}' not found in config/config.yaml")

        return EnvConfig(
            name=env_name,
            base_url=env_config["base_url"].rstrip("/"),
            username=env_config["username"],
            password=env_config["password"],
            timeout=env_config.get("timeout", 5),
        )

    @staticmethod
    def default_headers() -> dict[str, str]:
        return read_yaml("config/headers.yaml").get("default", {})

