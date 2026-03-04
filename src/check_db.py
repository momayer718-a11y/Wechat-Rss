#!/usr/bin/env python3
"""数据库文章统计工具 - 显示所有公众号的文章统计信息"""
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
from core.models import Article, Feed
from datetime import datetime
from sqlalchemy import func, and_

# 常量定义
SEPARATOR_WIDTH = 70
TITLE_MAX_LENGTH = 50


def has_content_filter():
    """返回文章有内容的过滤条件"""
    return and_(
        Article.content.is_not(None),
        Article.content != ''
    )


def format_article_summary(article, index):
    """格式化单篇文章摘要
    
    Args:
        article: 文章对象
        index: 序号
        
    Returns:
        格式化的字符串
    """
    pub_time = datetime.fromtimestamp(article.publish_time).strftime("%Y-%m-%d")
    title = article.title[:TITLE_MAX_LENGTH] + "..." if len(article.title) > TITLE_MAX_LENGTH else article.title
    content_len = len(article.content) if article.content else 0
    return f"    {index}. [{pub_time}] {title} (内容: {content_len} 字符)"


def print_feed_statistics(session, feed):
    """打印单个公众号的统计信息
    
    Args:
        session: 数据库会话
        feed: 公众号对象
        
    Returns:
        有内容的文章数量
    """
    # 统计文章数量（优化：使用单次查询）
    stats = session.query(
        func.count(Article.id).label('total'),
        func.sum(
            func.case(
                (and_(Article.content.is_not(None), Article.content != ''), 1),
                else_=0
            )
        ).label('with_content')
    ).filter(Article.mp_id == feed.id).first()
    
    total = stats.total or 0
    with_content = stats.with_content or 0
    
    print(f"\n{feed.mp_name}:")
    print(f"  总文章数: {total}")
    print(f"  有内容的: {with_content}")
    
    # 获取有内容的文章列表
    if with_content > 0:
        articles = session.query(Article).filter(
            Article.mp_id == feed.id,
            has_content_filter()
        ).order_by(Article.publish_time.desc()).all()
        
        if articles:
            print(f"  文章列表:")
            for i, art in enumerate(articles, 1):
                print(format_article_summary(art, i))
    
    return with_content


def main():
    """主函数"""
    session = DB.get_session()
    
    try:
        feeds = session.query(Feed).all()
        
        print("=" * SEPARATOR_WIDTH)
        print("数据库中的文章统计")
        print("=" * SEPARATOR_WIDTH)
        
        if not feeds:
            print("\n⚠ 数据库中没有公众号")
            return
        
        total_all = 0
        
        for feed in feeds:
            total_all += print_feed_statistics(session, feed)
        
        print("\n" + "=" * SEPARATOR_WIDTH)
        print(f"总计: {total_all} 篇有内容的文章")
        print("=" * SEPARATOR_WIDTH)
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
