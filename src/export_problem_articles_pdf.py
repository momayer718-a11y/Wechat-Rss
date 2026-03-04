#!/usr/bin/env python3
"""
导出问题文章为PDF格式（通过Markdown转换）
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
from core.content_format import format_content
from datetime import datetime

def export_problem_articles_to_markdown():
    """导出问题文章为Markdown格式"""
    session = DB.get_session()
    
    try:
        print("=" * 80)
        print("  导出问题文章为Markdown")
        print("=" * 80)
        
        # 创建输出目录
        output_dir = "./问题文章_PDF"
        os.makedirs(output_dir, exist_ok=True)
        print(f"\n✓ 创建输出目录: {output_dir}")
        
        # 问题文章ID列表
        problem_article_ids = [
            "2103095721-2653245127_1",  # 人物 - 改名
            "3573460105-2247490101_1",  # 兽楼处 - 贾国龙
            "3573460105-2247490039_1",  # 兽楼处 - 2025树洞
        ]
        
        exported_files = []
        
        for i, article_id in enumerate(problem_article_ids, 1):
            article = session.query(Article).filter(Article.id == article_id).first()
            
            if not article:
                print(f"\n[{i}/3] ✗ 未找到文章: {article_id}")
                continue
            
            # 获取公众号名称
            feed = session.query(Feed).filter(Feed.id == article.mp_id).first()
            mp_name = feed.mp_name if feed else "未知"
            
            print(f"\n[{i}/3] 处理文章: {article.title[:50]}...")
            print(f"  公众号: {mp_name}")
            
            # 转换内容为Markdown
            if article.content:
                markdown_content = format_content(article.content, "markdown")
            else:
                markdown_content = "*（无内容）*"
            
            # 生成文件名（使用简短标题）
            pub_time = datetime.fromtimestamp(article.publish_time).strftime("%Y%m%d")
            
            # 为每篇文章设置简短标题
            if article_id == "2103095721-2653245127_1":
                short_title = "长大后我决定给自己改名"
            elif article_id == "3573460105-2247490101_1":
                short_title = "兽爷丨贾国龙决定同归于尽"
            else:
                short_title = "2025年终树洞"
            
            filename = f"{pub_time}_{mp_name}_{short_title}.md"
            filepath = os.path.join(output_dir, filename)
            
            # 创建完整的Markdown文档
            full_markdown = f"""# {article.title}

**公众号**: {mp_name}  
**发布时间**: {datetime.fromtimestamp(article.publish_time).strftime("%Y-%m-%d %H:%M:%S")}  
**文章链接**: {article.url}

---

{markdown_content}

---

*导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""
            
            # 保存Markdown文件
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(full_markdown)
            
            print(f"  ✓ 已保存: {filename}")
            exported_files.append(filepath)
        
        print("\n" + "=" * 80)
        print("  Markdown导出完成！")
        print("=" * 80)
        print(f"\n导出位置: {os.path.abspath(output_dir)}")
        print(f"导出文件数: {len(exported_files)}")
        
        # 尝试转换为PDF
        print("\n" + "=" * 80)
        print("  开始转换为PDF...")
        print("=" * 80)
        
        convert_to_pdf(exported_files, output_dir)
        
    except Exception as e:
        print(f"❌ 导出失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

def convert_to_pdf(markdown_files, output_dir):
    """将Markdown文件转换为PDF"""
    
    # 尝试方法1: 使用markdown2和reportlab
    try:
        print("\n方法1: 使用 markdown + reportlab...")
        import markdown
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.lib.enums import TA_LEFT, TA_CENTER
        from html.parser import HTMLParser
        
        # 注册中文字体
        try:
            # macOS系统字体
            pdfmetrics.registerFont(TTFont('SimSun', '/System/Library/Fonts/STHeiti Light.ttc'))
            chinese_font = 'SimSun'
        except:
            try:
                pdfmetrics.registerFont(TTFont('SimSun', '/System/Library/Fonts/PingFang.ttc'))
                chinese_font = 'SimSun'
            except:
                print("  ⚠️  无法加载中文字体，使用默认字体")
                chinese_font = 'Helvetica'
        
        for md_file in markdown_files:
            print(f"\n  转换: {os.path.basename(md_file)}")
            
            # 读取Markdown内容
            with open(md_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # 转换为HTML
            html_content = markdown.markdown(md_content)
            
            # 生成PDF文件名
            pdf_file = md_file.replace('.md', '.pdf')
            
            # 创建PDF
            doc = SimpleDocTemplate(pdf_file, pagesize=A4,
                                  rightMargin=72, leftMargin=72,
                                  topMargin=72, bottomMargin=18)
            
            # 定义样式
            styles = getSampleStyleSheet()
            
            # 创建中文样式
            title_style = ParagraphStyle(
                'ChineseTitle',
                parent=styles['Heading1'],
                fontName=chinese_font,
                fontSize=16,
                leading=24,
                alignment=TA_CENTER,
            )
            
            body_style = ParagraphStyle(
                'ChineseBody',
                parent=styles['BodyText'],
                fontName=chinese_font,
                fontSize=10,
                leading=14,
                alignment=TA_LEFT,
            )
            
            # 构建PDF内容
            story = []
            
            # 简单的HTML解析（只处理基本标签）
            lines = html_content.split('\n')
            for line in lines:
                if line.strip():
                    # 移除HTML标签（简单处理）
                    clean_line = line.replace('<p>', '').replace('</p>', '')
                    clean_line = clean_line.replace('<strong>', '').replace('</strong>', '')
                    clean_line = clean_line.replace('<em>', '').replace('</em>', '')
                    clean_line = clean_line.replace('<br>', '\n')
                    
                    if clean_line.startswith('<h1>'):
                        clean_line = clean_line.replace('<h1>', '').replace('</h1>', '')
                        story.append(Paragraph(clean_line, title_style))
                        story.append(Spacer(1, 12))
                    elif clean_line.strip():
                        story.append(Paragraph(clean_line, body_style))
                        story.append(Spacer(1, 6))
            
            # 生成PDF
            doc.build(story)
            print(f"    ✓ 已生成: {os.path.basename(pdf_file)}")
        
        print("\n✓ PDF转换完成！")
        return True
        
    except ImportError as e:
        print(f"  ✗ 缺少必要的库: {e}")
        print("\n  请安装: pip install markdown reportlab")
        
        # 尝试方法2: 使用weasyprint
        try:
            print("\n方法2: 尝试使用 weasyprint...")
            from weasyprint import HTML
            import markdown
            
            for md_file in markdown_files:
                print(f"\n  转换: {os.path.basename(md_file)}")
                
                with open(md_file, 'r', encoding='utf-8') as f:
                    md_content = f.read()
                
                html_content = markdown.markdown(md_content)
                
                # 添加CSS样式
                html_with_style = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="utf-8">
                    <style>
                        body {{
                            font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
                            line-height: 1.6;
                            padding: 20px;
                            max-width: 800px;
                            margin: 0 auto;
                        }}
                        h1 {{
                            color: #333;
                            border-bottom: 2px solid #333;
                            padding-bottom: 10px;
                        }}
                        img {{
                            max-width: 100%;
                            height: auto;
                        }}
                    </style>
                </head>
                <body>
                    {html_content}
                </body>
                </html>
                """
                
                pdf_file = md_file.replace('.md', '.pdf')
                HTML(string=html_with_style).write_pdf(pdf_file)
                print(f"    ✓ 已生成: {os.path.basename(pdf_file)}")
            
            print("\n✓ PDF转换完成！")
            return True
            
        except ImportError:
            print("  ✗ weasyprint 未安装")
            print("\n  请安装: pip install weasyprint")
            print("\n  或者手动使用在线工具转换Markdown文件")
            return False
    
    except Exception as e:
        print(f"  ✗ 转换失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    export_problem_articles_to_markdown()
