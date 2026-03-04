#!/usr/bin/env python3
"""
通过文章链接添加公众号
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

from driver.wxarticle import WXArticleFetcher
from core.db import DB
from core.models.feed import Feed
from datetime import datetime
import base64
import asyncio

async def add_mp_by_article_url(article_url: str):
    """
    通过文章链接添加公众号
    
    Args:
        article_url: 微信公众号文章链接
    """
    print("=" * 60)
    print("  通过文章链接添加公众号")
    print("=" * 60)
    print(f"\n文章链接: {article_url}")
    print("\n正在解析文章信息...")
    print("-" * 60)
    
    try:
        # 获取文章信息（增加超时时间到60秒）
        fetcher = WXArticleFetcher(wait_timeout=60000)
        info = await fetcher.async_get_article_content(article_url)
        
        if not info:
            print("❌ 错误: 无法获取文章信息")
            print("   可能原因:")
            print("   1. 文章链接无效")
            print("   2. 网络连接问题")
            print("   3. 微信限制访问")
            return False
        
        # 打印返回的信息用于调试
        print("获取到的信息:")
        for key, value in info.items():
            if isinstance(value, str) and len(value) > 100:
                print(f"  {key}: {value[:100]}...")
            else:
                print(f"  {key}: {value}")
        print("-" * 60)
        
        # 提取公众号信息
        mp_info = info.get('mp_info', {})
        mp_name = mp_info.get('mp_name', '') or info.get('mp_name', '') or info.get('nickname', '')
        mp_cover = mp_info.get('logo', '') or info.get('mp_cover', '') or info.get('round_head_img', '')
        mp_intro = info.get('mp_intro', '') or info.get('signature', '') or info.get('description', '')
        biz = mp_info.get('biz', '') or info.get('biz', '') or info.get('__biz', '')
        
        # 如果没有biz，尝试从URL中提取
        if not biz:
            import re
            # 从URL中提取__biz参数
            biz_match = re.search(r'__biz=([^&]+)', article_url)
            if biz_match:
                biz = biz_match.group(1)
                print(f"  从URL提取BIZ: {biz}")
        
        # 如果有mp_id，也可以从中提取biz
        if not biz and info.get('mp_id'):
            mp_id_str = info.get('mp_id', '')
            if mp_id_str.startswith('MP_WXS_'):
                biz = mp_id_str.replace('MP_WXS_', '')
        
        if not biz:
            print("❌ 错误: 无法获取公众号BIZ信息")
            print("   返回的数据中没有找到 'biz' 或 '__biz' 字段")
            return False
        
        print(f"✓ 成功获取公众号信息:")
        print(f"  公众号名称: {mp_name}")
        print(f"  公众号简介: {mp_intro[:50]}..." if len(mp_intro) > 50 else f"  公众号简介: {mp_intro}")
        print(f"  BIZ: {biz}")
        print("-" * 60)
        
        # 生成公众号ID
        faker_id = base64.b64encode(biz.encode()).decode()
        mp_id = f"MP_WXS_{biz}"
        
        print(f"  公众号ID: {mp_id}")
        print(f"  Faker ID: {faker_id}")
        print("-" * 60)
        
        # 检查是否已存在
        session = DB.get_session()
        
        try:
            existing = session.query(Feed).filter(Feed.id == mp_id).first()
            
            if existing:
                print(f"⚠ 公众号已存在: {existing.mp_name}")
                print(f"  状态: {existing.status}")
                print(f"  创建时间: {existing.created_at}")
                
                # 询问是否更新
                print("\n是否更新公众号信息？")
                response = input("输入 y 更新，其他键跳过: ").strip().lower()
                
                if response == 'y':
                    existing.mp_name = mp_name
                    existing.mp_cover = mp_cover
                    existing.mp_intro = mp_intro
                    existing.updated_at = datetime.now()
                    session.commit()
                    print("✓ 公众号信息已更新")
                else:
                    print("跳过更新")
                
                return True
            
            # 创建新公众号
            print("\n正在添加公众号到数据库...")
            
            new_mp = Feed(
                id=mp_id,
                mp_name=mp_name,
                mp_cover=mp_cover,
                mp_intro=mp_intro,
                faker_id=faker_id,
                status=1,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            session.add(new_mp)
            session.commit()
            
            print("✓ 公众号添加成功！")
            print("\n" + "=" * 60)
            print("  添加完成")
            print("=" * 60)
            print(f"\n公众号信息:")
            print(f"  ID: {mp_id}")
            print(f"  名称: {mp_name}")
            print(f"  状态: 已激活")
            print(f"\n下一步:")
            print(f"  1. 采集文章: python3 fetch_articles.py {mp_id} 0 1")
            print(f"  2. 查看RSS: http://localhost:8001/feed/{mp_id}.atom")
            print(f"  3. 在Web界面管理: http://localhost:8001")
            
            return True
            
        except Exception as e:
            session.rollback()
            print(f"❌ 数据库操作失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            session.close()
            
    except Exception as e:
        print(f"❌ 处理失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 add_mp_by_article.py <文章链接>")
        print("\n示例:")
        print("  python3 add_mp_by_article.py https://mp.weixin.qq.com/s/xxxxx")
        sys.exit(1)
    
    article_url = sys.argv[1]
    
    # 运行异步函数
    success = asyncio.run(add_mp_by_article_url(article_url))
    
    sys.exit(0 if success else 1)
