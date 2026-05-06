"""
种草侠 - 小红书爆款文案生成器
数据模型定义
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class CopywriteRequest(BaseModel):
    """文案生成请求"""
    product_name: str = Field(..., description="产品名称", min_length=1, max_length=100)
    product_description: str = Field(..., description="产品描述/卖点", min_length=5, max_length=1000)
    content_type: Literal["种草安利", "测评对比", "教程攻略", "开箱体验"] = Field(
        default="种草安利", description="文案类型"
    )
    style: Literal["亲切闺蜜风", "专业测评风", "搞笑吐槽风", "高级质感风"] = Field(
        default="亲切闺蜜风", description="风格选择"
    )
    target_audience: str = Field(..., description="目标人群", min_length=1, max_length=100)


class TitleOption(BaseModel):
    """标题选项"""
    title: str
    selected: bool = False


class CopywriteResponse(BaseModel):
    """文案生成响应"""
    success: bool = True
    titles: List[TitleOption] = Field(default_factory=list, description="备选标题列表")
    content: str = Field(..., description="正文内容（纯文字版）")
    content_with_emoji: str = Field(..., description="emoji增强版内容")
    tags: List[str] = Field(default_factory=list, description="推荐hashtag标签")
    cover_suggestion: str = Field(..., description="封面图建议")
    word_count: int = Field(..., description="正文字数")
    content_type: str = Field(..., description="使用的文案类型")
    style: str = Field(..., description="使用的风格")
    remaining_free: int = Field(default=3, description="剩余免费次数")
    credits_used: int = Field(default=1, description="本次消耗credits")


class UsageResponse(BaseModel):
    """用量查询响应"""
    used_today: int
    remaining_free: int
    limit_free: int
    is_pro: bool = False
    reset_at: str


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = "ok"
    version: str = "1.0.0"
    timestamp: str
    model: str
