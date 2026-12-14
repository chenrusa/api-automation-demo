import pytest
from utils.request_util import api
from utils.db_util import query_order_status


class TestOrders:

    # 这里用 parametrize 批量制造 4 条用例
    @pytest.mark.parametrize("amount, expected_code", [
        (100, 201),  # 正常金额，应该返回？
        (-1, 400),  # 负数金额，应该返回？
        (0, 400),  # 金额为 0，应该返回？
        ("abc", 400),  # 金额传字符串，应该返回？
    ])
    def test_create_order_param(self, amount, expected_code, auth_headers):
        """参数化测试：不同的 amount 去创建订单"""
        payload = {"amount": amount}
        response = api.send_request("POST", "/orders", json=payload, headers=auth_headers)

        # 断言：实际返回的 code 应该等于你填的 expected_code
        assert response.status_code == expected_code

    def test_create_order_and_check_db(self, auth_headers):
        """核心用例：创建订单后，去数据库里查！"""
        payload = {"amount": 888}
        response = api.send_request("POST", "/orders", json=payload, headers=auth_headers)

        assert response.status_code == 201
        order_id = response.json().get("id")  # 拿到后端返回的订单号

        # 【最重要的一步】用我们的工具去数据库查这个订单号的状态
        db_status = query_order_status(order_id)

        # 断言：数据库里的状态必须和接口返回的状态一致
        assert db_status == "created"

    @pytest.mark.parametrize("page, size, expected_code", [
        (1, 10, 200),    # 正常翻页
        (0, 10, 200),    # page 为 0（看你后端怎么处理，通常返回空）
        ("abc", 10, 400),# page 传字符串（Flask 的 type=int 会直接报错 400）
    ])
    def test_get_orders_list_param(self, page, size, expected_code, auth_headers):
        """参数化测分页列表"""
        # 注意：这里是用 params 传查询参数
        response = api.send_request("GET", f"/orders/list?page={page}&size={size}", headers=auth_headers)
        assert response.status_code == expected_code

    def test_get_order_not_exist(self, auth_headers):
        """测试查一个不存在的订单号"""
        response = api.send_request("GET", "/orders/not-exist-123", headers=auth_headers)
        assert response.status_code == 404

    def test_cancel_order_and_check_db(self, auth_headers):
        """测试取消订单，并验证数据库状态变更"""
        # 1. 先创建一个订单
        create_res = api.send_request("POST", "/orders", json={"amount": 200}, headers=auth_headers)
        order_id = create_res.json().get("id")

        # 2. 取消这个订单
        del_res = api.send_request("DELETE", f"/orders/{order_id}", headers=auth_headers)
        assert del_res.status_code == 200

        # 3. 去数据库查，状态必须是 cancelled
        db_status = query_order_status(order_id)
        assert db_status == "cancelled"