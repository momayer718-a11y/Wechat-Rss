#!/usr/bin/env python3
"""
交互式添加公众号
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

# 常见公众号的BIZ（可以扩展）
KNOWN_ACCOUNTS = {
    "兽楼处": "MzU3MzQ2MDEwNQ==",
    "人物": "MjEwMzA5NTcyMQ==",
    "没药花园": "MzUyNDgyMzIzNA==",
    "差评": "MzA5NDc1NzQ4MA==",
    "饭统戴老板": "MzU4NDY2MDMzMA==",
}

def add_mp_interactive():
    """交互式添加公众号"""
    print("=" * 60)
    print("  交互式添加公众号")
    print("=" * 60)
    
    print("\n请选择添加方式:")
    print("1. 从已知列表选择")
    print("2. 手动输入BIZ")
    
    choice = input("\n请选择 (1/2): ").strip()
    
    if choice == "1":
        # 显示已知公众号
        print("\n已知公众号:")
        accounts = list(KNOWN_ACCOUNTS.keys())
        for i, name in enumerate(accounts, 1):
            print(f"{i}. {name}")
        
        try:
            idx = int(input("\n请选择编号: ").strip()) - 1
            if 0 <= idx < len(accounts):
                mp_name = accounts[idx]
                biz = KNOWN_ACCOUNTS[mp_name]
            else:
                print("❌ 无效的编号")
                return False
        except:
            print("❌ 输入错误")
            return False
    
    elif choice == "2":
        # 手动输入
        print("\n如何获取BIZ:")
        print("1. 在浏览器中打开公众号文章")
        print("2. 查看完整URL，找到 __biz= 后面的值")
        print("3. 例如: __biz=MzU3NzQ2MDEwNQ==")
        print("4. 复制 MzU3NzQ2MDEwNQ== 这部分")
        print()
        
        biz = input("请输入BIZ: ").strip()
        if not biz:
            print("❌ BIZ不能为空")
            return False
        
        mp_name = input("请输入公众号名称: ").strip()
        if not mp_name:
            print("❌ 公众号名称不能为空")
            return False
    
    else:
        print("❌ 无效的选择")
        return False
    
    # 生成ID
    faker_id = biz
    mp_id = f"MP_WXS_{biz}"
    
    print(f"\n生成的信息:")
    print(f"  公众号名称: {mp_name}")
    print(f"  公众号ID: {mp_id}")
    print(f"  Faker ID: {faker_id}")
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
        print(f"  1. 采集文章: python3 werss.py /caiji {mp_name} 10")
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
    add_mp_interactive()
