#!/usr/bin/env python3
"""
稳定采集脚本 - 增加重试和错误处理
"""

import sys
import os
import time
from typing import Tuple, Optional

# 添加项目路径（src/ 和根目录）
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

# 切换到根目录（确保能找到 config.yaml 和 data/）
os.chdir(parent_dir)

from core.db import DB
from core.models import Article, Feed
from core.wx import WxGather
from jobs.article import UpdateArticle
from datetime import datetime

# Constants
SECONDS_PER_HOUR = 3600
MAX_RETRIES = 3
RETRY_WAIT_TIME = 5
MAX_PAGES = 3
TITLE_TRUNCATE_LENGTH = 40
ERROR_MSG_TRUNCATE_LENGTH = 100
SEPARATOR_WIDTH = 70
FEED_WAIT_TIME = 3

def check_auth() -> bool:
    """检查授权状态
    
    Returns:
        bool: 授权是否有效
    """
    from driver.token import wx_cfg
    
    try:
        expiry_data = wx_cfg.get("expiry", {})
        if not expiry_data or not isinstance(expiry_data, dict):
            print("✗ 未找到授权信息")
            return False
            
        expiry_time_str = expiry_data.get('expiry_time', '')
        expiry_timestamp = expiry_data.get('expiry_timestamp', 0)
        
        if not expiry_time_str or not expiry_timestamp:
            print("✗ 未找到授权信息")
            return False
        
        current_time = time.time()
        actual_remaining = expiry_timestamp - current_time
        
        if actual_remaining > 0:
            remaining_hours = actual_remaining / SECONDS_PER_HOUR
            print(f"✓ 授权有效，剩余 {remaining_hours:.1f} 小时")
            print(f"  过期时间: {expiry_time_str}")
            return True
        else:
            print(f"✗ 授权已过期")
            print(f"  过期时间: {expiry_time_str}")
            print(f"  当前时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(current_time))}")
            return False
            
    except Exception as e:
        print(f"✗ 检查授权失败: {str(e)}")
        return False

def _print_auth_instructions() -> None:
    """打印授权说明"""
    print("\n请先重新授权:")
    print("1. 运行: python3 werss.py /start")
    print("2. 访问: http://localhost:8001")
    print("3. 扫码授权")


def _is_auth_error(error_msg: str) -> bool:
    """判断是否为授权错误
    
    Args:
        error_msg: 错误消息
        
    Returns:
        bool: 是否为授权错误
    """
    return "授权" in error_msg or "expired" in error_msg.lower()


def _fetch_feed_articles(feed: Feed, max_pages: int = MAX_PAGES) -> Tuple[bool, int]:
    """采集单个公众号的文章
    
    Args:
        feed: 公众号对象
        max_pages: 最大采集页数
        
    Returns:
        Tuple[bool, int]: (是否成功, 文章数量)
    """
    wx = WxGather().Model()
    
    wx.get_Articles(
        feed.faker_id,
        Mps_id=feed.id,
        Mps_title=feed.mp_name,
        CallBack=UpdateArticle,
        start_page=0,
        MaxPage=max_pages
    )
    
    articles = wx.articles
    article_count = len(articles)
    
    if article_count > 0:
        print(f"  ✓ 成功采集 {article_count} 篇文章")
        for j, art in enumerate(articles[:3], 1):
            title = art.get('title', 'N/A')[:TITLE_TRUNCATE_LENGTH]
            print(f"    {j}. {title}...")
        if article_count > 3:
            print(f"    ... 还有 {article_count - 3} 篇")
        return True, article_count
    else:
        print(f"  ⚠ 未采集到文章")
        return False, 0


def _fetch_with_retry(feed: Feed, max_retries: int, wait_time: int) -> Tuple[bool, int]:
    """带重试机制的采集
    
    Args:
        feed: 公众号对象
        max_retries: 最大重试次数
        wait_time: 重试等待时间（秒）
        
    Returns:
        Tuple[bool, int]: (是否成功, 文章数量)
    """
    retry = 0
    
    while retry < max_retries:
        try:
            if retry > 0:
                print(f"  重试 {retry}/{max_retries}...")
                time.sleep(wait_time)
            
            success, count = _fetch_feed_articles(feed)
            if success:
                return True, count
            
            retry += 1
            
        except Exception as e:
            error_msg = str(e)
            print(f"  ✗ 采集失败: {error_msg[:ERROR_MSG_TRUNCATE_LENGTH]}")
            
            # 检查是否是授权问题
            if _is_auth_error(error_msg):
                print(f"  ✗ 授权问题，停止采集")
                print(f"  请重新授权后再试")
                raise  # 重新抛出以停止整个采集流程
            
            retry += 1
            if retry < max_retries:
                print(f"  等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
    
    return False, 0


def _print_summary(total_feeds: int, success_count: int, fail_count: int, total_articles: int) -> None:
    """打印采集总结
    
    Args:
        total_feeds: 公众号总数
        success_count: 成功数量
        fail_count: 失败数量
        total_articles: 文章总数
    """
    print("=" * SEPARATOR_WIDTH)
    print("  采集完成")
    print("=" * SEPARATOR_WIDTH)
    print(f"\n统计:")
    print(f"  公众号总数: {total_feeds}")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"  文章总数: {total_articles}")
    
    if fail_count > 0:
        print(f"\n建议:")
        print(f"  1. 检查网络连接")
        print(f"  2. 检查授权是否有效")
        print(f"  3. 稍后再试")
def stable_fetch(max_retries: int = MAX_RETRIES, wait_time: int = RETRY_WAIT_TIME) -> None:
    """稳定采集，带重试机制
    
    Args:
        max_retries: 最大重试次数
        wait_time: 重试等待时间（秒）
    """
    print("=" * SEPARATOR_WIDTH)
    print("  稳定采集模式")
    print("=" * SEPARATOR_WIDTH)
    
    # 检查授权
    if not check_auth():
        _print_auth_instructions()
        return
    
    print()
    
    session = DB.get_session()
    
    try:
        feeds = session.query(Feed).all()
        
        if not feeds:
            print("✗ 没有找到任何公众号")
            return
        
        print(f"找到 {len(feeds)} 个公众号\n")
        
        success_count = 0
        fail_count = 0
        total_articles = 0
        
        for i, feed in enumerate(feeds, 1):
            print(f"[{i}/{len(feeds)}] {feed.mp_name}")
            print("-" * SEPARATOR_WIDTH)
            
            try:
                success, article_count = _fetch_with_retry(feed, max_retries, wait_time)
                
                if success:
                    success_count += 1
                    total_articles += article_count
                else:
                    print(f"  ✗ 采集失败（已重试 {max_retries} 次）")
                    fail_count += 1
                    
            except Exception:
                # 授权错误，停止整个采集流程
                return
            
            # 等待一下再采集下一个
            if i < len(feeds):
                time.sleep(FEED_WAIT_TIME)
            
            print()
        
        # 总结
        _print_summary(len(feeds), success_count, fail_count, total_articles)
        
    except Exception as e:
        print(f"✗ 采集失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    stable_fetch()
