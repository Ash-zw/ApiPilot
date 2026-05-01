import re
from typing import Any

from jsonpath_ng import parse


class Context:
    _variables: dict[str, Any] = {}

    @classmethod
    def set(cls, key: str, value: Any) -> None:
        cls._variables[key] = value

    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        return cls._variables.get(key, default)

    @classmethod
    def clear(cls) -> None:
        cls._variables.clear()

    @classmethod
    def replace(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {key: cls.replace(item) for key, item in value.items()}
        if isinstance(value, list):
            return [cls.replace(item) for item in value]
        if not isinstance(value, str):
            return value

        def replace_match(match: re.Match[str]) -> str:
            variable_name = match.group(1)
            return str(cls.get(variable_name, match.group(0)))

        return re.sub(r"\$\{(\w+)}", replace_match, value)

    @classmethod
    def extract(cls, response_json: dict[str, Any], rules: dict[str, str] | None) -> None:
        if not rules:
            return

        for variable_name, json_path in rules.items():
            matches = [match.value for match in parse(json_path).find(response_json)]
            if matches:
                cls.set(variable_name, matches[0])

