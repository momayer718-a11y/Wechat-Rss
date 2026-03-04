#!/usr/bin/env python3
"""
批量采集所有公众号的文章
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
from core.models.feed import Feed
from core.wx import WxGather
from jobs.article import UpdateArticle
import time

def batch_fetch_all_mps(start_page: int = 0, end_page: int = 1):
    """
    批量采集所有公众号的文章
    
    Args:
        start_page: 起始页
        end_page: 结束页
    """
    print("=" * 70)
    print("  批量采集所有公众号文章")
    print("=" * 70)
    print(f"\n采集页数: 第 {start_page} 到 {end_page} 页")
    print("-" * 70)
    
    # 获取所有公众号
    session = DB.get_session()
    
    try:
        mps = session.query(Feed).filter(Feed.status == 1).all()
        
        if not mps:
            print("❌ 没有找到任何公众号")
            return
        
        print(f"找到 {len(mps)} 个公众号:")
        for i, mp in enumerate(mps, 1):
            print(f"  {i}. {mp.mp_name} ({mp.id})")
        
        print("\n" + "=" * 70)
        
        total_articles = 0
        success_count = 0
        fail_count = 0
        
        # 逐个采集
        for i, mp in enumerate(mps, 1):
            print(f"\n[{i}/{len(mps)}] 正在采集: {mp.mp_name}")
            print("-" * 70)
            
            try:
                # 初始化微信采集器
                wx = WxGather().Model()
                
                # 开始采集
                wx.get_Articles(
                    mp.faker_id,
                    Mps_id=mp.id,
                    Mps_title=mp.mp_name,
                    CallBack=UpdateArticle,
                    start_page=start_page,
                    MaxPage=end_page
                )
                
                articles = wx.articles
                article_count = len(articles)
                total_articles += article_count
                
                if article_count > 0:
                    print(f"✓ 成功采集 {article_count} 篇文章")
                    success_count += 1
                    
                    # 显示前3篇文章标题
                    for j, art in enumerate(articles[:3], 1):
                        title = art.get('title', 'N/A')
                        if len(title) > 50:
                            title = title[:50] + "..."
                        print(f"  {j}. {title}")
                    if article_count > 3:
                        print(f"  ... 还有 {article_count - 3} 篇")
                else:
                    print(f"⚠ 未采集到文章（可能需要授权或公众号暂无新文章）")
                    fail_count += 1
                
                # 更新公众号的更新时间
                mp.update_time = int(time.time())
                session.commit()
                
                # 等待一下，避免请求过快
                if i < len(mps):
                    wait_time = 3
                    print(f"等待 {wait_time} 秒后继续...")
                    time.sleep(wait_time)
                
            except Exception as e:
                print(f"❌ 采集失败: {str(e)}")
                fail_count += 1
                continue
        
        # 总结
        print("\n" + "=" * 70)
        print("  采集完成！")
        print("=" * 70)
        print(f"\n统计信息:")
        print(f"  公众号总数: {len(mps)}")
        print(f"  成功采集: {success_count} 个")
        print(f"  采集失败: {fail_count} 个")
        print(f"  文章总数: {total_articles} 篇")
        
        # 验证数据库
        print("\n数据库验证:")
        from core.models import Article
        
        total = session.query(Article).count()
        with_content = session.query(Article).filter(Article.content != None).count()
        
        print(f"  数据库中文章总数: {total}")
        print(f"  有内容的文章: {with_content}")
        
        if with_content > 0:
            print("\n✓ 可以正常导出文章了！")
            print(f"  访问 http://localhost:8001 进行导出")
        
    except Exception as e:
        print(f"❌ 批量采集失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    start_page = 0
    end_page = 1
    
    # 支持命令行参数
    if len(sys.argv) > 1:
        start_page = int(sys.argv[1])
    if len(sys.argv) > 2:
        end_page = int(sys.argv[2])
    
    print("\n提示: 采集可能需要几分钟时间，请耐心等待...\n")
    
    batch_fetch_all_mps(start_page, end_page)
