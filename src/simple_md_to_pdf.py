#!/usr/bin/env python3
"""
简单的Markdown转PDF工具（使用fpdf2）
"""

import os
import sys
from pathlib import Path
from fpdf import FPDF
import re

class PDF(FPDF):
    def header(self):
        pass
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def convert_markdown_to_pdf_simple(md_dir="./问题文章_PDF"):
    """将Markdown文件转换为PDF（简单版本，纯文本）"""
    
    print("=" * 80)
    print("  Markdown转PDF（简单版本）")
    print("=" * 80)
    
    # 查找所有Markdown文件
    md_files = list(Path(md_dir).glob("*.md"))
    
    if not md_files:
        print(f"\n❌ 在 {md_dir} 中未找到Markdown文件")
        return
    
    print(f"\n找到 {len(md_files)} 个Markdown文件")
    print("-" * 80)
    
    success_count = 0
    
    for i, md_file in enumerate(md_files, 1):
        try:
            print(f"\n[{i}/{len(md_files)}] 转换: {md_file.name}")
            
            # 读取Markdown内容
            with open(md_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # 创建PDF
            pdf = PDF()
            pdf.add_page()
            
            # 添加中文字体支持（使用系统字体）
            try:
                # macOS系统字体
                pdf.add_font('SimSun', '', '/System/Library/Fonts/STHeiti Light.ttc', uni=True)
                pdf.set_font('SimSun', '', 12)
            except:
                try:
                    pdf.add_font('SimSun', '', '/System/Library/Fonts/PingFang.ttc', uni=True)
                    pdf.set_font('SimSun', '', 12)
                except:
                    print("  ⚠️  无法加载中文字体，使用默认字体")
                    pdf.set_font('Arial', '', 12)
            
            # 处理Markdown内容
            lines = md_content.split('\n')
            
            for line in lines:
                # 移除Markdown标记（简单处理）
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
                # 粗体和斜体（简单移除标记）
                elif line.strip():
                    clean_line = re.sub(r'\*\*(.*?)\*\*', r'\1', line)  # 粗体
                    clean_line = re.sub(r'\*(.*?)\*', r'\1', clean_line)  # 斜体
                    clean_line = re.sub(r'`(.*?)`', r'\1', clean_line)  # 代码
                    clean_line = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', clean_line)  # 链接
                    
                    # 移除HTML标签
                    clean_line = re.sub(r'<[^>]+>', '', clean_line)
                    
                    if clean_line.strip():
                        try:
                            pdf.multi_cell(0, 6, clean_line)
                        except:
                            # 如果有无法编码的字符，跳过
                            pass
                else:
                    pdf.ln(2)
            
            # 生成PDF文件名
            pdf_file = md_file.with_suffix('.pdf')
            
            # 保存PDF
            pdf.output(str(pdf_file))
            
            # 获取文件大小
            file_size = pdf_file.stat().st_size / 1024  # KB
            
            print(f"  ✓ 已生成: {pdf_file.name} ({file_size:.1f} KB)")
            success_count += 1
            
        except Exception as e:
            print(f"  ✗ 转换失败: {str(e)}")
            import traceback
            traceback.print_exc()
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
    
    convert_markdown_to_pdf_simple(md_dir)
