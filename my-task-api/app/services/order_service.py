import math
from datetime import datetime
from typing import Optional, List

from app.database import get_db
from app.models import (
    OrderCreate, OrderResponse, OrderItemResponse,
    PaginatedResponse
)


class OrderService:
    """订单服务类"""

    def create_order(self, order: OrderCreate, user_id: int) -> OrderResponse:
        """创建订单"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 检查用户是否存在
            cursor.execute("SELECT id FROM users WHERE id = ?", (user_id,))
            if not cursor.fetchone():
                raise ValueError("用户不存在")

            # 验证所有商品并计算总价
            total_amount = 0
            order_items_data = []

            for item_order in order.items:
                # 检查商品是否存在
                cursor.execute(
                    "SELECT id, price, stock FROM items WHERE id = ? AND is_active = 1",
                    (item_order.item_id,)
                )
                item = cursor.fetchone()
                if not item:
                    raise ValueError(f"商品 {item_order.item_id} 不存在或已下架")

                # 检查库存是否足够
                if item["stock"] < item_order.quantity:
                    raise ValueError(f"商品 {item_order.item_id} 库存不足")

                # 计算小计
                subtotal = item["price"] * item_order.quantity
                total_amount += subtotal

                order_items_data.append({
                    "item_id": item_order.item_id,
                    "quantity": item_order.quantity,
                    "price": item["price"]
                })

            # 创建订单
            cursor.execute(
                """INSERT INTO orders (user_id, total_amount, status, created_at)
                   VALUES (?, ?, 'pending', ?)""",
                (user_id, total_amount, datetime.now())
            )
            order_id = cursor.lastrowid

            # 创建订单商品记录
            for item_data in order_items_data:
                cursor.execute(
                    """INSERT INTO order_items (order_id, item_id, quantity, price)
                       VALUES (?, ?, ?, ?)""",
                    (order_id, item_data["item_id"], item_data["quantity"], item_data["price"])
                )

                # 扣减库存
                cursor.execute(
                    "UPDATE items SET stock = stock - ? WHERE id = ?",
                    (item_data["quantity"], item_data["item_id"])
                )

            # 返回创建的订单
            return self._build_order_response(conn, order_id)

    def get_order(self, order_id: int) -> Optional[OrderResponse]:
        """获取订单"""
        with get_db() as conn:
            return self._build_order_response(conn, order_id)

    def get_orders_by_user(
        self, user_id: int, page: int = 1, page_size: int = 10
    ) -> PaginatedResponse:
        """获取用户订单列表（分页）"""
        with get_db() as conn:
            cursor = conn.cursor()

            # 获取总数
            cursor.execute(
                "SELECT COUNT(*) FROM orders WHERE user_id = ?",
                (user_id,)
            )
            total = cursor.fetchone()[0]

            # 计算分页
            total_pages = math.ceil(total / page_size) if total > 0 else 1
            offset = (page - 1) * page_size

            # 查询订单
            cursor.execute(
                """SELECT id FROM orders
                   WHERE user_id = ?
                   ORDER BY created_at DESC
                   LIMIT ? OFFSET ?""",
                (user_id, page_size, offset)
            )
            order_rows = cursor.fetchall()

            orders = []
            for row in order_rows:
                order = self._build_order_response(conn, row["id"])
                if order:
                    orders.append(order)

            return PaginatedResponse(
                items=orders,
                total=total,
                page=page,
                page_size=page_size,
                total_pages=total_pages
            )

    def update_order_status(self, order_id: int, new_status: str) -> Optional[OrderResponse]:
        """更新订单状态"""
        valid_statuses = ["pending", "paid", "shipped", "delivered", "cancelled"]
        if new_status not in valid_statuses:
            raise ValueError(f"无效的订单状态，有效状态：{', '.join(valid_statuses)}")

        with get_db() as conn:
            cursor = conn.cursor()

            # 检查订单是否存在
            cursor.execute("SELECT status FROM orders WHERE id = ?", (order_id,))
            existing = cursor.fetchone()
            if not existing:
                return None

            current_status = existing["status"]

            # 验证状态转换是否合法
            valid_transitions = {
                "pending": ["paid", "cancelled"],
                "paid": ["shipped", "cancelled"],
                "shipped": ["delivered"],
                "delivered": [],
                "cancelled": []
            }

            if new_status not in valid_transitions.get(current_status, []):
                raise ValueError(f"不能从 {current_status} 转换到 {new_status}")

            # 更新状态
            cursor.execute(
                "UPDATE orders SET status = ?, updated_at = ? WHERE id = ?",
                (new_status, datetime.now(), order_id)
            )

            # 如果取消订单，恢复库存
            if new_status == "cancelled":
                self._restore_stock(conn, order_id)

            return self._build_order_response(conn, order_id)

    def cancel_order(self, order_id: int) -> Optional[OrderResponse]:
        """取消订单"""
        return self.update_order_status(order_id, "cancelled")

    def get_orders_by_status(
        self, user_id: int, status: str, skip: int = 0, limit: int = 100
    ) -> List[OrderResponse]:
        """按状态获取用户订单"""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT id FROM orders
                   WHERE user_id = ? AND status = ?
                   ORDER BY created_at DESC
                   LIMIT ? OFFSET ?""",
                (user_id, status, limit, skip)
            )
            order_rows = cursor.fetchall()

            orders = []
            for row in order_rows:
                order = self._build_order_response(conn, row["id"])
                if order:
                    orders.append(order)

            return orders

    def _build_order_response(self, conn, order_id: int) -> Optional[OrderResponse]:
        """构建订单响应对象"""
        cursor = conn.cursor()

        # 查询订单基本信息
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        order_row = cursor.fetchone()
        if not order_row:
            return None

        # 查询订单商品
        cursor.execute(
            """SELECT oi.*, i.name as item_name
               FROM order_items oi
               JOIN items i ON oi.item_id = i.id
               WHERE oi.order_id = ?""",
            (order_id,)
        )
        item_rows = cursor.fetchall()

        order_items = [
            OrderItemResponse(
                id=row["id"],
                order_id=row["order_id"],
                item_id=row["item_id"],
                quantity=row["quantity"],
                price=row["price"]
            )
            for row in item_rows
        ]

        return OrderResponse(
            id=order_row["id"],
            user_id=order_row["user_id"],
            total_amount=order_row["total_amount"],
            status=order_row["status"],
            items=order_items,
            created_at=order_row["created_at"],
            updated_at=order_row["updated_at"]
        )

    def _restore_stock(self, conn, order_id: int):
        """恢复订单商品库存"""
        cursor = conn.cursor()

        # 查询订单商品
        cursor.execute(
            "SELECT item_id, quantity FROM order_items WHERE order_id = ?",
            (order_id,)
        )
        items = cursor.fetchall()

        # 恢复库存
        for item in items:
            cursor.execute(
                "UPDATE items SET stock = stock + ? WHERE id = ?",
                (item["quantity"], item["item_id"])
            )
