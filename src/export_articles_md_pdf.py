#!/usr/bin/env python3
"""
导出所有文章为Markdown和PDF格式
- 按公众号分类存放
- 自动处理标题过长问题
- 只导出MD和PDF格式
"""

import sys
import os
import re
from pathlib import Path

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

class PDF(FPDF):
    def header(self):
        pass
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def sanitize_title(title, max_length=80):
    """
    清理和截断标题，确保文件名不会过长
    
    Args:
        title: 原始标题
        max_length: 最大字符数（默认80）
    
    Returns:
        清理后的标题
    """
    # 移除特殊字符
    title = re.sub(r'[<>:"/\\|?*\n\r\t]', '', title)
    
    # 如果标题太长，智能截断
    if len(title) > max_length:
        # 尝试在句号、问号、感叹号处截断
        for sep in ['。', '？', '！', '.', '?', '!']:
            parts = title[:max_length].split(sep)
            if len(parts) > 1:
                title = parts[0] + sep
                break
        else:
            # 如果没有标点，直接截断并加省略号
            title = title[:max_length] + '...'
    
    return title.strip()

def create_markdown_file(article, feed, output_path):
    """创建Markdown文件"""
    try:
        # 转换内容为Markdown
        if article.content:
            markdown_content = format_content(article.content, "markdown")
        else:
            markdown_content = "*（无内容）*"
        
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
        
        # 保存Markdown文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_markdown)
        
        return True
    except Exception as e:
        print(f"    ✗ Markdown保存失败: {str(e)}")
        return False

def create_pdf_file(md_file_path, pdf_file_path):
    """从Markdown文件创建PDF"""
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
        
        for line in lines:
            clean_line = line
            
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
        return False

def export_all_articles_md_pdf():
    """
    导出所有文章为Markdown和PDF格式
    """
    print("=" * 80)
    print("  导出所有文章为Markdown和PDF格式")
    print("=" * 80)
    
    # 创建主文件夹（导出到 exports/ 目录）
    base_dir = "./exports/文章_MD_PDF"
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
        total_md_success = 0
        total_pdf_success = 0
        
        for i, feed in enumerate(feeds, 1):
            mp_name = feed.mp_name
            mp_id = feed.id
            
            print(f"\n[{i}/{len(feeds)}] 处理公众号: {mp_name}")
            print("-" * 80)
            
            # 创建公众号文件夹
            mp_dir = os.path.join(base_dir, mp_name)
            os.makedirs(mp_dir, exist_ok=True)
            
            # 查询该公众号的所有文章
            articles = session.query(Article).filter(
                Article.mp_id == mp_id,
                Article.content != None,
                Article.content != ''
            ).order_by(Article.publish_time.desc()).all()
            
            article_count = len(articles)
            total_articles += article_count
            
            if article_count == 0:
                print(f"  ⚠ 该公众号没有文章")
                continue
            
            print(f"  找到 {article_count} 篇文章")
            print(f"  导出到: {mp_dir}/")
            print()
            
            # 导出每篇文章
            md_success = 0
            pdf_success = 0
            
            for j, article in enumerate(articles, 1):
                try:
                    # 生成安全的文件名
                    pub_time = datetime.fromtimestamp(article.publish_time).strftime("%Y%m%d")
                    safe_title = sanitize_title(article.title, max_length=80)
                    base_filename = f"{pub_time}_{safe_title}"
                    
                    # 确保文件名不超过系统限制（留出路径和扩展名的空间）
                    max_filename_bytes = 200  # macOS限制是255，留些余量
                    while len(base_filename.encode('utf-8')) > max_filename_bytes:
                        safe_title = sanitize_title(article.title, max_length=len(safe_title) - 10)
                        base_filename = f"{pub_time}_{safe_title}"
                    
                    md_path = os.path.join(mp_dir, f"{base_filename}.md")
                    pdf_path = os.path.join(mp_dir, f"{base_filename}.pdf")
                    
                    # 显示进度
                    display_title = article.title[:40] + "..." if len(article.title) > 40 else article.title
                    print(f"  [{j}/{article_count}] {display_title}")
                    
                    # 创建Markdown文件
                    if create_markdown_file(article, feed, md_path):
                        md_success += 1
                        print(f"    ✓ Markdown: {os.path.basename(md_path)}")
                    
                    # 创建PDF文件
                    if create_pdf_file(md_path, pdf_path):
                        pdf_success += 1
                        file_size = Path(pdf_path).stat().st_size / 1024
                        print(f"    ✓ PDF: {os.path.basename(pdf_path)} ({file_size:.1f} KB)")
                    
                except Exception as e:
                    print(f"  [{j}/{article_count}] ✗ 导出失败: {str(e)}")
                    continue
            
            total_md_success += md_success
            total_pdf_success += pdf_success
            
            print(f"\n  ✓ Markdown: {md_success}/{article_count} 篇")
            print(f"  ✓ PDF: {pdf_success}/{article_count} 篇")
        
        # 总结
        print("\n" + "=" * 80)
        print("  导出完成！")
        print("=" * 80)
        print(f"\n统计信息:")
        print(f"  公众号数量: {len(feeds)}")
        print(f"  文章总数: {total_articles}")
        print(f"  Markdown成功: {total_md_success}")
        print(f"  PDF成功: {total_pdf_success}")
        print(f"  导出位置: {os.path.abspath(base_dir)}")
        
        # 显示文件夹结构
        print(f"\n文件夹结构:")
        print(f"  {base_dir}/")
        for feed in feeds:
            mp_dir = os.path.join(base_dir, feed.mp_name)
            if os.path.exists(mp_dir):
                md_count = len(list(Path(mp_dir).glob("*.md")))
                pdf_count = len(list(Path(mp_dir).glob("*.pdf")))
                print(f"    ├── {feed.mp_name}/ (MD: {md_count}, PDF: {pdf_count})")
        
        print("\n✓ 所有文章已按公众号分类导出为Markdown和PDF格式！")
        
    except Exception as e:
        print(f"❌ 导出失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    export_all_articles_md_pdf()
