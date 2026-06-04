import re
from typing import Optional


def validate_email(email: str) -> bool:
    """
    验证邮箱格式

    Args:
        email: 邮箱地址

    Returns:
        bool: 邮箱格式是否有效
    """
    if not email:
        return False

    # 邮箱正则表达式
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """
    验证密码强度

    Args:
        password: 密码

    Returns:
        tuple: (是否有效, 错误信息)
    """
    if not password:
        return False, "密码不能为空"

    if len(password) < 6:
        return False, "密码长度不能少于6位"

    if len(password) > 50:
        return False, "密码长度不能超过50位"

    # 检查是否包含至少一个字母和一个数字
    has_letter = bool(re.search(r'[a-zA-Z]', password))
    has_digit = bool(re.search(r'\d', password))

    if not has_letter or not has_digit:
        return False, "密码必须包含至少一个字母和一个数字"

    return True, None


def validate_username(username: str) -> tuple[bool, Optional[str]]:
    """
    验证用户名格式

    Args:
        username: 用户名

    Returns:
        tuple: (是否有效, 错误信息)
    """
    if not username:
        return False, "用户名不能为空"

    if len(username) < 3:
        return False, "用户名长度不能少于3位"

    if len(username) > 50:
        return False, "用户名长度不能超过50位"

    # 只允许字母、数字、下划线
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "用户名只能包含字母、数字和下划线"

    return True, None


def validate_price(price: float) -> tuple[bool, Optional[str]]:
    """
    验证价格

    Args:
        price: 价格

    Returns:
        tuple: (是否有效, 错误信息)
    """
    if price <= 0:
        return False, "价格必须大于0"

    if price > 999999.99:
        return False, "价格不能超过999999.99"

    return True, None


def validate_stock(stock: int) -> tuple[bool, Optional[str]]:
    """
    验证库存

    Args:
        stock: 库存数量

    Returns:
        tuple: (是否有效, 错误信息)
    """
    if stock < 0:
        return False, "库存不能为负数"

    if stock > 999999:
        return False, "库存不能超过999999"

    return True, None
