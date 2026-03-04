from fastapi import status
from pydantic import BaseModel
from typing import Generic, TypeVar, Optional

T = TypeVar('T')

class BaseResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[T] = None

def success_response(data=None, message="success"):
    return {
        "code": 0,
        "message": message,
        "data": data
    }

def error_response(code: int, message: str, data=None):
    return {
        "code": code,
        "message": message,
        "data": data
    }
from sqlalchemy import and_,or_
from core.models import Article
import re

def format_search_kw(keyword: str):
    """格式化搜索关键词，防止SQL注入
    
    Args:
        keyword: 搜索关键词
        
    Returns:
        SQLAlchemy查询条件
    """
    # 清理输入，移除特殊字符，防止SQL注入
    keyword = re.sub(r'[%_\\]', '', keyword.strip())
    if not keyword:
        return None
    
    words = keyword.replace("-"," ").replace("|"," ").split(" ")
    # 过滤空字符串
    words = [w.strip() for w in words if w.strip()]
    if not words:
        return None
    
    # 转义特殊字符并构建查询
    rule = or_(*[Article.title.like(f"%{w}%") for w in words])
    return rule