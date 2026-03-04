#!/usr/bin/env python3
"""
WeRSS 命令行工具 - 简化版
使用方法:
  python3 werss.py /add <文章链接>              # 添加公众号
  python3 werss.py /caiji <公众号名> <数量>     # 采集文章
  python3 werss.py /export                      # 导出文章
  python3 werss.py /list                        # 列出公众号
  python3 werss.py /stat                        # 查看统计
  python3 werss.py /auth                        # 检查授权
  python3 werss.py /start                       # 启动服务
  python3 werss.py /stop                        # 停止服务
"""

import sys
import os
import subprocess
import signal

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from core.db import DB
from core.models import Article, Feed
from core.wx import WxGather
from jobs.article import UpdateArticle
from datetime import datetime
import time

# 颜色定义
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    CYAN = '\033[0;36m'
    NC = '\033[0m'

def print_info(msg):
    print(f"{Colors.BLUE}[INFO]{Colors.NC} {msg}")

def print_success(msg):
    print(f"{Colors.GREEN}[✓]{Colors.NC} {msg}")

def print_error(msg):
    print(f"{Colors.RED}[✗]{Colors.NC} {msg}")

def print_warning(msg):
    print(f"{Colors.YELLOW}[!]{Colors.NC} {msg}")

def print_header(msg):
    print(f"\n{Colors.CYAN}{'='*60}{Colors.NC}")
    print(f"{Colors.CYAN}{msg:^60}{Colors.NC}")
    print(f"{Colors.CYAN}{'='*60}{Colors.NC}\n")

def cmd_add(url):
    """添加公众号: /add <文章链接>"""
    print_header("添加公众号")
    
    if not url:
        print_error("请提供文章链接")
        print("用法: python3 werss.py /add <文章链接>")
        return
    
    print_info(f"文章链接: {url}")
    print("-" * 60)
    
    try:
        import re
        import urllib.request
        import urllib.parse
        import ssl
        
        # 1. 先尝试直接从URL提取biz
        def extract_biz_from_url(url):
            match = re.search(r'[?&]__biz=([^&]+)', url)
            if match:
                return match.group(1)
            return None
        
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
        
        biz = extract_biz_from_url(url)
        
        if not biz:
            print_info("短链接检测到，正在获取完整URL...")
            
            # 2. 如果是短链接，通过HTTP请求获取页面内容
            try:
                ssl_context = ssl._create_unverified_context()
                req = urllib.request.Request(
                    url,
                    headers={
                        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                    }
                )
                
                response = urllib.request.urlopen(req, timeout=10, context=ssl_context)
                page_content = response.read().decode('utf-8', errors='ignore')
                
                print_info("正在从页面内容提取BIZ...")
                biz = extract_biz_from_html(page_content)
                
                if biz:
                    print_success(f"从页面内容提取到BIZ: {biz}")
                
            except Exception as e:
                print_error(f"获取页面内容失败: {str(e)}")
        
        if not biz:
            print_error("无法提取BIZ参数")
            print()
            print_warning("可能原因:")
            print("  1. 网络问题")
            print("  2. 微信限制访问")
            print()
            print_warning("请使用备用方案:")
            print("  python3 简易添加公众号.py")
            return
        
        print_success(f"成功提取BIZ: {biz}")
        
        # 3. 获取公众号名称
        mp_name = input("\n请输入公众号名称: ").strip()
        if not mp_name:
            print_error("公众号名称不能为空")
            return
        
        # 4. 生成ID
        faker_id = biz
        mp_id = f"MP_WXS_{biz}"
        
        print()
        print_info("生成的信息:")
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
                print_warning(f"公众号已存在: {existing.mp_name}")
                return
            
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
            
            print()
            print_success("公众号添加成功！")
            print()
            print_info("下一步:")
            print(f"  1. 采集文章: python3 werss.py /caiji {mp_name} 10")
            print(f"  2. 查看列表: python3 werss.py /list")
            
        except Exception as e:
            session.rollback()
            print_error(f"数据库操作失败: {str(e)}")
        finally:
            session.close()
            
    except Exception as e:
        print_error(f"添加失败: {str(e)}")

def check_auth():
    """检查授权状态"""
    from driver.token import wx_cfg
    import time
    
    try:
        expiry_data = wx_cfg.get("expiry", {})
        if expiry_data and isinstance(expiry_data, dict):
            expiry_time_str = expiry_data.get('expiry_time', '')
            remaining_seconds = expiry_data.get('remaining_seconds', 0)
            
            if expiry_time_str:
                # 计算实际剩余时间
                expiry_timestamp = expiry_data.get('expiry_timestamp', 0)
                current_time = time.time()
                actual_remaining = expiry_timestamp - current_time
                
                if actual_remaining > 0:
                    remaining_hours = actual_remaining / 3600
                    print_success(f"授权有效，剩余 {remaining_hours:.1f} 小时")
                    return True
                else:
                    print_error("授权已过期")
                    print_warning(f"过期时间: {expiry_time_str}")
                    return False
            else:
                print_error("未找到授权信息")
                return False
        else:
            print_error("未找到授权信息")
            return False
    except Exception as e:
        print_error(f"检查授权失败: {str(e)}")
        return False

def cmd_caiji(*args):
    """采集文章: /caiji <公众号名> <数量>"""
    print_header("采集文章")
    
    # 检查授权
    print_info("检查授权状态...")
    if not check_auth():
        print()
        print_warning("请先重新授权:")
        print("  1. 运行: python3 werss.py /start")
        print("  2. 访问: http://localhost:8001")
        print("  3. 扫码授权")
        print("  4. 再次运行采集命令")
        return
    
    print()
    
    session = DB.get_session()
    
    try:
        # 如果没有参数，采集所有公众号
        if len(args) == 0:
            print_info("采集所有公众号（每个5篇）")
            feeds = session.query(Feed).all()
            count = 5
        else:
            # 解析参数
            mp_name = args[0] if len(args) > 0 else None
            count = int(args[1]) if len(args) > 1 else 5
            
            # 查找公众号
            if mp_name:
                feeds = session.query(Feed).filter(
                    Feed.mp_name.like(f"%{mp_name}%")
                ).all()
                
                if not feeds:
                    print_error(f"未找到公众号: {mp_name}")
                    return
                
                print_info(f"采集公众号: {feeds[0].mp_name}")
                print_info(f"采集数量: {count} 篇")
            else:
                feeds = session.query(Feed).all()
        
        if not feeds:
            print_error("没有找到任何公众号")
            return
        
        total_articles = 0
        success_count = 0
        fail_count = 0
        
        for i, feed in enumerate(feeds, 1):
            print(f"\n[{i}/{len(feeds)}] {feed.mp_name}")
            print("-" * 60)
            
            retry = 0
            max_retries = 2
            success = False
            
            while retry <= max_retries and not success:
                try:
                    if retry > 0:
                        print_warning(f"重试 {retry}/{max_retries}...")
                        time.sleep(3)
                    
                    wx = WxGather().Model()
                    wx.get_Articles(
                        feed.faker_id,
                        Mps_id=feed.id,
                        Mps_title=feed.mp_name,
                        CallBack=UpdateArticle,
                        start_page=0,
                        MaxPage=1 if count <= 10 else 2
                    )
                    
                    articles = wx.articles[:count]
                    article_count = len(articles)
                    
                    if article_count > 0:
                        total_articles += article_count
                        success_count += 1
                        success = True
                        
                        print_success(f"采集 {article_count} 篇文章")
                        for j, art in enumerate(articles[:3], 1):
                            title = art.get('title', 'N/A')[:40]
                            print(f"  {j}. {title}...")
                        if article_count > 3:
                            print(f"  ... 还有 {article_count - 3} 篇")
                    else:
                        print_warning("未采集到文章")
                        retry += 1
                    
                except Exception as e:
                    error_msg = str(e)
                    print_error(f"采集失败: {error_msg[:100]}")
                    
                    # 检查是否是授权问题
                    if "授权" in error_msg or "expired" in error_msg.lower() or "Timeout" in error_msg:
                        if "Timeout" in error_msg:
                            print_warning("网络超时，可能需要增加超时时间或检查网络")
                        else:
                            print_error("授权问题，停止采集")
                            return
                    
                    retry += 1
                    if retry <= max_retries:
                        time.sleep(3)
            
            if not success:
                fail_count += 1
                print_error(f"采集失败（已重试 {max_retries} 次）")
            
            # 等待一下再采集下一个
            if i < len(feeds):
                time.sleep(2)
        
        print(f"\n{Colors.GREEN}{'='*60}{Colors.NC}")
        print_success(f"采集完成！")
        print(f"  成功: {success_count}/{len(feeds)} 个公众号")
        print(f"  文章: {total_articles} 篇")
        if fail_count > 0:
            print_warning(f"  失败: {fail_count} 个公众号")
        print(f"{Colors.GREEN}{'='*60}{Colors.NC}\n")
        
        if fail_count > 0:
            print_warning("建议:")
            print("  1. 检查网络连接")
            print("  2. 使用稳定采集脚本: python3 稳定采集.py")
            print("  3. 稍后再试")
        
    except Exception as e:
        print_error(f"采集失败: {str(e)}")
    finally:
        session.close()

def cmd_export():
    """导出文章: /export"""
    print_header("导出文章")
    
    try:
        print_info("导出为 Markdown + PDF 格式...")
        
        # 调用导出脚本（在 src/ 目录中运行）
        result = subprocess.run(
            ['python3', 'export_articles_md_pdf.py'],
            capture_output=True,
            text=True,
            cwd='src'  # 指定工作目录
        )
        
        if result.returncode == 0:
            print_success("导出完成！")
            print_info("导出位置: ./exports/文章_MD_PDF/")
            
            # 尝试打开目录
            try:
                subprocess.run(['open', './exports/文章_MD_PDF/'], check=False)
            except:
                pass
        else:
            print_error("导出失败")
            if result.stderr:
                print(result.stderr)
                
    except Exception as e:
        print_error(f"导出失败: {str(e)}")

def cmd_list():
    """列出公众号: /list"""
    print_header("公众号列表")
    
    session = DB.get_session()
    
    try:
        feeds = session.query(Feed).all()
        
        if not feeds:
            print_warning("没有公众号")
            return
        
        print(f"共 {len(feeds)} 个公众号:\n")
        
        for i, feed in enumerate(feeds, 1):
            # 统计文章数
            count = session.query(Article).filter(
                Article.mp_id == feed.id,
                Article.content != None
            ).count()
            
            print(f"{i}. {Colors.CYAN}{feed.mp_name}{Colors.NC}")
            print(f"   ID: {feed.id}")
            print(f"   文章: {count} 篇")
            print()
            
    except Exception as e:
        print_error(f"查询失败: {str(e)}")
    finally:
        session.close()

def cmd_stat():
    """查看统计: /stat"""
    print_header("文章统计")
    
    session = DB.get_session()
    
    try:
        feeds = session.query(Feed).all()
        total_articles = 0
        
        print(f"{'公众号':<20} {'文章数':>10}")
        print("-" * 60)
        
        for feed in feeds:
            count = session.query(Article).filter(
                Article.mp_id == feed.id,
                Article.content != None,
                Article.content != ''
            ).count()
            total_articles += count
            
            print(f"{feed.mp_name:<20} {count:>10} 篇")
        
        print("-" * 60)
        print(f"{'总计':<20} {total_articles:>10} 篇")
        print()
        
    except Exception as e:
        print_error(f"统计失败: {str(e)}")
    finally:
        session.close()

def cmd_auth():
    """检查授权: /auth"""
    print_header("授权状态")
    
    from driver.token import wx_cfg
    import time
    
    try:
        expiry_data = wx_cfg.get("expiry", {})
        if expiry_data and isinstance(expiry_data, dict):
            expiry_time_str = expiry_data.get('expiry_time', '')
            expiry_timestamp = expiry_data.get('expiry_timestamp', 0)
            
            if expiry_time_str and expiry_timestamp:
                current_time = time.time()
                current_time_str = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(current_time))
                
                print(f"过期时间: {expiry_time_str}")
                print(f"当前时间: {current_time_str}")
                
                actual_remaining = expiry_timestamp - current_time
                
                if actual_remaining > 0:
                    remaining_hours = actual_remaining / 3600
                    remaining_days = remaining_hours / 24
                    print_success(f"\n授权有效")
                    print(f"剩余时间: {remaining_hours:.1f} 小时 ({remaining_days:.1f} 天)")
                else:
                    print_error(f"\n授权已过期")
                    print()
                    print_warning("请重新授权:")
                    print("  python3 werss.py /reauth")
            else:
                print_error("未找到授权信息")
                print()
                print_warning("请先授权:")
                print("  python3 werss.py /reauth")
        else:
            print_error("未找到授权信息")
            print()
            print_warning("请先授权:")
            print("  python3 werss.py /reauth")
    except Exception as e:
        print_error(f"检查授权失败: {str(e)}")

def cmd_reauth():
    """重新授权: /reauth"""
    print_header("微信授权")
    
    print_info("启动授权服务器...")
    print()
    
    try:
        # 启动授权服务器
        subprocess.run(['python3', '授权服务器.py'])
    except KeyboardInterrupt:
        print()
        print_info("授权服务器已停止")
    except Exception as e:
        print_error(f"启动失败: {str(e)}")

def cmd_start():
    """启动服务: /start"""
    print_header("启动服务")
    
    # 检查服务是否已运行
    try:
        result = subprocess.run(
            ['lsof', '-i', ':8001'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print_warning("服务已在运行")
            print_info("访问: http://localhost:8001")
            return
    except:
        pass
    
    # 启动服务
    try:
        print_info("启动服务...")
        
        # 后台启动
        subprocess.Popen(
            ['python3', 'main.py'],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )
        
        time.sleep(3)
        
        # 检查是否启动成功
        result = subprocess.run(
            ['lsof', '-i', ':8001'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print_success("服务启动成功！")
            print_info("访问: http://localhost:8001")
        else:
            print_error("服务启动失败")
            
    except Exception as e:
        print_error(f"启动失败: {str(e)}")

def cmd_stop():
    """停止服务: /stop"""
    print_header("停止服务")
    
    try:
        # 查找进程
        result = subprocess.run(
            ['pgrep', '-f', 'python3 main.py'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            pids = result.stdout.strip().split('\n')
            
            for pid in pids:
                if pid:
                    print_info(f"停止进程: {pid}")
                    os.kill(int(pid), signal.SIGTERM)
            
            time.sleep(1)
            print_success("服务已停止")
        else:
            print_warning("服务未运行")
            
    except Exception as e:
        print_error(f"停止失败: {str(e)}")

def show_help():
    """显示帮助"""
    print(f"""
{Colors.CYAN}WeRSS 命令行工具{Colors.NC}

{Colors.YELLOW}使用方法:{Colors.NC}
  python3 werss.py /add <文章链接>              添加公众号
  python3 werss.py /caiji [公众号名] [数量]     采集文章
  python3 werss.py /export                      导出文章
  python3 werss.py /list                        列出公众号
  python3 werss.py /stat                        查看统计
  python3 werss.py /auth                        检查授权
  python3 werss.py /reauth                      重新授权（扫码）
  python3 werss.py /help                        显示帮助

{Colors.YELLOW}示例:{Colors.NC}
  # 首次使用 - 授权
  python3 werss.py /reauth

  # 添加公众号
  python3 werss.py /add https://mp.weixin.qq.com/s/xxxxx

  # 采集所有公众号（每个5篇）
  python3 werss.py /caiji

  # 采集指定公众号10篇
  python3 werss.py /caiji 人物 10

  # 导出所有文章
  python3 werss.py /export

  # 查看授权状态
  python3 werss.py /auth

{Colors.YELLOW}授权说明:{Colors.NC}
  - 首次使用需要扫码授权
  - 运行 /reauth 会自动打开授权页面
  - 使用微信扫描二维码完成授权
  - 授权有效期约7天

{Colors.YELLOW}采集失败解决方案:{Colors.NC}
  1. 检查授权: python3 werss.py /auth
  2. 如果授权过期，重新授权: python3 werss.py /reauth
  3. 使用稳定采集脚本: python3 src/稳定采集.py
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return
    
    cmd = sys.argv[1].lower()
    args = sys.argv[2:] if len(sys.argv) > 2 else []
    
    commands = {
        '/add': lambda: cmd_add(args[0] if args else None),
        '/caiji': lambda: cmd_caiji(*args),
        '/export': cmd_export,
        '/list': cmd_list,
        '/stat': cmd_stat,
        '/auth': cmd_auth,
        '/reauth': cmd_reauth,
        '/help': show_help,
    }
    
    if cmd in commands:
        commands[cmd]()
    else:
        print_error(f"未知命令: {cmd}")
        print_info("使用 /help 查看帮助")

if __name__ == "__main__":
    main()
