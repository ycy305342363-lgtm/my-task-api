from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Query

from app.models import ItemCreate, ItemUpdate, ItemResponse, ItemSearch, PaginatedResponse
from app.services.item_service import ItemService

router = APIRouter()
item_service = ItemService()


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemCreate, owner_id: int = Query(..., description="所有者用户ID")):
    """创建新商品"""
    try:
        return item_service.create_item(item, owner_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=PaginatedResponse)
async def search_items(
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    min_price: Optional[float] = Query(None, ge=0, description="最低价格"),
    max_price: Optional[float] = Query(None, ge=0, description="最高价格"),
    sort_by: str = Query("created_at", description="排序字段"),
    sort_order: str = Query("desc", description="排序方式"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """搜索商品（支持分页、筛选、排序）"""
    search_params = ItemSearch(
        keyword=keyword,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size
    )
    return item_service.search_items(search_params)


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int):
    """获取指定商品"""
    item = item_service.get_item(item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    return item


@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, item: ItemUpdate):
    """更新商品信息"""
    try:
        updated_item = item_service.update_item(item_id, item)
        if not updated_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="商品不存在"
            )
        return updated_item
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int):
    """删除商品"""
    if not item_service.delete_item(item_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    return None


@router.get("/owner/{owner_id}", response_model=List[ItemResponse])
async def get_items_by_owner(owner_id: int, skip: int = 0, limit: int = 100):
    """获取指定用户的商品列表"""
    return item_service.get_items_by_owner(owner_id, skip=skip, limit=limit)
