from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import users, items, orders

app = FastAPI(
    title="My Task API",
    description="一个基于FastAPI的电商API系统",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(items.router, prefix="/api/items", tags=["商品管理"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单管理"])


@app.on_event("startup")
async def startup():
    """应用启动时初始化数据库"""
    init_db()


@app.get("/")
async def root():
    """根路径"""
    return {"message": "Welcome to My Task API"}


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT, DEBUG

    uvicorn.run(
        "app.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=DEBUG
    )
