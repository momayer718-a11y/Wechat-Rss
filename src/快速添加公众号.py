#!/usr/bin/env python3
"""
快速添加公众号 - 通过文章URL自动提取并添加
"""

import sys
import os
# 添加项目路径（src/ 和根目录）
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

# 切换到根目录（确保能找到 config.yaml 和 data/）
os.chdir(parent_dir)

from core.db import DB
from core.models.feed import Feed
from datetime import datetime
import re
import urllib.parse

def extract_biz_from_url(url):
    """从URL中提取biz参数"""
    # 解析URL参数
    parsed = urllib.parse.urlparse(url)
    params = urllib.parse.parse_qs(parsed.query)
    
    if '__biz' in params:
        return params['__biz'][0]
    
    return None

def add_mp_quick(article_url, mp_name=None):
    """快速添加公众号"""
    print("=" * 60)
    print("  快速添加公众号")
    print("=" * 60)
    print(f"\n文章链接: {article_url}")
    
    # 尝试从URL提取biz
    biz = extract_biz_from_url(article_url)
    
    if not biz:
        print("\n❌ 无法从URL中提取BIZ参数")
        print("   这个URL是短链接，需要完整URL才能提取BIZ")
        print("\n请使用以下方法之一:")
        print("1. 在浏览器中打开文章，复制完整URL（包含__biz参数）")
        print("2. 使用简易添加工具: python3 简易添加公众号.py")
        return False
    
    print(f"✓ 从URL提取到BIZ: {biz}")
    
    # 如果没有提供名称，询问
    if not mp_name:
        mp_name = input("\n请输入公众号名称: ").strip()
        if not mp_name:
            print("❌ 公众号名称不能为空")
            return False
    
    # 生成ID
    faker_id = biz
    mp_id = f"MP_WXS_{biz}"
    
    print(f"\n生成的信息:")
    print(f"  公众号ID: {mp_id}")
    print(f"  公众号名称: {mp_name}")
    print(f"  Faker ID: {faker_id}")
    print("-" * 60)
    
    # 保存到数据库
    session = DB.get_session()
    
    try:
        # 检查是否已存在
        existing = session.query(Feed).filter(Feed.id == mp_id).first()
        
        if existing:
            print(f"⚠ 公众号已存在: {existing.mp_name}")
            return True
        
        # 创建新公众号
        new_mp = Feed(
            id=mp_id,
            mp_name=mp_name,
            mp_cover="",
            mp_intro="",
            faker_id=faker_id,
            status=1,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        session.add(new_mp)
        session.commit()
        
        print("✓ 公众号添加成功！")
        print("\n下一步:")
        print(f"  1. 采集文章: python3 werss.py /caiji {mp_name} 10")
        print(f"  2. 查看列表: python3 werss.py /list")
        
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ 数据库操作失败: {str(e)}")
        return False
    finally:
        session.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 快速添加公众号.py <文章URL> [公众号名称]")
        print("\n示例:")
        print("  python3 快速添加公众号.py 'https://mp.weixin.qq.com/s?__biz=xxx' '公众号名'")
        sys.exit(1)
    
    article_url = sys.argv[1]
    mp_name = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = add_mp_quick(article_url, mp_name)
    sys.exit(0 if success else 1)
