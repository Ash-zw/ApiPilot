from typing import Any
from urllib.parse import urljoin

import requests

from common.config import Config
from common.context import Context
from common.logger import get_logger
from common.token_manager import TokenManager

try:
    import allure
except ImportError:  # pragma: no cover
    allure = None


class RequestClient:
    def __init__(self) -> None:
        self.env = Config.env()
        self.session = requests.Session()
        self.logger = get_logger("RequestClient")

    def request(
        self,
        method: str,
        url: str,
        auth: bool = False,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        data: Any = None,
        json: Any = None,
        extract: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> requests.Response:
        full_url = self._build_url(url)
        request_headers = Config.default_headers()
        request_headers.update(headers or {})
        if auth:
            request_headers.update(TokenManager.auth_header())

        params = Context.replace(params)
        data = Context.replace(data)
        json = Context.replace(json)

        self.logger.info("Request %s %s params=%s json=%s data=%s", method, full_url, params, json, data)
        response = self.session.request(
            method=method,
            url=full_url,
            headers=request_headers,
            params=params,
            data=data,
            json=json,
            timeout=kwargs.pop("timeout", self.env.timeout),
            **kwargs,
        )
        self.logger.info(
            "Response status=%s elapsed=%.2fms body=%s",
            response.status_code,
            response.elapsed.total_seconds() * 1000,
            response.text,
        )
        self._attach_allure(method, full_url, request_headers, params, json, data, response)

        try:
            Context.extract(response.json(), extract)
        except ValueError:
            pass

        return response

    def _build_url(self, url: str) -> str:
        if url.startswith(("http://", "https://")):
            return url
        return urljoin(f"{self.env.base_url}/", url.lstrip("/"))

    @staticmethod
    def _attach_allure(
        method: str,
        url: str,
        headers: dict[str, str],
        params: Any,
        json_body: Any,
        data: Any,
        response: requests.Response,
    ) -> None:
        if allure is None:
            return

        allure.attach(
            f"method: {method}\nurl: {url}\nheaders: {headers}\nparams: {params}\njson: {json_body}\ndata: {data}",
            name="request",
            attachment_type=allure.attachment_type.TEXT,
        )
        allure.attach(
            f"status: {response.status_code}\nelapsed_ms: {response.elapsed.total_seconds() * 1000:.2f}\nbody: {response.text}",
            name="response",
            attachment_type=allure.attachment_type.TEXT,
        )

