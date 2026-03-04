#!/usr/bin/env python3
"""
直接调用采集功能脚本
用于采集指定公众号的文章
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

def fetch_articles(mp_id: str, start_page: int = 0, end_page: int = 1):
    """
    采集指定公众号的文章
    
    Args:
        mp_id: 公众号ID，如 MP_WXS_2103095721
        start_page: 起始页
        end_page: 结束页
    """
    print(f"开始采集公众号: {mp_id}")
    print(f"采集页数: {start_page} - {end_page}")
    print("-" * 60)
    
    # 获取数据库会话
    session = DB.get_session()
    
    try:
        # 查询公众号信息
        mp = session.query(Feed).filter(Feed.id == mp_id).first()
        
        if not mp:
            print(f"❌ 错误: 找不到公众号 {mp_id}")
            return False
        
        print(f"✓ 找到公众号: {mp.mp_name}")
        print(f"  Faker ID: {mp.faker_id}")
        print(f"  状态: {mp.status}")
        print("-" * 60)
        
        # 初始化微信采集器
        print("正在初始化微信采集器...")
        wx = WxGather().Model()
        
        # 开始采集
        print(f"开始采集文章（第 {start_page} 到 {end_page} 页）...")
        wx.get_Articles(
            mp.faker_id,
            Mps_id=mp.id,
            Mps_title=mp.mp_name,
            CallBack=UpdateArticle,
            start_page=start_page,
            MaxPage=end_page
        )
        
        articles = wx.articles
        
        print("-" * 60)
        print(f"✓ 采集完成！")
        print(f"  采集到 {len(articles)} 篇文章")
        
        # 显示采集的文章
        if articles:
            print("\n采集的文章列表:")
            for i, art in enumerate(articles, 1):
                print(f"  {i}. {art.get('title', 'N/A')}")
                print(f"     链接: {art.get('url', 'N/A')}")
                print(f"     发布时间: {art.get('publish_time', 'N/A')}")
                print()
        
        # 更新公众号的更新时间
        import time
        mp.update_time = int(time.time())
        session.commit()
        
        return True
        
    except Exception as e:
        print(f"❌ 采集失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

if __name__ == "__main__":
    # 默认采集"人物"公众号的第1页（最新文章）
    mp_id = "MP_WXS_2103095721"
    start_page = 0
    end_page = 1
    
    # 支持命令行参数
    if len(sys.argv) > 1:
        mp_id = sys.argv[1]
    if len(sys.argv) > 2:
        start_page = int(sys.argv[2])
    if len(sys.argv) > 3:
        end_page = int(sys.argv[3])
    
    print("=" * 60)
    print("  微信公众号文章采集工具")
    print("=" * 60)
    print()
    
    success = fetch_articles(mp_id, start_page, end_page)
    
    if success:
        print("\n" + "=" * 60)
        print("  采集成功！现在可以导出文章了")
        print("=" * 60)
        
        # 验证数据库
        print("\n验证数据库:")
        from core.db import DB
        session = DB.get_session()
        from core.models import Article
        
        total = session.query(Article).count()
        with_content = session.query(Article).filter(Article.content != None).count()
        
        print(f"  文章总数: {total}")
        print(f"  有内容的文章: {with_content}")
        
        if with_content > 0:
            print("\n✓ 可以正常导出文章了！")
        else:
            print("\n⚠ 警告: 文章没有内容，请检查配置中 gather.content 是否为 True")
        
        session.close()
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("  采集失败，请查看上面的错误信息")
        print("=" * 60)
        sys.exit(1)
