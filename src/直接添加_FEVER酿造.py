#!/usr/bin/env python3
"""
直接添加 FEVER酿造 公众号
需要先从浏览器获取完整URL中的BIZ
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

def add_fever():
    """添加FEVER酿造公众号"""
    print("=" * 60)
    print("  添加公众号: FEVER酿造")
    print("=" * 60)
    
    print("\n请在浏览器中打开以下链接:")
    print("https://mp.weixin.qq.com/s/8tWoDuBCpIsQW1_s49Apjg")
    print("\n等页面加载完成后，复制地址栏的完整URL")
    print("完整URL应该包含 __biz= 参数")
    print()
    
    full_url = input("请粘贴完整URL: ").strip()
    
    if not full_url:
        print("❌ URL不能为空")
        return False
    
    # 从URL提取BIZ
    import re
    biz_match = re.search(r'__biz=([^&]+)', full_url)
    
    if not biz_match:
        print("❌ 无法从URL中提取BIZ参数")
        print("   请确保URL包含 __biz= 参数")
        return False
    
    biz = biz_match.group(1)
    mp_name = "FEVER酿造"
    
    print(f"\n✓ 提取到BIZ: {biz}")
    print(f"  公众号名称: {mp_name}")
    
    # 生成ID
    faker_id = biz
    mp_id = f"MP_WXS_{biz}"
    
    print(f"  公众号ID: {mp_id}")
    print("-" * 60)
    
    # 确认
    confirm = input("\n确认添加？(y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消")
        return False
    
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
        
        print("\n✓ 公众号添加成功！")
        print("\n下一步:")
        print(f"  1. 采集文章: python3 werss.py /caiji FEVER酿造 10")
        print(f"  2. 查看列表: python3 werss.py /list")
        
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ 数据库操作失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

if __name__ == "__main__":
    add_fever()
