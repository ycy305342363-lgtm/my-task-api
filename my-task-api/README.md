# My Task API

一个基于FastAPI的电商API系统，提供用户管理、商品管理和订单管理功能。

## 功能特性

- 用户管理：注册、登录、查询
- 商品管理：CRUD操作、搜索、分页
- 订单管理：创建、查询、状态更新
- 数据验证和错误处理
- 单元测试

## 项目结构

```
my-task-api/
├── README.md
├── requirements.txt
├── config.py
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI入口
│   ├── models.py         # 数据模型
│   ├── database.py       # 数据库连接
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py      # 用户接口
│   │   ├── items.py      # 物品接口
│   │   └── orders.py     # 订单接口
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user_service.py
│   │   ├── item_service.py
│   │   └── order_service.py
│   └── utils/
│       ├── __init__.py
│       ├── validators.py # 数据验证
│       └── helpers.py    # 工具函数
└── tests/
    ├── __init__.py
    ├── test_users.py
    ├── test_items.py
    └── test_orders.py
```

## 安装和运行

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 运行服务：
```bash
python -m app.main
```

3. 访问API文档：
```
http://localhost:8000/docs
```

## 测试

运行单元测试：
```bash
python -m pytest tests/
```

## 技术栈

- Python 3.10+
- FastAPI
- SQLite
- Pydantic
- pytest
