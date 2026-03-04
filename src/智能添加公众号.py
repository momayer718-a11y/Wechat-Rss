#!/usr/bin/env python3
"""
智能添加公众号 - 自动解析短链接
不依赖浏览器，直接通过HTTP请求获取重定向URL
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
import re
import urllib.request
import urllib.parse

def get_redirect_url(short_url, max_redirects=5):
    """获取短链接的最终重定向URL，并尝试从页面内容提取biz"""
    print(f"正在解析短链接: {short_url}")
    
    try:
        # 禁用SSL验证（仅用于微信短链接）
        import ssl
        ssl_context = ssl._create_unverified_context()
        
        # 创建请求，不自动跟随重定向
        req = urllib.request.Request(
            short_url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
        )
        
        current_url = short_url
        page_content = None
        
        for i in range(max_redirects):
            try:
                response = urllib.request.urlopen(req, timeout=10, context=ssl_context)
                # 如果成功打开，返回最终URL和内容
                final_url = response.geturl()
                page_content = response.read().decode('utf-8', errors='ignore')
                
                if final_url != current_url:
                    print(f"  重定向 {i+1}: {final_url[:80]}...")
                    current_url = final_url
                else:
                    break
            except urllib.error.HTTPError as e:
                if e.code in [301, 302, 303, 307, 308]:
                    # 手动处理重定向
                    location = e.headers.get('Location')
                    if location:
                        if not location.startswith('http'):
                            # 相对URL，需要拼接
                            parsed = urllib.parse.urlparse(current_url)
                            location = f"{parsed.scheme}://{parsed.netloc}{location}"
                        print(f"  重定向 {i+1}: {location[:80]}...")
                        current_url = location
                        req = urllib.request.Request(
                            location,
                            headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}
                        )
                    else:
                        break
                else:
                    print(f"  HTTP错误: {e.code}")
                    break
        
        print(f"✓ 最终URL: {current_url[:80]}...")
        
        # 尝试从页面内容中提取biz
        if page_content:
            print("  正在从页面内容提取BIZ...")
            biz = extract_biz_from_html(page_content)
            if biz:
                print(f"  ✓ 从页面内容提取到BIZ: {biz}")
                # 构造完整URL
                if '__biz=' not in current_url:
                    current_url = f"{current_url}{'&' if '?' in current_url else '?'}__biz={biz}"
        
        return current_url
        
    except Exception as e:
        print(f"✗ 解析失败: {str(e)}")
        return short_url

def extract_biz_from_html(html_content):
    """从HTML内容中提取biz参数"""
    patterns = [
        r'var biz = "([^"]+)"',
        r'window\.__biz="([^"]+)"',
        r'__biz=([A-Za-z0-9+/=]+)',
        r'"biz":"([^"]+)"',
        r'biz:\'([^\']+)\'',
        r'msg_link = ".*?__biz=([^&"]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html_content)
        if match:
            return match.group(1)
    
    return None

def extract_biz_from_url(url):
    """从URL中提取biz参数"""
    match = re.search(r'[?&]__biz=([^&]+)', url)
    if match:
        return match.group(1)
    return None

def add_mp_smart(article_url, mp_name=None):
    """智能添加公众号"""
    print("=" * 60)
    print("  智能添加公众号")
    print("=" * 60)
    print(f"\n文章链接: {article_url}")
    print("-" * 60)
    
    # 1. 先尝试直接从URL提取biz
    biz = extract_biz_from_url(article_url)
    
    if not biz:
        print("\n短链接检测到，正在获取完整URL...")
        # 2. 如果是短链接，获取重定向后的完整URL
        full_url = get_redirect_url(article_url)
        biz = extract_biz_from_url(full_url)
    
    if not biz:
        print("\n❌ 无法提取BIZ参数")
        print("   可能原因:")
        print("   1. 网络问题")
        print("   2. 微信限制访问")
        print("\n请使用备用方案:")
        print("   python3 简易添加公众号.py")
        return False
    
    print(f"\n✓ 成功提取BIZ: {biz}")
    
    # 3. 获取公众号名称
    if not mp_name:
        mp_name = input("\n请输入公众号名称: ").strip()
        if not mp_name:
            print("❌ 公众号名称不能为空")
            return False
    
    # 4. 生成ID
    faker_id = biz
    mp_id = f"MP_WXS_{biz}"
    
    print(f"\n生成的信息:")
    print(f"  公众号名称: {mp_name}")
    print(f"  公众号ID: {mp_id}")
    print(f"  Faker ID: {faker_id}")
    print("-" * 60)
    
    # 5. 保存到数据库
    session = DB.get_session()
    
    try:
        # 检查是否已存在
        existing = session.query(Feed).filter(Feed.id == mp_id).first()
        
        if existing:
            print(f"\n⚠ 公众号已存在: {existing.mp_name}")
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
        print(f"\n❌ 数据库操作失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 智能添加公众号.py <文章URL> [公众号名称]")
        print("\n示例:")
        print("  python3 智能添加公众号.py https://mp.weixin.qq.com/s/xxxxx")
        print("  python3 智能添加公众号.py https://mp.weixin.qq.com/s/xxxxx FEVER酿造")
        sys.exit(1)
    
    article_url = sys.argv[1]
    mp_name = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = add_mp_smart(article_url, mp_name)
    sys.exit(0 if success else 1)
