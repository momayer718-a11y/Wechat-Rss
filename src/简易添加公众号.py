#!/usr/bin/env python3
"""
简易添加公众号 - 手动输入BIZ
避免浏览器超时问题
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
import base64

def add_mp_by_biz():
    """通过BIZ手动添加公众号"""
    print("=" * 60)
    print("  简易添加公众号（手动输入BIZ）")
    print("=" * 60)
    print("\n如何获取BIZ:")
    print("1. 在浏览器中打开公众号文章")
    print("2. 查看完整URL，找到 __biz= 后面的值")
    print("3. 例如: __biz=MzU3NzQ2MDEwNQ==")
    print("4. 复制 MzU3NzQ2MDEwNQ== 这部分")
    print()
    
    # 输入BIZ
    biz = input("请输入BIZ (或按回车退出): ").strip()
    if not biz:
        print("已取消")
        return False
    
    # 输入公众号名称
    mp_name = input("请输入公众号名称: ").strip()
    if not mp_name:
        print("❌ 公众号名称不能为空")
        return False
    
    # 生成ID
    try:
        faker_id = biz  # BIZ本身就是base64编码的
        mp_id = f"MP_WXS_{biz}"
        
        print(f"\n生成的信息:")
        print(f"  公众号ID: {mp_id}")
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
            print(f"  1. 采集文章: python3 werss.py /caiji {mp_name} 5")
            print(f"  2. 查看列表: python3 werss.py /list")
            
            return True
            
        except Exception as e:
            session.rollback()
            print(f"❌ 数据库操作失败: {str(e)}")
            return False
        finally:
            session.close()
            
    except Exception as e:
        print(f"❌ 处理失败: {str(e)}")
        return False

if __name__ == "__main__":
    add_mp_by_biz()
