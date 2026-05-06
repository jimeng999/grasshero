"""
种草侠 - 小红书爆款文案生成器
FastAPI 主应用
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .routers import copywrite, user

# 创建FastAPI应用
app = FastAPI(
    title="种草侠 - 小红书爆款文案生成器",
    description="""
## 种草侠 🔥

输入产品信息，5秒生成小红书爆款种草文案！

### 核心功能

1. **智能文案生成** - 根据产品信息自动生成小红书风格文案
2. **4种文案类型** - 种草安利/测评对比/教程攻略/开箱体验
3. **4种风格选择** - 亲切闺蜜风/专业测评风/搞笑吐槽风/高级质感风
4. **小红书元素** - 自动添加emoji、分段、钩子句式、hashtag
5. **附加功能** - 标题备选/封面建议/发布时间/一键复制

### 计费

- **免费版**：每月3次生成
- **Pro版**：¥39/月，无限次生成
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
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
app.include_router(copywrite.router)
app.include_router(user.router)

# 静态文件服务
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root():
    """首页"""
    return {
        "name": "种草侠",
        "version": "1.0.0",
        "tagline": "输入产品信息，5秒生成小红书爆款种草文案",
        "docs": "/docs",
        "static": "/static/index.html"
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "ok", "service": "GrassHero"}
