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
        "username": "itemowner",
        "email": "owner@example.com",
        "password": "password123"
    }
    response = client.post("/api/users/", json=user_data)
    return response.json()


@pytest.fixture
def sample_item(sample_user):
    """示例商品数据"""
    return {
        "name": "Test Item",
        "description": "A test item description",
        "price": 29.99,
        "stock": 100,
        "owner_id": sample_user["id"]
    }


class TestItemAPI:
    """商品API测试"""

    def test_create_item(self, client, sample_user):
        """测试创建商品"""
        item_data = {
            "name": "Test Item",
            "description": "A test item",
            "price": 29.99,
            "stock": 100
        }
        response = client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item_data
        )
        assert response.status_code == 201

        data = response.json()
        assert data["name"] == item_data["name"]
        assert data["price"] == item_data["price"]
        assert data["owner_id"] == sample_user["id"]

    def test_create_item_invalid_owner(self, client):
        """测试创建商品时所有者不存在"""
        item_data = {
            "name": "Test Item",
            "price": 29.99,
            "stock": 100
        }
        response = client.post("/api/items/?owner_id=999", json=item_data)
        assert response.status_code == 400

    def test_get_item(self, client, sample_user):
        """测试获取商品"""
        # 创建商品
        item_data = {
            "name": "Test Item",
            "price": 29.99,
            "stock": 100
        }
        create_response = client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item_data
        )
        item_id = create_response.json()["id"]

        # 获取商品
        response = client.get(f"/api/items/{item_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == item_id
        assert data["name"] == item_data["name"]

    def test_get_item_not_found(self, client):
        """测试获取不存在的商品"""
        response = client.get("/api/items/999")
        assert response.status_code == 404

    def test_search_items(self, client, sample_user):
        """测试搜索商品"""
        # 创建多个商品
        items_data = [
            {"name": "Laptop", "price": 999.99, "stock": 10},
            {"name": "Phone", "price": 599.99, "stock": 20},
            {"name": "Tablet", "price": 399.99, "stock": 15}
        ]
        for item in items_data:
            client.post(
                f"/api/items/?owner_id={sample_user['id']}",
                json=item
            )

        # 搜索商品
        response = client.get("/api/items/?keyword=Phone")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1

    def test_search_items_by_price(self, client, sample_user):
        """测试按价格搜索商品"""
        # 创建商品
        item_data = {"name": "Expensive Item", "price": 1000.00, "stock": 5}
        client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item_data
        )

        # 按价格范围搜索
        response = client.get("/api/items/?min_price=500&max_price=1500")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] >= 1

    def test_update_item(self, client, sample_user):
        """测试更新商品"""
        # 创建商品
        item_data = {"name": "Original Name", "price": 29.99, "stock": 100}
        create_response = client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item_data
        )
        item_id = create_response.json()["id"]

        # 更新商品
        update_data = {"name": "New Name", "price": 39.99}
        response = client.put(f"/api/items/{item_id}", json=update_data)
        assert response.status_code == 200

        data = response.json()
        assert data["name"] == "New Name"
        assert data["price"] == 39.99

    def test_delete_item(self, client, sample_user):
        """测试删除商品"""
        # 创建商品
        item_data = {"name": "To Delete", "price": 29.99, "stock": 100}
        create_response = client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item_data
        )
        item_id = create_response.json()["id"]

        # 删除商品
        response = client.delete(f"/api/items/{item_id}")
        assert response.status_code == 204

        # 验证商品已删除
        response = client.get(f"/api/items/{item_id}")
        assert response.status_code == 404

    def test_get_items_by_owner(self, client, sample_user):
        """测试获取用户的商品列表"""
        # 创建商品
        item_data = {"name": "Owner Item", "price": 29.99, "stock": 100}
        client.post(
            f"/api/items/?owner_id={sample_user['id']}",
            json=item_data
        )

        # 获取用户的商品
        response = client.get(f"/api/items/owner/{sample_user['id']}")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert data[0]["owner_id"] == sample_user["id"]
