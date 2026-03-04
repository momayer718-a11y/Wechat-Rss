#!/usr/bin/env python3
"""
清理数据库，只保留每个公众号最新的5篇文章，然后重新导出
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
from tools.mdtools.export import process_single_article
from datetime import datetime
import shutil

def clean_and_export():
    """
    清理数据库并导出
    """
    print("=" * 70)
    print("  清理数据库并重新导出")
    print("=" * 70)
    
    session = DB.get_session()
    
    try:
        # 获取所有公众号
        feeds = session.query(Feed).all()
        
        if not feeds:
            print("❌ 没有找到任何公众号")
            return
        
        print(f"\n找到 {len(feeds)} 个公众号")
        print("-" * 70)
        
        # 第一步：清理数据库，只保留每个公众号最新的5篇文章
        print("\n第一步：清理数据库...")
        print("-" * 70)
        
        total_deleted = 0
        
        for feed in feeds:
            # 获取该公众号的所有文章，按发布时间倒序
            all_articles = session.query(Article).filter(
                Article.mp_id == feed.id
            ).order_by(Article.publish_time.desc()).all()
            
            # 如果文章数量超过5篇，删除多余的
            if len(all_articles) > 5:
                articles_to_delete = all_articles[5:]  # 保留前5篇，删除其余
                deleted_count = len(articles_to_delete)
                
                print(f"\n{feed.mp_name}:")
                print(f"  总文章数: {len(all_articles)}")
                print(f"  保留: 5 篇")
                print(f"  删除: {deleted_count} 篇")
                
                for art in articles_to_delete:
                    session.delete(art)
                
                total_deleted += deleted_count
            else:
                print(f"\n{feed.mp_name}:")
                print(f"  总文章数: {len(all_articles)}")
                print(f"  无需删除")
        
        # 提交删除操作
        session.commit()
        
        print(f"\n✓ 清理完成，共删除 {total_deleted} 篇文章")
        print("-" * 70)
        
        # 第二步：重新导出
        print("\n第二步：重新导出文章...")
        print("-" * 70)
        
        # 创建主文件夹
        base_dir = "./文章"
        if os.path.exists(base_dir):
            print(f"\n清理旧文件夹: {base_dir}")
            shutil.rmtree(base_dir)
        
        os.makedirs(base_dir, exist_ok=True)
        print(f"✓ 创建文件夹: {base_dir}")
        print("-" * 70)
        
        total_exported = 0
        
        for i, feed in enumerate(feeds, 1):
            mp_name = feed.mp_name
            mp_id = feed.id
            
            print(f"\n[{i}/{len(feeds)}] 处理公众号: {mp_name}")
            print("-" * 70)
            
            # 创建公众号文件夹
            mp_dir = os.path.join(base_dir, mp_name)
            os.makedirs(mp_dir, exist_ok=True)
            
            # 查询该公众号的所有文章（现在应该只有5篇）
            articles = session.query(Article).filter(
                Article.mp_id == mp_id,
                Article.content != None,
                Article.content != ''
            ).order_by(Article.publish_time.desc()).all()
            
            article_count = len(articles)
            
            if article_count == 0:
                print(f"  ⚠ 该公众号没有文章")
                continue
            
            print(f"  找到 {article_count} 篇文章")
            print(f"  导出到: {mp_dir}/")
            print()
            
            # 导出每篇文章
            exported = 0
            for j, article in enumerate(articles, 1):
                try:
                    # 检查内容是否有效
                    if article.content and len(article.content) > 100:
                        # 使用导出函数
                        success = process_single_article(
                            art=article,
                            add_title=True,
                            remove_images=False,
                            remove_links=False,
                            export_md=False,
                            export_docx=True,
                            export_json=False,
                            export_csv=False,
                            export_pdf=False,
                            docx_path=mp_dir + "/",
                            writer=None
                        )
                        
                        if success:
                            exported += 1
                            title = article.title[:30] + "..." if len(article.title) > 30 else article.title
                            print(f"  [{j}/{article_count}] ✓ {title}")
                    else:
                        print(f"  [{j}/{article_count}] ⚠ 内容无效，跳过: {article.title[:30]}")
                    
                except Exception as e:
                    print(f"  [{j}/{article_count}] ✗ 导出失败: {str(e)}")
                    continue
            
            total_exported += exported
            print(f"\n  ✓ 成功导出 {exported}/{article_count} 篇")
        
        # 总结
        print("\n" + "=" * 70)
        print("  完成！")
        print("=" * 70)
        print(f"\n统计信息:")
        print(f"  公众号数量: {len(feeds)}")
        print(f"  删除文章: {total_deleted} 篇")
        print(f"  成功导出: {total_exported} 篇")
        print(f"  导出位置: {os.path.abspath(base_dir)}")
        
        # 显示文件夹结构
        print(f"\n文件夹结构:")
        print(f"  {base_dir}/")
        for feed in feeds:
            mp_dir = os.path.join(base_dir, feed.mp_name)
            if os.path.exists(mp_dir):
                file_count = len([f for f in os.listdir(mp_dir) if f.endswith('.docx')])
                print(f"    ├── {feed.mp_name}/ ({file_count} 个文件)")
        
        print("\n✓ 所有文章已按公众号分类导出为Word文档！")
        
    except Exception as e:
        print(f"❌ 操作失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    clean_and_export()
