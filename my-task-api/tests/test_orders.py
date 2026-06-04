import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db


@pytest.fixture
def client():
    """创建测试客户端"""
    # 初始化数据库
    init_db()

    with TestClient(app) as c:
        yield c


@pytest.fixture
def sample_user(client):
    """创建示例用户"""
    user_data = {
        "username": "orderuser",
        "email": "order@example.com",
        "password": "password123"
    }
    response = client.post("/api/users/", json=user_data)
    return response.json()


@pytest.fixture
def sample_items(client, sample_user):
    """创建示例商品"""
    items_data = [
        {"name": "Item 1", "price": 10.00, "stock": 50},
        {"name": "Item 2", "price": 20.00, "stock": 30},
        {"name": "Item 3", "price": 30.00, "stock": 20}
    ]
    items = []
    for item in items_data:
        response = client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item
        )
        items.append(response.json())
    return items


class TestOrderAPI:
    """订单API测试"""

    def test_create_order(self, client, sample_user, sample_items):
        """测试创建订单"""
        order_data = {
            "items": [
                {"item_id": sample_items[0]["id"], "quantity": 2},
                {"item_id": sample_items[1]["id"], "quantity": 1}
            ]
        }
        response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        assert response.status_code == 201

        data = response.json()
        assert data["user_id"] == sample_user["id"]
        assert data["status"] == "pending"
        assert len(data["items"]) == 2
        assert data["total_amount"] == 40.00  # 10*2 + 20*1

    def test_create_order_insufficient_stock(self, client, sample_user, sample_items):
        """测试创建订单时库存不足"""
        order_data = {
            "items": [
                {"item_id": sample_items[0]["id"], "quantity": 100}  # 超过库存
            ]
        }
        response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        assert response.status_code == 400
        assert "库存不足" in response.json()["detail"]

    def test_create_order_nonexistent_item(self, client, sample_user):
        """测试创建订单时商品不存在"""
        order_data = {
            "items": [
                {"item_id": 999, "quantity": 1}
            ]
        }
        response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        assert response.status_code == 400

    def test_get_order(self, client, sample_user, sample_items):
        """测试获取订单"""
        # 创建订单
        order_data = {
            "items": [{"item_id": sample_items[0]["id"], "quantity": 1}]
        }
        create_response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        order_id = create_response.json()["id"]

        # 获取订单
        response = client.get(f"/api/orders/{order_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == order_id
        assert data["user_id"] == sample_user["id"]

    def test_get_order_not_found(self, client):
        """测试获取不存在的订单"""
        response = client.get("/api/orders/999")
        assert response.status_code == 404

    def test_get_orders_by_user(self, client, sample_user, sample_items):
        """测试获取用户订单列表"""
        # 创建多个订单
        for i in range(3):
            order_data = {
                "items": [{"item_id": sample_items[0]["id"], "quantity": 1}]
            }
            client.post(
                f"/api/orders/?user_id={sample_user['id']}",
                json=order_data
            )

        # 获取用户订单
        response = client.get(f"/api/orders/?user_id={sample_user['id']}")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3

    def test_update_order_status(self, client, sample_user, sample_items):
        """测试更新订单状态"""
        # 创建订单
        order_data = {
            "items": [{"item_id": sample_items[0]["id"], "quantity": 1}]
        }
        create_response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        order_id = create_response.json()["id"]

        # 更新状态为已支付
        response = client.put(
            f"/api/orders/{order_id}/status",
            json={"status": "paid"}
        )
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "paid"

    def test_update_order_status_invalid(self, client, sample_user, sample_items):
        """测试更新订单状态为无效状态"""
        # 创建订单
        order_data = {
            "items": [{"item_id": sample_items[0]["id"], "quantity": 1}]
        }
        create_response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        order_id = create_response.json()["id"]

        # 尝试更新为无效状态
        response = client.put(
            f"/api/orders/{order_id}/status",
            json={"status": "invalid_status"}
        )
        assert response.status_code == 400

    def test_cancel_order(self, client, sample_user, sample_items):
        """测试取消订单"""
        # 创建订单
        order_data = {
            "items": [{"item_id": sample_items[0]["id"], "quantity": 2}]
        }
        create_response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        order_id = create_response.json()["id"]

        # 取消订单
        response = client.post(f"/api/orders/{order_id}/cancel")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "cancelled"

        # 验证库存已恢复
        item_response = client.get(f"/api/items/{sample_items[0]['id']}")
        assert item_response.json()["stock"] == 50  # 原始库存

    def test_cancel_order_already_paid(self, client, sample_user, sample_items):
        """测试取消已支付的订单"""
        # 创建订单
        order_data = {
            "items": [{"item_id": sample_items[0]["id"], "quantity": 1}]
        }
        create_response = client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )
        order_id = create_response.json()["id"]

        # 先支付
        client.put(
            f"/api/orders/{order_id}/status",
            json={"status": "paid"}
        )

        # 取消订单（应该可以）
        response = client.post(f"/api/orders/{order_id}/cancel")
        assert response.status_code == 200

    def test_get_orders_by_status(self, client, sample_user, sample_items):
        """测试按状态获取订单"""
        # 创建订单
        order_data = {
            "items": [{"item_id": sample_items[0]["id"], "quantity": 1}]
        }
        client.post(
            f"/api/orders/?user_id={sample_user['id']}",
            json=order_data
        )

        # 按状态获取订单
        response = client.get(
            f"/api/orders/status/pending?user_id={sample_user['id']}"
        )
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert all(order["status"] == "pending" for order in data)
