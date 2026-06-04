from typing import List
from fastapi import APIRouter, HTTPException, status, Query

from app.models import OrderCreate, OrderResponse, OrderStatusUpdate, PaginatedResponse
from app.services.order_service import OrderService

router = APIRouter()
order_service = OrderService()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(order: OrderCreate, user_id: int = Query(..., description="用户ID")):
    """创建新订单"""
    try:
        return order_service.create_order(order, user_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=PaginatedResponse)
async def get_orders(
    user_id: int = Query(..., description="用户ID"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """获取用户订单列表（分页）"""
    return order_service.get_orders_by_user(user_id, page=page, page_size=page_size)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int):
    """获取指定订单"""
    order = order_service.get_order(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    return order


@router.put("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(order_id: int, status_update: OrderStatusUpdate):
    """更新订单状态"""
    try:
        updated_order = order_service.update_order_status(order_id, status_update.status)
        if not updated_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="订单不存在"
            )
        return updated_order
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(order_id: int):
    """取消订单"""
    try:
        cancelled_order = order_service.cancel_order(order_id)
        if not cancelled_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="订单不存在"
            )
        return cancelled_order
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/status/{status}", response_model=List[OrderResponse])
async def get_orders_by_status(
    status: str,
    user_id: int = Query(..., description="用户ID"),
    skip: int = 0,
    limit: int = 100
):
    """按状态获取用户订单"""
    return order_service.get_orders_by_status(user_id, status, skip=skip, limit=limit)
