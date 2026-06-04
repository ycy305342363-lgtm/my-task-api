import uuid
from datetime import datetime
from typing import Optional


def format_datetime(dt: Optional[datetime], format_str: str = "%Y-%m-%d %H:%M:%S") -> Optional[str]:
    """
    格式化日期时间

    Args:
        dt: 日期时间对象
        format_str: 格式化字符串

    Returns:
        str: 格式化后的字符串
    """
    if dt is None:
        return None
    return dt.strftime(format_str)


def generate_id() -> str:
    """
    生成唯一ID

    Returns:
        str: UUID字符串
    """
    return str(uuid.uuid4())


def calculate_pagination(total: int, page: int, page_size: int) -> dict:
    """
    计算分页信息

    Args:
        total: 总记录数
        page: 当前页码
        page_size: 每页数量

    Returns:
        dict: 分页信息
    """
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1
    has_next = page < total_pages
    has_prev = page > 1

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": has_next,
        "has_prev": has_prev
    }


def sanitize_string(value: Optional[str]) -> Optional[str]:
    """
    清理字符串（去除首尾空白）

    Args:
        value: 输入字符串

    Returns:
        str: 清理后的字符串
    """
    if value is None:
        return None
    return value.strip()


def truncate_string(value: str, max_length: int = 100) -> str:
    """
    截断字符串

    Args:
        value: 输入字符串
        max_length: 最大长度

    Returns:
        str: 截断后的字符串
    """
    if len(value) <= max_length:
        return value
    return value[:max_length - 3] + "..."
