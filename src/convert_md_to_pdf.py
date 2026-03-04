#!/usr/bin/env python3
"""
将Markdown文件转换为PDF（使用weasyprint）
"""

import os
import sys
from weasyprint import HTML, CSS
import markdown
from pathlib import Path

def convert_markdown_to_pdf(md_dir="./问题文章_PDF"):
    """将指定目录下的所有Markdown文件转换为PDF"""
    
    print("=" * 80)
    print("  Markdown转PDF")
    print("=" * 80)
    
    # 查找所有Markdown文件
    md_files = list(Path(md_dir).glob("*.md"))
    
    if not md_files:
        print(f"\n❌ 在 {md_dir} 中未找到Markdown文件")
        return
    
    print(f"\n找到 {len(md_files)} 个Markdown文件")
    print("-" * 80)
    
    # CSS样式
    css_style = """
    @page {
        size: A4;
        margin: 2cm;
    }
    
    body {
        font-family: "PingFang SC", "Microsoft YaHei", "SimSun", sans-serif;
        line-height: 1.8;
        color: #333;
        font-size: 12pt;
    }
    
    h1 {
        color: #2c3e50;
        border-bottom: 3px solid #3498db;
        padding-bottom: 10px;
        margin-top: 30px;
        margin-bottom: 20px;
        font-size: 24pt;
        text-align: center;
    }
    
    h2 {
        color: #34495e;
        margin-top: 25px;
        margin-bottom: 15px;
        font-size: 18pt;
        border-left: 4px solid #3498db;
        padding-left: 10px;
    }
    
    h3 {
        color: #555;
        margin-top: 20px;
        margin-bottom: 10px;
        font-size: 14pt;
    }
    
    p {
        margin-bottom: 12px;
        text-align: justify;
    }
    
    strong {
        color: #2c3e50;
        font-weight: bold;
    }
    
    em {
        font-style: italic;
        color: #555;
    }
    
    hr {
        border: none;
        border-top: 2px solid #ddd;
        margin: 30px 0;
    }
    
    img {
        max-width: 100%;
        height: auto;
        display: block;
        margin: 15px auto;
        border: 1px solid #ddd;
        padding: 5px;
        background: #fff;
    }
    
    blockquote {
        border-left: 4px solid #3498db;
        padding-left: 15px;
        margin: 20px 0;
        color: #555;
        font-style: italic;
        background: #f9f9f9;
        padding: 10px 15px;
    }
    
    code {
        background: #f4f4f4;
        padding: 2px 6px;
        border-radius: 3px;
        font-family: "Courier New", monospace;
        font-size: 10pt;
    }
    
    pre {
        background: #f4f4f4;
        padding: 15px;
        border-radius: 5px;
        overflow-x: auto;
        margin: 15px 0;
    }
    
    pre code {
        background: none;
        padding: 0;
    }
    
    a {
        color: #3498db;
        text-decoration: none;
    }
    
    a:hover {
        text-decoration: underline;
    }
    
    ul, ol {
        margin: 15px 0;
        padding-left: 30px;
    }
    
    li {
        margin-bottom: 8px;
    }
    
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 20px 0;
    }
    
    th, td {
        border: 1px solid #ddd;
        padding: 10px;
        text-align: left;
    }
    
    th {
        background: #3498db;
        color: white;
        font-weight: bold;
    }
    
    tr:nth-child(even) {
        background: #f9f9f9;
    }
    """
    
    success_count = 0
    
    for i, md_file in enumerate(md_files, 1):
        try:
            print(f"\n[{i}/{len(md_files)}] 转换: {md_file.name}")
            
            # 读取Markdown内容
            with open(md_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # 转换为HTML
            html_content = markdown.markdown(
                md_content,
                extensions=['extra', 'codehilite', 'tables', 'fenced_code']
            )
            
            # 创建完整的HTML文档
            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{md_file.stem}</title>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
            
            # 生成PDF文件名
            pdf_file = md_file.with_suffix('.pdf')
            
            # 转换为PDF
            HTML(string=full_html).write_pdf(
                pdf_file,
                stylesheets=[CSS(string=css_style)]
            )
            
            # 获取文件大小
            file_size = pdf_file.stat().st_size / 1024  # KB
            
            print(f"  ✓ 已生成: {pdf_file.name} ({file_size:.1f} KB)")
            success_count += 1
            
        except Exception as e:
            print(f"  ✗ 转换失败: {str(e)}")
            continue
    
    print("\n" + "=" * 80)
    print("  转换完成！")
    print("=" * 80)
    print(f"\n成功: {success_count}/{len(md_files)}")
    print(f"输出目录: {os.path.abspath(md_dir)}")
    
    # 列出所有PDF文件
    pdf_files = list(Path(md_dir).glob("*.pdf"))
    if pdf_files:
        print(f"\nPDF文件列表:")
        for pdf_file in sorted(pdf_files):
            file_size = pdf_file.stat().st_size / 1024
            print(f"  - {pdf_file.name} ({file_size:.1f} KB)")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        md_dir = sys.argv[1]
    else:
        md_dir = "./问题文章_PDF"
    
    convert_markdown_to_pdf(md_dir)
