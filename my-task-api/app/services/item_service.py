import math
from datetime import datetime
from typing import Optional, List

from app.database import get_db
from app.models import ItemCreate, ItemUpdate, ItemResponse, ItemSearch, PaginatedResponse


class ItemService:
    """商品服务类"""

    def create_item(self, item: ItemCreate, owner_id: int) -> ItemResponse:
        """创建商品"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 检查所有者是否存在
            cursor.execute("SELECT id FROM users WHERE id = ?", (owner_id,))
            if not cursor.fetchone():
                raise ValueError("用户不存在")

            # 创建商品
            cursor.execute(
                """INSERT INTO items (name, description, price, stock, owner_id, is_active, created_at)
                   VALUES (?, ?, ?, ?, ?, 1, ?)""",
                (item.name, item.description, item.price, item.stock, owner_id, datetime.now())
            )
            item_id = cursor.lastrowid

            # 返回创建的商品
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            row = cursor.fetchone()
            return ItemResponse(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                price=row["price"],
                stock=row["stock"],
                owner_id=row["owner_id"],
                is_active=bool(row["is_active"]),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )

    def get_item(self, item_id: int) -> Optional[ItemResponse]:
        """获取商品"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            row = cursor.fetchone()

            if not row:
                return None

            return ItemResponse(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                price=row["price"],
                stock=row["stock"],
                owner_id=row["owner_id"],
                is_active=bool(row["is_active"]),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )

    def search_items(self, search: ItemSearch) -> PaginatedResponse:
        """搜索商品（支持分页、筛选、排序）"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 构建查询条件
            conditions = []
            params = []

            if search.keyword:
                conditions.append("(name LIKE ? OR description LIKE ?)")
                params.extend([f"%{search.keyword}%", f"%{search.keyword}%"])

            if search.min_price is not None:
                conditions.append("price >= ?")
                params.append(search.min_price)

            if search.max_price is not None:
                conditions.append("price <= ?")
                params.append(search.max_price)

            where_clause = " AND ".join(conditions) if conditions else "1=1"

            # 获取总数
            cursor.execute(f"SELECT COUNT(*) FROM items WHERE {where_clause}", params)
            total = cursor.fetchone()[0]

            # 计算分页
            total_pages = math.ceil(total / search.page_size) if total > 0 else 1
            offset = (search.page - 1) * search.page_size

            # 构建排序
            valid_sort_fields = ["created_at", "price", "name", "stock"]
            sort_by = search.sort_by if search.sort_by in valid_sort_fields else "created_at"
            sort_order = "ASC" if search.sort_order.lower() == "asc" else "DESC"

            # 执行查询
            cursor.execute(
                f"""SELECT * FROM items
                    WHERE {where_clause}
                    ORDER BY {sort_by} {sort_order}
                    LIMIT ? OFFSET ?""",
                params + [search.page_size, offset]
            )
            rows = cursor.fetchall()

            items = [
                ItemResponse(
                    id=row["id"],
                    name=row["name"],
                    description=row["description"],
                    price=row["price"],
                    stock=row["stock"],
                    owner_id=row["owner_id"],
                    is_active=bool(row["is_active"]),
                    created_at=row["created_at"],
                    updated_at=row["updated_at"]
                )
                for row in rows
            ]

            return PaginatedResponse(
                items=items,
                total=total,
                page=search.page,
                page_size=search.page_size,
                total_pages=total_pages
            )

    def update_item(self, item_id: int, item: ItemUpdate) -> Optional[ItemResponse]:
        """更新商品"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 检查商品是否存在
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            existing = cursor.fetchone()
            if not existing:
                return None

            # 构建更新语句
            updates = []
            params = []

            if item.name is not None:
                updates.append("name = ?")
                params.append(item.name)

            if item.description is not None:
                updates.append("description = ?")
                params.append(item.description)

            if item.price is not None:
                updates.append("price = ?")
                params.append(item.price)

            if item.stock is not None:
                updates.append("stock = ?")
                params.append(item.stock)

            if not updates:
                return self.get_item(item_id)

            updates.append("updated_at = ?")
            params.append(datetime.now())
            params.append(item_id)

            cursor.execute(
                f"UPDATE items SET {', '.join(updates)} WHERE id = ?",
                params
            )

            return self.get_item(item_id)

    def delete_item(self, item_id: int) -> bool:
        """删除商品"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
            return cursor.rowcount > 0

    def get_items_by_owner(self, owner_id: int, skip: int = 0, limit: int = 100) -> List[ItemResponse]:
        """获取用户的商品列表"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM items WHERE owner_id = ? LIMIT ? OFFSET ?",
                (owner_id, limit, skip)
            )
            rows = cursor.fetchall()

            return [
                ItemResponse(
                    id=row["id"],
                    name=row["name"],
                    description=row["description"],
                    price=row["price"],
                    stock=row["stock"],
                    owner_id=row["owner_id"],
                    is_active=bool(row["is_active"]),
                    created_at=row["created_at"],
                    updated_at=row["updated_at"]
                )
                for row in rows
            ]

    def update_stock(self, item_id: int, quantity: int) -> bool:
        """更新商品库存"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 检查库存是否足够
            cursor.execute("SELECT stock FROM items WHERE id = ?", (item_id,))
            row = cursor.fetchone()
            if not row:
                return False

            if row["stock"] < quantity:
                return False

            # 更新库存
            cursor.execute(
                "UPDATE items SET stock = stock - ?, updated_at = ? WHERE id = ?",
                (quantity, datetime.now(), item_id)
            )

            return True
