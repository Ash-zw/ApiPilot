from typing import Any

from jsonpath_ng import parse
from requests import Response


class AssertUtil:
    @staticmethod
    def assert_status_code(response: Response, expected: int) -> None:
        actual = response.status_code
        assert actual == expected, f"Expected status code {expected}, got {actual}. Body: {response.text}"

    @staticmethod
    def assert_json_value(response: Response, json_path: str, expected: Any) -> None:
        data = response.json()
        matches = [match.value for match in parse(json_path).find(data)]
        assert matches, f"JSONPath '{json_path}' not found in response: {data}"
        assert matches[0] == expected, f"Expected {json_path}={expected}, got {matches[0]}. Body: {data}"

    @staticmethod
    def assert_contains(text: str, expected: str) -> None:
        assert expected in text, f"Expected '{expected}' to be contained in '{text}'"

    @staticmethod
    def assert_response_time(response: Response, max_ms: int | float) -> None:
        elapsed_ms = response.elapsed.total_seconds() * 1000
        assert elapsed_ms <= max_ms, f"Expected response time <= {max_ms}ms, got {elapsed_ms:.2f}ms"

