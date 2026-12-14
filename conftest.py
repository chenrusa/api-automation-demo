import pytest
from utils.request_util import api


@pytest.fixture(scope="session")
def login_token():
    """全局登录 Fixture，运行一次，所有用例共用"""
    payload = {"username": "test", "password": "123456"}
    response = api.send_request("POST", "/login", json=payload)

    # 断言确保登录一定成功，否则后面全报错
    assert response.status_code == 200
    token = response.json().get("token")
    return token


@pytest.fixture
def auth_headers(login_token):
    """拼装好带有 token 的 headers，方便直接传给请求"""
    return {"Authorization": f"Bearer {login_token}"}