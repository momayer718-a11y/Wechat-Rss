#!/usr/bin/env python3
"""
修复问题文章
1. 删除微信限制访问的文章
2. 修改标题过长的文章标题
"""

import sys
import os

# 添加项目路径
# 添加项目路径（src/ 和根目录）
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

# 切换到根目录（确保能找到 config.yaml 和 data/）
os.chdir(parent_dir)

from core.db import DB
from core.models import Article, Feed
from datetime import datetime

def fix_problem_articles():
    """修复问题文章"""
    session = DB.get_session()
    
    try:
        print("=" * 80)
        print("  修复问题文章")
        print("=" * 80)
        
        # 1. 删除微信限制访问的文章
        print("\n第一步：删除微信限制访问的文章")
        print("-" * 80)
        
        restricted_article = session.query(Article).filter(
            Article.id == "3573460105-2247490101_1"
        ).first()
        
        if restricted_article:
            print(f"\n找到文章: {restricted_article.title}")
            print(f"内容预览: {restricted_article.content[:100] if restricted_article.content else 'N/A'}")
            
            confirm = input("\n确认删除此文章？(y/n): ")
            if confirm.lower() == 'y':
                session.delete(restricted_article)
                session.commit()
                print("✓ 已删除")
            else:
                print("✗ 跳过删除")
        else:
            print("✓ 未找到该文章（可能已被删除）")
        
        # 2. 修改标题过长的文章
        print("\n\n第二步：修改标题过长的文章")
        print("-" * 80)
        
        # 文章1: 人物 - 关于改名的文章
        article1 = session.query(Article).filter(
            Article.id == "2103095721-2653245127_1"
        ).first()
        
        if article1:
            print(f"\n文章1: {article1.mp_id}")
            print(f"原标题: {article1.title[:100]}...")
            new_title1 = "长大后，我决定给自己改名"
            print(f"新标题: {new_title1}")
            
            confirm = input("\n确认修改？(y/n): ")
            if confirm.lower() == 'y':
                article1.title = new_title1
                session.commit()
                print("✓ 已修改")
            else:
                print("✗ 跳过修改")
        else:
            print("✓ 未找到文章1")
        
        # 文章2: 兽楼处 - 2025年终树洞
        article2 = session.query(Article).filter(
            Article.id == "3573460105-2247490039_1"
        ).first()
        
        if article2:
            print(f"\n文章2: {article2.mp_id}")
            print(f"原标题: {article2.title[:100]}...")
            new_title2 = "2025年终树洞：这一年辛苦了，坐下来聊聊吧"
            print(f"新标题: {new_title2}")
            
            confirm = input("\n确认修改？(y/n): ")
            if confirm.lower() == 'y':
                article2.title = new_title2
                session.commit()
                print("✓ 已修改")
            else:
                print("✗ 跳过修改")
        else:
            print("✓ 未找到文章2")
        
        print("\n" + "=" * 80)
        print("  修复完成！")
        print("=" * 80)
        
        # 显示当前文章统计
        print("\n当前文章统计:")
        feeds = session.query(Feed).all()
        for feed in feeds:
            count = session.query(Article).filter(Article.mp_id == feed.id).count()
            print(f"  {feed.mp_name}: {count} 篇")
        
        print("\n提示: 修复后需要重新导出文章")
        print("运行命令: python3 export_all_articles.py")
        
    except Exception as e:
        print(f"❌ 修复失败: {str(e)}")
        import traceback
        traceback.print_exc()
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    fix_problem_articles()
