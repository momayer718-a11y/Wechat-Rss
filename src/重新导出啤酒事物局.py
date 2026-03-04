#!/usr/bin/env python3
"""
重新导出啤酒事物局的文章（包含图片）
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
from core.models import Article, Feed
from export_articles_with_images import create_markdown_with_local_images, create_pdf_with_images
import shutil

print("=" * 80)
print("  重新导出啤酒事物局文章（包含图片）")
print("=" * 80)

# 创建目录（导出到 exports/ 目录）
output_dir = "./exports/啤酒事物局_完整版"
if os.path.exists(output_dir):
    shutil.rmtree(output_dir)
os.makedirs(output_dir)

session = DB.get_session()

try:
    # 查找啤酒事物局
    feed = session.query(Feed).filter(Feed.mp_name.like('%啤酒%')).first()
    
    if not feed:
        print("❌ 未找到啤酒相关公众号")
        sys.exit(1)
    
    print(f"\n找到公众号: {feed.mp_name}")
    
    # 获取所有文章
    articles = session.query(Article).filter(
        Article.mp_id == feed.id,
        Article.content != None,
        Article.content != ''
    ).order_by(Article.publish_time.desc()).all()
    
    if not articles:
        print("❌ 没有文章")
        sys.exit(1)
    
    print(f"找到 {len(articles)} 篇文章")
    print("-" * 80)
    
    success_count = 0
    total_images = 0
    
    for idx, article in enumerate(articles, 1):
        try:
            print(f"\n[{idx}/{len(articles)}] {article.title[:50]}...")
            
            # 导出Markdown并下载图片
            md_path, image_files = create_markdown_with_local_images(article, feed, output_dir)
            
            if not md_path:
                print("  ✗ 导出失败")
                continue
            
            total_images += len(image_files)
            
            # 创建PDF
            pdf_path = md_path.replace('.md', '.pdf')
            if create_pdf_with_images(md_path, pdf_path, image_files):
                print(f"  ✓ 导出成功（{len(image_files)} 张图片）")
                success_count += 1
            else:
                print(f"  ⚠ MD 成功，PDF 失败")
            
        except Exception as e:
            print(f"  ✗ 导出失败: {str(e)}")
            continue
    
    print("\n" + "=" * 80)
    print(f"✓ 导出完成！")
    print(f"  成功: {success_count}/{len(articles)} 篇")
    print(f"  图片: {total_images} 张")
    print(f"  位置: {output_dir}")
    print("=" * 80)
    print(f"\n查看结果: open {output_dir}")
    
finally:
    session.close()
