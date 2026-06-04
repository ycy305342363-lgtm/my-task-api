from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


# ==================== 用户模型 ====================

class UserBase(BaseModel):
    """用户基础模型"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱地址")


class UserCreate(UserBase):
    """创建用户请求模型"""
    password: str = Field(..., min_length=6, description="密码")


class UserUpdate(BaseModel):
    """更新用户请求模型"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None


class UserResponse(UserBase):
    """用户响应模型"""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """用户登录请求模型"""
    username: str
    password: str


# ==================== 商品模型 ====================

class ItemBase(BaseModel):
    """商品基础模型"""
    name: str = Field(..., min_length=1, max_length=100, description="商品名称")
    description: Optional[str] = Field(None, max_length=500, description="商品描述")
    price: float = Field(..., gt=0, description="商品价格")
    stock: int = Field(..., ge=0, description="库存数量")


class ItemCreate(ItemBase):
    """创建商品请求模型"""
    pass


class ItemUpdate(BaseModel):
    """更新商品请求模型"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)


class ItemResponse(ItemBase):
    """商品响应模型"""
    id: int
    owner_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ItemSearch(BaseModel):
    """商品搜索请求模型"""
    keyword: Optional[str] = Field(None, description="搜索关键词")
    min_price: Optional[float] = Field(None, ge=0, description="最低价格")
    max_price: Optional[float] = Field(None, ge=0, description="最高价格")
    sort_by: Optional[str] = Field("created_at", description="排序字段")
    sort_order: Optional[str] = Field("desc", description="排序方式")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(10, ge=1, le=100, description="每页数量")


# ==================== 订单模型 ====================

class OrderItemBase(BaseModel):
    """订单商品基础模型"""
    item_id: int = Field(..., description="商品ID")
    quantity: int = Field(..., ge=1, description="购买数量")


class OrderItemCreate(OrderItemBase):
    """创建订单商品请求模型"""
    pass


class OrderItemResponse(OrderItemBase):
    """订单商品响应模型"""
    id: int
    order_id: int
    price: float

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    """订单基础模型"""
    items: List[OrderItemCreate] = Field(..., min_length=1, description="订单商品列表")


class OrderCreate(OrderBase):
    """创建订单请求模型"""
    pass


class OrderResponse(BaseModel):
    """订单响应模型"""
    id: int
    user_id: int
    total_amount: float
    status: str
    items: List[OrderItemResponse]
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    """更新订单状态请求模型"""
    status: str = Field(..., description="订单状态")


class PaginatedResponse(BaseModel):
    """分页响应模型"""
    items: List
    total: int
    page: int
    page_size: int
    total_pages: int
