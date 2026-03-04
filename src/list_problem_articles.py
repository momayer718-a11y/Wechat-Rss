#!/usr/bin/env python3
"""
列出所有有问题的文章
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

def list_problem_articles():
    """列出所有有问题的文章"""
    session = DB.get_session()
    
    try:
        print("=" * 80)
        print("  有问题的文章列表")
        print("=" * 80)
        
        # 获取所有公众号
        feeds = session.query(Feed).all()
        
        problem_count = 0
        
        for feed in feeds:
            # 查询该公众号的所有文章
            articles = session.query(Article).filter(
                Article.mp_id == feed.id
            ).order_by(Article.publish_time.desc()).all()
            
            feed_problems = []
            
            for article in articles:
                problems = []
                
                # 检查1: 内容为空或太短
                if not article.content or len(article.content) < 100:
                    problems.append(f"内容太短 ({len(article.content) if article.content else 0} 字符)")
                
                # 检查2: 内容包含"此内容暂时无法查看"
                if article.content and "此内容暂时无法查看" in article.content:
                    problems.append("微信限制访问")
                
                # 检查3: 标题过长（可能导致文件名问题）
                pub_time = datetime.fromtimestamp(article.publish_time).strftime("%Y%m%d")
                filename = f"{pub_time}_{article.title}"
                if len(filename.encode('utf-8')) > 200:  # macOS限制是255，留些余量
                    problems.append(f"标题过长 ({len(filename.encode('utf-8'))} 字节)")
                
                if problems:
                    feed_problems.append({
                        'article': article,
                        'problems': problems
                    })
            
            # 输出该公众号的问题文章
            if feed_problems:
                print(f"\n【{feed.mp_name}】")
                print("-" * 80)
                
                for item in feed_problems:
                    article = item['article']
                    problems = item['problems']
                    
                    pub_time = datetime.fromtimestamp(article.publish_time).strftime("%Y-%m-%d")
                    
                    print(f"\n文章ID: {article.id}")
                    print(f"标题: {article.title}")
                    print(f"发布时间: {pub_time}")
                    print(f"URL: {article.url}")
                    print(f"问题:")
                    for problem in problems:
                        print(f"  ❌ {problem}")
                    
                    # 显示内容预览
                    if article.content:
                        preview = article.content[:200].replace('\n', ' ')
                        print(f"内容预览: {preview}...")
                    else:
                        print(f"内容预览: (无内容)")
                    
                    problem_count += 1
        
        print("\n" + "=" * 80)
        print(f"  总计: {problem_count} 篇有问题的文章")
        print("=" * 80)
        
        if problem_count == 0:
            print("\n✓ 所有文章都正常！")
        
    except Exception as e:
        print(f"❌ 查询失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    list_problem_articles()
