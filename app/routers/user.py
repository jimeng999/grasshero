"""
种草侠 - 用户路由
"""
from fastapi import APIRouter, HTTPException, status, Header
from typing import Optional
from pydantic import BaseModel

from ..services.billing import upgrade_to_pro, get_usage_info, PRO_PRICE

router = APIRouter(prefix="/api/v1", tags=["用户"])

class UpgradeRequest(BaseModel):
    """升级请求"""
    payment_method: str = "mock"  # mock模拟支付


class UpgradeResponse(BaseModel):
    """升级响应"""
    success: bool
    message: str
    is_pro: bool
    expires_at: Optional[str] = None


@router.post("/upgrade", response_model=UpgradeResponse)
async def upgrade_to_pro_version(
    request: UpgradeRequest,
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """升级为Pro版本"""
    user_id = x_user_id or "anonymous"
    
    # 模拟支付流程（实际应该接入支付系统）
    if request.payment_method == "mock":
        upgrade_to_pro(user_id)
        user_info = get_usage_info(user_id)
        
        return UpgradeResponse(
            success=True,
            message=f"恭喜升级成功！Pro版定价 ¥{PRO_PRICE}/月",
            is_pro=True,
            expires_at=user_info.get("pro_expires")
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="不支持的支付方式"
    )


@router.get("/user/info")
async def get_user_info(x_user_id: Optional[str] = Header(None, alias="X-User-ID")):
    """获取用户信息"""
    user_id = x_user_id or "anonymous"
    usage = get_usage_info(user_id)
    
    return {
        "user_id": user_id,
        "is_pro": usage["is_pro"],
        "quota": {
            "used": usage["used_today"],
            "remaining": usage["remaining_free"],
            "limit": usage["limit_free"],
            "reset_at": usage["reset_at"]
        },
        "pro_expires": usage.get("pro_expires")
    }
