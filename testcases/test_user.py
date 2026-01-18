"""用户模块测试用例"""
import allure
import pytest

from common.utils import get_test_data


@allure.feature("用户模块")
@allure.story("登录")
class TestLogin:
    """登录功能测试"""

    @allure.title("正常登录")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_login_success(self, http_client):
        """测试正常登录场景"""
        data = get_test_data("user/login", "test_login_success")

        with allure.step("发送登录请求"):
            resp = http_client.post("/api/v1/login", json=data['request'])

        with allure.step("验证响应状态码"):
            assert resp.status_code == data['expected']['status_code']

        with allure.step("验证响应内容"):
            result = resp.json()
            assert result['code'] == data['expected']['json']['code']

    @allure.title("密码错误")
    @pytest.mark.regression
    def test_login_wrong_password(self, http_client):
        """测试密码错误场景"""
        data = get_test_data("user/login", "test_login_wrong_password")

        resp = http_client.post("/api/v1/login", json=data['request'])

        assert resp.status_code == data['expected']['status_code']
        result = resp.json()
        assert result['code'] == data['expected']['json']['code']
        assert result['message'] == data['expected']['json']['message']

    @allure.title("登录参数化测试-{case[description]}")
    @pytest.mark.regression
    @pytest.mark.parametrize("case", get_test_data("user/login", "test_login_params") or [])
    def test_login_parametrize(self, http_client, case):
        """参数化登录测试"""
        resp = http_client.post("/api/v1/login", json={
            "username": case['username'],
            "password": case['password']
        })

        result = resp.json()
        assert result['code'] == case['expect_code'], f"期望 code={case['expect_code']}, 实际={result['code']}"
