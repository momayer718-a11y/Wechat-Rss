"""API速率限制中间件"""
from fastapi import Request, HTTPException, status
from collections import defaultdict
from datetime import datetime, timedelta
import asyncio
from typing import Dict, Tuple

class RateLimiter:
    """简单的内存速率限制器"""
    
    def __init__(self):
        # 存储格式: {ip: [(timestamp, count)]}
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = asyncio.Lock()
    
    async def check_rate_limit(
        self, 
        request: Request, 
        max_requests: int = 100, 
        window_seconds: int = 60
    ) -> bool:
        """检查是否超过速率限制
        
        Args:
            request: FastAPI请求对象
            max_requests: 时间窗口内最大请求数
            window_seconds: 时间窗口（秒）
            
        Returns:
            是否允许请求
            
        Raises:
            HTTPException: 超过速率限制时抛出429错误
        """
        client_ip = request.client.host
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        
        async with self.lock:
            # 清理过期记录
            self.requests[client_ip] = [
                ts for ts in self.requests[client_ip] 
                if ts > window_start
            ]
            
            # 检查是否超限
            if len(self.requests[client_ip]) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"速率限制: 每{window_seconds}秒最多{max_requests}个请求"
                )
            
            # 记录本次请求
            self.requests[client_ip].append(now)
            return True
    
    async def cleanup_old_records(self, max_age_hours: int = 1):
        """定期清理旧记录"""
        cutoff = datetime.now() - timedelta(hours=max_age_hours)
        async with self.lock:
            for ip in list(self.requests.keys()):
                self.requests[ip] = [
                    ts for ts in self.requests[ip] 
                    if ts > cutoff
                ]
                if not self.requests[ip]:
                    del self.requests[ip]

# 全局速率限制器实例
rate_limiter = RateLimiter()
