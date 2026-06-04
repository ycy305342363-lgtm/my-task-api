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
def sample_user():
    """示例用户数据"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    }


class TestUserAPI:
    """用户API测试"""

    def test_create_user(self, client, sample_user):
        """测试创建用户"""
        response = client.post("/api/users/", json=sample_user)
        assert response.status_code == 201

        data = response.json()
        assert data["username"] == sample_user["username"]
        assert data["email"] == sample_user["email"]
        assert "id" in data
        assert data["is_active"] is True

    def test_create_user_duplicate_username(self, client, sample_user):
        """测试创建重复用户名的用户"""
        # 创建第一个用户
        client.post("/api/users/", json=sample_user)

        # 尝试创建同名用户
        response = client.post("/api/users/", json=sample_user)
        assert response.status_code == 400
        assert "用户名已存在" in response.json()["detail"]

    def test_create_user_invalid_email(self, client):
        """测试创建无效邮箱的用户"""
        user_data = {
            "username": "testuser",
            "email": "invalid-email",
            "password": "password123"
        }
        response = client.post("/api/users/", json=user_data)
        assert response.status_code == 422  # Pydantic验证错误

    def test_get_user(self, client, sample_user):
        """测试获取用户"""
        # 创建用户
        create_response = client.post("/api/users/", json=sample_user)
        user_id = create_response.json()["id"]

        # 获取用户
        response = client.get(f"/api/users/{user_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == user_id
        assert data["username"] == sample_user["username"]

    def test_get_user_not_found(self, client):
        """测试获取不存在的用户"""
        response = client.get("/api/users/999")
        assert response.status_code == 404

    def test_get_users(self, client, sample_user):
        """测试获取用户列表"""
        # 创建用户
        client.post("/api/users/", json=sample_user)

        # 获取用户列表
        response = client.get("/api/users/")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_update_user(self, client, sample_user):
        """测试更新用户"""
        # 创建用户
        create_response = client.post("/api/users/", json=sample_user)
        user_id = create_response.json()["id"]

        # 更新用户
        update_data = {"username": "newusername"}
        response = client.put(f"/api/users/{user_id}", json=update_data)
        assert response.status_code == 200

        data = response.json()
        assert data["username"] == "newusername"

    def test_delete_user(self, client, sample_user):
        """测试删除用户"""
        # 创建用户
        create_response = client.post("/api/users/", json=sample_user)
        user_id = create_response.json()["id"]

        # 删除用户
        response = client.delete(f"/api/users/{user_id}")
        assert response.status_code == 204

        # 验证用户已删除
        response = client.get(f"/api/users/{user_id}")
        assert response.status_code == 404

    def test_login(self, client, sample_user):
        """测试用户登录"""
        # 创建用户
        client.post("/api/users/", json=sample_user)

        # 登录
        login_data = {
            "username": sample_user["username"],
            "password": sample_user["password"]
        }
        response = client.post("/api/users/login", json=login_data)
        assert response.status_code == 200

        data = response.json()
        assert data["username"] == sample_user["username"]

    def test_login_wrong_password(self, client, sample_user):
        """测试错误密码登录"""
        # 创建用户
        client.post("/api/users/", json=sample_user)

        # 使用错误密码登录
        login_data = {
            "username": sample_user["username"],
            "password": "wrongpassword"
        }
        response = client.post("/api/users/login", json=login_data)
        assert response.status_code == 401
