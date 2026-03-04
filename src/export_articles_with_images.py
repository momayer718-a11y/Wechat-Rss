#!/usr/bin/env python3
"""
导出所有文章为Markdown和PDF格式（支持图片）
- 按公众号分类存放
- 下载并嵌入图片
- 自动处理标题过长问题
"""

import sys
import os
import re
from pathlib import Path
import requests
import hashlib
from urllib.parse import urlparse
import urllib3

# 禁用 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 添加项目路径（src/ 和根目录）
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

# 切换到根目录（确保能找到 config.yaml 和 data/）
os.chdir(parent_dir)

from core.db import DB
from core.models import Article, Feed
from core.content_format import format_content
from datetime import datetime
import shutil
from fpdf import FPDF
from PIL import Image

class PDF(FPDF):
    def header(self):
        pass
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def sanitize_title(title, max_length=80):
    """清理和截断标题"""
    title = re.sub(r'[<>:"/\\|?*\n\r\t]', '', title)
    
    if len(title) > max_length:
        for sep in ['。', '？', '！', '.', '?', '!']:
            parts = title[:max_length].split(sep)
            if len(parts) > 1:
                title = parts[0] + sep
                break
        else:
            title = title[:max_length] + '...'
    
    return title.strip()

def download_image(url, save_dir, max_retries=2):
    """下载图片到本地"""
    try:
        # 生成文件名
        url_hash = hashlib.md5(url.encode()).hexdigest()
        ext = '.jpg'
        if 'png' in url.lower():
            ext = '.png'
        elif 'gif' in url.lower():
            ext = '.gif'
        
        filename = f"{url_hash}{ext}"
        filepath = os.path.join(save_dir, filename)
        
        # 如果已存在，直接返回
        if os.path.exists(filepath):
            return filepath
        
        # 下载图片（带重试）
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Referer': 'https://mp.weixin.qq.com/'
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.get(url, headers=headers, timeout=5, verify=False)
                response.raise_for_status()
                
                # 保存图片
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                return filepath
            except:
                if attempt == max_retries - 1:
                    raise
                continue
        
    except Exception as e:
        # 静默失败，不打印错误
        return None

def create_markdown_with_local_images(article, feed, output_dir):
    """创建Markdown文件，并下载图片到本地"""
    try:
        # 创建图片目录
        images_dir = os.path.join(output_dir, 'images')
        os.makedirs(images_dir, exist_ok=True)
        
        # 转换内容为Markdown
        if article.content:
            markdown_content = format_content(article.content, "markdown")
        else:
            markdown_content = "*（无内容）*"
        
        # 提取并下载图片
        image_pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
        images_found = re.findall(image_pattern, markdown_content)
        
        downloaded_images = []
        
        if images_found:
            print(f"      找到 {len(images_found)} 张图片，开始下载...")
            
            for i, (alt_text, img_url) in enumerate(images_found, 1):
                # 下载图片
                local_path = download_image(img_url, images_dir)
                
                if local_path:
                    # 替换为相对路径
                    rel_path = os.path.join('images', os.path.basename(local_path))
                    markdown_content = markdown_content.replace(
                        f'![{alt_text}]({img_url})',
                        f'![{alt_text}]({rel_path})'
                    )
                    downloaded_images.append(local_path)
            
            print(f"      ✓ 成功下载 {len(downloaded_images)}/{len(images_found)} 张图片")
        
        # 创建完整的Markdown文档
        full_markdown = f"""# {article.title}

**公众号**: {feed.mp_name}  
**发布时间**: {datetime.fromtimestamp(article.publish_time).strftime("%Y-%m-%d %H:%M:%S")}  
**文章链接**: {article.url}

---

{markdown_content}

---

*导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""
        
        # 生成文件名
        date_str = datetime.fromtimestamp(article.publish_time).strftime("%Y%m%d")
        safe_title = sanitize_title(article.title, max_length=60)
        filename = f"{date_str}_{safe_title}.md"
        md_path = os.path.join(output_dir, filename)
        
        # 保存Markdown文件
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(full_markdown)
        
        return md_path, downloaded_images
        
    except Exception as e:
        print(f"    ✗ Markdown保存失败: {str(e)}")
        return None, []

def create_pdf_with_images(md_file_path, pdf_file_path, image_files):
    """从Markdown文件创建PDF，包含图片"""
    try:
        # 读取Markdown内容
        with open(md_file_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # 创建PDF
        pdf = PDF()
        pdf.add_page()
        
        # 添加中文字体支持
        try:
            pdf.add_font('SimSun', '', '/System/Library/Fonts/STHeiti Light.ttc', uni=True)
            pdf.set_font('SimSun', '', 12)
        except:
            try:
                pdf.add_font('SimSun', '', '/System/Library/Fonts/PingFang.ttc', uni=True)
                pdf.set_font('SimSun', '', 12)
            except:
                pdf.set_font('Arial', '', 12)
        
        # 处理Markdown内容
        lines = md_content.split('\n')
        image_index = 0
        
        for line in lines:
            clean_line = line
            
            # 检查是否是图片行
            img_match = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', line)
            if img_match and image_files:
                # 插入图片
                alt_text, img_path = img_match.groups()
                
                # 获取图片的绝对路径
                if not os.path.isabs(img_path):
                    base_dir = os.path.dirname(md_file_path)
                    img_path = os.path.join(base_dir, img_path)
                
                if os.path.exists(img_path):
                    try:
                        # 检查页面空间
                        if pdf.get_y() > 250:
                            pdf.add_page()
                        
                        # 获取图片尺寸
                        with Image.open(img_path) as img:
                            img_width, img_height = img.size
                        
                        # 计算缩放比例（PDF页面宽度约190mm）
                        max_width = 180
                        scale = max_width / img_width if img_width > max_width else 1
                        
                        # 插入图片
                        pdf.image(img_path, x=15, w=min(img_width * scale, max_width))
                        pdf.ln(5)
                        
                        image_index += 1
                    except Exception as e:
                        print(f"      插入图片失败: {img_path} - {str(e)}")
                        pdf.multi_cell(0, 6, f"[图片: {alt_text}]")
                        pdf.ln(2)
                else:
                    pdf.multi_cell(0, 6, f"[图片: {alt_text}]")
                    pdf.ln(2)
                
                continue
            
            # 标题
            if line.startswith('# '):
                pdf.set_font_size(18)
                clean_line = line[2:].strip()
                pdf.multi_cell(0, 10, clean_line)
                pdf.ln(5)
                pdf.set_font_size(12)
            elif line.startswith('## '):
                pdf.set_font_size(14)
                clean_line = line[3:].strip()
                pdf.multi_cell(0, 8, clean_line)
                pdf.ln(3)
                pdf.set_font_size(12)
            elif line.startswith('### '):
                pdf.set_font_size(13)
                clean_line = line[4:].strip()
                pdf.multi_cell(0, 7, clean_line)
                pdf.ln(2)
                pdf.set_font_size(12)
            # 分隔线
            elif line.strip() == '---':
                pdf.ln(3)
                pdf.line(10, pdf.get_y(), 200, pdf.get_y())
                pdf.ln(3)
            # 普通文本
            elif line.strip():
                # 移除Markdown标记
                clean_line = re.sub(r'\*\*(.*?)\*\*', r'\1', line)
                clean_line = re.sub(r'\*(.*?)\*', r'\1', clean_line)
                clean_line = re.sub(r'`(.*?)`', r'\1', clean_line)
                clean_line = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', clean_line)
                clean_line = re.sub(r'<[^>]+>', '', clean_line)
                
                if clean_line.strip():
                    try:
                        pdf.multi_cell(0, 6, clean_line)
                    except:
                        pass
            else:
                pdf.ln(2)
        
        # 保存PDF
        pdf.output(str(pdf_file_path))
        return True
        
    except Exception as e:
        print(f"    ✗ PDF生成失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def export_all_articles_with_images():
    """导出所有文章为Markdown和PDF格式（包含图片）"""
    print("=" * 80)
    print("  导出所有文章为Markdown和PDF格式（包含图片）")
    print("=" * 80)
    
    # 创建主文件夹（导出到 exports/ 目录）
    base_dir = "./exports/文章_MD_PDF_完整版"
    if os.path.exists(base_dir):
        print(f"\n清理旧文件夹: {base_dir}")
        shutil.rmtree(base_dir)
    
    os.makedirs(base_dir, exist_ok=True)
    print(f"✓ 创建文件夹: {base_dir}")
    print("-" * 80)
    
    session = DB.get_session()
    
    try:
        # 获取所有公众号
        feeds = session.query(Feed).all()
        
        if not feeds:
            print("❌ 没有找到任何公众号")
            return
        
        total_articles = 0
        total_images = 0
        
        for feed_idx, feed in enumerate(feeds, 1):
            print(f"\n[{feed_idx}/{len(feeds)}] {feed.mp_name}")
            print("-" * 80)
            
            # 创建公众号文件夹
            feed_dir = os.path.join(base_dir, feed.mp_name)
            os.makedirs(feed_dir, exist_ok=True)
            
            # 获取该公众号的所有文章
            articles = session.query(Article).filter(
                Article.mp_id == feed.id,
                Article.content != None,
                Article.content != ''
            ).order_by(Article.publish_time.desc()).all()
            
            if not articles:
                print("  没有文章")
                continue
            
            print(f"  找到 {len(articles)} 篇文章")
            
            for idx, article in enumerate(articles, 1):
                try:
                    print(f"  [{idx}/{len(articles)}] {article.title[:40]}...")
                    
                    # 创建Markdown并下载图片
                    md_path, image_files = create_markdown_with_local_images(article, feed, feed_dir)
                    
                    if not md_path:
                        continue
                    
                    total_images += len(image_files)
                    
                    # 创建PDF
                    pdf_path = md_path.replace('.md', '.pdf')
                    if create_pdf_with_images(md_path, pdf_path, image_files):
                        print(f"      ✓ MD + PDF 导出成功")
                        total_articles += 1
                    else:
                        print(f"      ⚠ MD 导出成功，PDF 失败")
                    
                except Exception as e:
                    print(f"      ✗ 导出失败: {str(e)}")
                    continue
        
        print("\n" + "=" * 80)
        print(f"✓ 导出完成！")
        print(f"  文章数: {total_articles}")
        print(f"  图片数: {total_images}")
        print(f"  位置: {base_dir}")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 导出失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    export_all_articles_with_images()
