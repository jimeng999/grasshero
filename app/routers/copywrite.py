"""
种草侠 - 文案生成路由
"""
import os
import json
import httpx
from fastapi import APIRouter, HTTPException, status, Header
from typing import Optional
from datetime import datetime

from ..models.schemas import CopywriteRequest, CopywriteResponse, TitleOption, HealthResponse
from ..services.generator import SYSTEM_PROMPT, build_prompt, parse_ai_response
from ..services.billing import check_and_use_quota, get_usage_info

router = APIRouter(prefix="/api/v1", tags=["文案生成"])

# 默认使用DeepSeek作为兜底
DEFAULT_MODEL = os.getenv("AI_MODEL", "deepseek-chat")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")


async def call_ai(prompt: str) -> str:
    """调用AI生成文案"""
    # 首先尝试OpenAI兼容接口
    api_key = OPENAI_API_KEY or DEEPSEEK_API_KEY
    base_url = OPENAI_BASE_URL if OPENAI_API_KEY else "https://api.deepseek.com/v1"
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI服务未配置，请设置 OPENAI_API_KEY 或 DEEPSEEK_API_KEY"
        )
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": DEFAULT_MODEL,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.85,
                    "max_tokens": 2500
                }
            )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"AI服务调用失败: {response.text}"
                )
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
            
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="AI服务响应超时，请重试"
            )


@router.post("/copywrite", response_model=CopywriteResponse)
async def generate_copywrite(
    request: CopywriteRequest,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """生成小红书文案"""
    # 用户ID处理
    user_id = x_user_id or "anonymous"
    
    # 检查配额
    success, remaining, used = check_and_use_quota(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "quota_exceeded",
                "message": "免费次数已用完",
                "remaining": 0,
                "upgrade_url": "/pro"
            }
        )
    
    # 构建Prompt
    prompt = build_prompt(
        product_name=request.product_name,
        product_description=request.product_description,
        content_type=request.content_type,
        style=request.style,
        target_audience=request.target_audience
    )
    
    # 调用AI生成
    try:
        ai_response = await call_ai(prompt)
        result = parse_ai_response(ai_response)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成失败: {str(e)}"
        )
    
    # 解析结果
    titles = [
        TitleOption(title=t, selected=(i == 0))
        for i, t in enumerate(result.get("titles", ["默认标题"]))
    ]
    
    return CopywriteResponse(
        success=True,
        titles=titles,
        content=result.get("content", ""),
        content_with_emoji=result.get("content_with_emoji", result.get("content", "")),
        tags=result.get("tags", []),
        cover_suggestion=result.get("cover_text", "种草好物"),
        word_count=len(result.get("content", "")),
        content_type=request.content_type,
        style=request.style,
        remaining_free=remaining,
        credits_used=used
    )


@router.get("/templates")
async def get_templates():
    """获取文案模板列表"""
    from ..services.generator import CONTENT_TYPES, STYLES
    
    templates = []
    for content_type, desc in CONTENT_TYPES.items():
        for style in STYLES.keys():
            templates.append({
                "content_type": content_type,
                "style": style,
                "description": f"{content_type} + {style}"
            })
    
    return {"templates": templates, "total": len(templates)}


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    return HealthResponse(
        status="ok",
        version="1.0.0",
        timestamp=datetime.now().isoformat(),
        model=DEFAULT_MODEL
    )


@router.get("/usage")
async def get_usage(x_user_id: Optional[str] = Header(None, alias="X-User-ID")):
    """获取使用量"""
    user_id = x_user_id or "anonymous"
    return get_usage_info(user_id)
