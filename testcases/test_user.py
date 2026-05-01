import allure
import pytest

from common.assert_util import AssertUtil
from common.request_client import RequestClient
from common.yaml_util import read_yaml


@allure.epic("接口自动化测试")
@allure.feature("用户模块")
class TestUser:
    @pytest.mark.regression
    @pytest.mark.parametrize("case", read_yaml("data/user.yaml"), ids=lambda case: case["case_name"])
    def test_user_info(self, case: dict) -> None:
        with allure.step(case["case_name"]):
            response = RequestClient().request(
                method=case["method"],
                url=case["url"],
                auth=case.get("auth", False),
            )

        AssertUtil.assert_status_code(response, case["expected"]["status_code"])
        AssertUtil.assert_json_value(response, "$.code", case["expected"]["code"])
        if "username" in case["expected"]:
            AssertUtil.assert_json_value(response, "$.data.username", case["expected"]["username"])
        if "message" in case["expected"]:
            AssertUtil.assert_json_value(response, "$.message", case["expected"]["message"])

