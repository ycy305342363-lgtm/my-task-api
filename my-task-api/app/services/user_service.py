from datetime import datetime
from typing import Optional, List

from app.database import get_db
from app.models import UserCreate, UserUpdate, UserResponse
from app.utils.validators import validate_email


class UserService:
    """用户服务类"""

    def create_user(self, user: UserCreate) -> UserResponse:
        """创建用户"""
        # 验证邮箱格式
        if not validate_email(user.email):
            raise ValueError("邮箱格式不正确")

        with get_db() as conn:
            cursor = conn.cursor()

            # 检查用户名是否已存在
            cursor.execute("SELECT id FROM users WHERE username = ?", (user.username,))
            if cursor.fetchone():
                raise ValueError("用户名已存在")

            # 检查邮箱是否已存在
            cursor.execute("SELECT id FROM users WHERE email = ?", (user.email,))
            if cursor.fetchone():
                raise ValueError("邮箱已存在")

            # 创建用户
            cursor.execute(
                """INSERT INTO users (username, email, password, is_active, created_at)
                   VALUES (?, ?, ?, 1, ?)""",
                (user.username, user.email, user.password, datetime.now())
            )
            user_id = cursor.lastrowid

            # 返回创建的用户
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return UserResponse(
                id=row["id"],
                username=row["username"],
                email=row["email"],
                is_active=bool(row["is_active"]),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )

    def get_user(self, user_id: int) -> Optional[UserResponse]:
        """获取用户"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()

            if not row:
                return None

            return UserResponse(
                id=row["id"],
                username=row["username"],
                email=row["email"],
                is_active=bool(row["is_active"]),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )

    def get_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        """获取用户列表"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users LIMIT ? OFFSET ?", (limit, skip))
            rows = cursor.fetchall()

            return [
                UserResponse(
                    id=row["id"],
                    username=row["username"],
                    email=row["email"],
                    is_active=bool(row["is_active"]),
                    created_at=row["created_at"],
                    updated_at=row["updated_at"]
                )
                for row in rows
            ]

    def update_user(self, user_id: int, user: UserUpdate) -> Optional[UserResponse]:
        """更新用户"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 检查用户是否存在
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            existing = cursor.fetchone()
            if not existing:
                return None

            # 构建更新语句
            updates = []
            params = []

            if user.username is not None:
                # 检查新用户名是否已存在
                cursor.execute(
                    "SELECT id FROM users WHERE username = ? AND id != ?",
                    (user.username, user_id)
                )
                if cursor.fetchone():
                    raise ValueError("用户名已存在")
                updates.append("username = ?")
                params.append(user.username)

            if user.email is not None:
                if not validate_email(user.email):
                    raise ValueError("邮箱格式不正确")
                # 检查新邮箱是否已存在
                cursor.execute(
                    "SELECT id FROM users WHERE email = ? AND id != ?",
                    (user.email, user_id)
                )
                if cursor.fetchone():
                    raise ValueError("邮箱已存在")
                updates.append("email = ?")
                params.append(user.email)

            if not updates:
                return self.get_user(user_id)

            updates.append("updated_at = ?")
            params.append(datetime.now())
            params.append(user_id)

            cursor.execute(
                f"UPDATE users SET {', '.join(updates)} WHERE id = ?",
                params
            )

            return self.get_user(user_id)

    def delete_user(self, user_id: int) -> bool:
        """删除用户"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            return cursor.rowcount > 0

    def authenticate_user(self, username: str, password: str) -> Optional[UserResponse]:
        """验证用户"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE username = ? AND password = ?",
                (username, password)
            )
            row = cursor.fetchone()

            if not row:
                return None

            return UserResponse(
                id=row["id"],
                username=row["username"],
                email=row["email"],
                is_active=bool(row["is_active"]),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
