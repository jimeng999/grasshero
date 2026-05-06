"""
种草侠 - 计费服务
免费3次/月，Pro ¥39/月无限次
"""
from datetime import datetime, timedelta
from typing import Dict, Tuple
import uuid


# 存储结构
# {
#     "user_id": {
#         "is_pro": bool,
#         "created_at": datetime,
#         "usage": [datetime, ...],  # 使用记录
#         "pro_expires": datetime | None  # Pro到期时间
#     }
# }

FREE_LIMIT = 3  # 免费次数/月
PRO_PRICE = 39  # Pro价格（元/月）

# 简单的内存存储（生产环境应使用Redis/数据库）
user_store: Dict[str, dict] = {}


def get_or_create_user() -> str:
    """获取或创建用户ID"""
    # 简单的设备指纹（实际应该用更可靠的方式）
    user_id = str(uuid.uuid4())
    user_store[user_id] = {
        "is_pro": False,
        "created_at": datetime.now(),
        "usage": [],
        "pro_expires": None
    }
    return user_id


def check_and_use_quota(user_id: str) -> Tuple[bool, int, int]:
    """
    检查并消耗配额
    返回: (是否成功, 剩余次数, 本次消耗)
    """
    if user_id not in user_store:
        get_or_create_user()
    
    user = user_store[user_id]
    
    # Pro用户无限次
    if user["is_pro"] and user.get("pro_expires") and user["pro_expires"] > datetime.now():
        user["usage"].append(datetime.now())
        return True, float("inf"), 1
    
    # 获取本月使用次数
    month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_usage = len([t for t in user["usage"] if t >= month_start])
    
    # 检查免费额度
    if month_usage >= FREE_LIMIT:
        return False, 0, 1
    
    # 消耗配额
    user["usage"].append(datetime.now())
    remaining = FREE_LIMIT - month_usage - 1
    
    return True, remaining, 1


def get_usage_info(user_id: str) -> dict:
    """获取用户使用信息"""
    if user_id not in user_store:
        user_store[user_id] = {
            "is_pro": False,
            "created_at": datetime.now(),
            "usage": [],
            "pro_expires": None
        }
    
    user = user_store[user_id]
    month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_usage = len([t for t in user["usage"] if t >= month_start])
    
    # 计算下月重置日期
    now = datetime.now()
    if now.month == 12:
        reset_date = now.replace(year=now.year + 1, month=1, day=1)
    else:
        reset_date = now.replace(month=now.month + 1, day=1)
    
    is_pro = user["is_pro"] and user.get("pro_expires") and user["pro_expires"] > datetime.now()
    
    return {
        "used_today": month_usage,
        "remaining_free": 0 if is_pro else max(0, FREE_LIMIT - month_usage),
        "limit_free": FREE_LIMIT,
        "is_pro": is_pro,
        "reset_at": reset_date.strftime("%Y-%m-%d"),
        "pro_expires": user.get("pro_expires", "").strftime("%Y-%m-%d") if user.get("pro_expires") else None
    }


def upgrade_to_pro(user_id: str) -> bool:
    """升级为Pro用户"""
    if user_id not in user_store:
        get_or_create_user()
    
    user = user_store[user_id]
    user["is_pro"] = True
    
    # 延长一个月
    now = datetime.now()
    if user.get("pro_expires") and user["pro_expires"] > now:
        user["pro_expires"] = user["pro_expires"] + timedelta(days=30)
    else:
        user["pro_expires"] = now + timedelta(days=30)
    
    return True


def reset_monthly_usage():
    """重置月度使用记录（实际应该用定时任务）"""
    for user_id in user_store:
        user_store[user_id]["usage"] = []
