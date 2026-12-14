import pytest
from utils.request_util import api


class TestLogin:

    def test_login_success(self):
        """测试正常登录"""
        payload = {"username": "test", "password": "123456"}
        response = api.send_request("POST", "/login", json=payload)

        assert response.status_code == 200
        assert "token" in response.json()

    def test_get_orders_without_token(self):
        """测试没带 token 访问受保护接口"""
        response = api.send_request("GET", "/orders")
        assert response.status_code == 401

    def test_get_orders_with_token(self, auth_headers):
        """测试带上 fixture 提供的 token 访问"""
        # 这里使用了 conftest.py 里的 auth_headers，不用自己拼 token 了
        response = api.send_request("GET", "/orders/123", headers=auth_headers)
        # 因为 123 这个订单大概率不存在，我们这里只断言状态码不是 401（说明鉴权通过了）
        assert response.status_code != 401