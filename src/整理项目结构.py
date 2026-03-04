#!/usr/bin/env python3
"""
整理项目结构
将文件分类到三个板块：
1. docs/ - 文档（说明、测试报告、技术文档）
2. src/ - 代码文件和文件夹
3. exports/ - 导出的文章
"""

import os
import shutil
from pathlib import Path

# 定义分类规则
DOCS_PATTERNS = [
    # Markdown 文档
    '*.md',
    # 文本文档
    '*.txt',
    # 图片（文档用）
    'docs/',
]

EXPORT_PATTERNS = [
    '文章/',
    '文章_MD_PDF/',
    '问题文章_PDF/',
    '测试导出/',
]

KEEP_IN_ROOT = [
    # 配置文件
    'config.yaml',
    'config.example.yaml',
    'requirements.txt',
    'package.json',
    'yarn.lock',
    'package-lock.json',
    # Docker 相关
    'Dockerfile',
    '.dockerignore',
    'docker-compose.yaml',
    # Git 相关
    '.gitignore',
    '.github/',
    # 许可证
    'LICENSE',
    'SECURITY.md',
    'CONTRIBUTING.md',
    # 启动脚本
    'start.sh',
    'start.bat',
    'install.sh',
    'update.sh',
    'diagnose.sh',
    'main.py',
    'web.py',
    'werss.py',
    'werss',
    # 数据目录
    'data/',
    '.kiro/',
    '.vscode/',
    # 隐藏文件
    '.DS_Store',
    '__pycache__/',
]

def should_keep_in_root(path):
    """判断文件是否应该保留在根目录"""
    name = os.path.basename(path)
    
    for pattern in KEEP_IN_ROOT:
        if pattern.endswith('/'):
            if name == pattern.rstrip('/'):
                return True
        elif name == pattern:
            return True
    
    return False

def is_doc_file(path):
    """判断是否是文档文件"""
    name = os.path.basename(path)
    
    # Markdown 文件
    if name.endswith('.md'):
        return True
    
    # 特定文档目录
    if 'docs' in path.lower():
        return True
    
    return False

def is_export_file(path):
    """判断是否是导出文件"""
    for pattern in EXPORT_PATTERNS:
        if pattern in path:
            return True
    return False

def organize_project():
    """整理项目结构"""
    print("=" * 80)
    print("  整理项目结构")
    print("=" * 80)
    
    base_dir = "."
    
    # 创建三个主目录
    docs_dir = "docs"
    src_dir = "src"
    exports_dir = "exports"
    
    print("\n创建目录结构...")
    os.makedirs(docs_dir, exist_ok=True)
    os.makedirs(src_dir, exist_ok=True)
    os.makedirs(exports_dir, exist_ok=True)
    
    print("✓ 创建完成")
    print("-" * 80)
    
    # 统计
    moved_docs = 0
    moved_src = 0
    moved_exports = 0
    kept_root = 0
    
    # 遍历当前目录
    for item in os.listdir(base_dir):
        # 跳过新创建的目录
        if item in [docs_dir, src_dir, exports_dir]:
            continue
        
        # 跳过隐藏文件和特殊目录
        if item.startswith('.') and item not in ['.github', '.vscode', '.kiro']:
            continue
        
        item_path = os.path.join(base_dir, item)
        
        # 判断是否保留在根目录
        if should_keep_in_root(item_path):
            kept_root += 1
            continue
        
        # 判断文件类型并移动
        try:
            # 导出文件
            if is_export_file(item):
                dest = os.path.join(exports_dir, item)
                if os.path.exists(dest):
                    shutil.rmtree(dest) if os.path.isdir(dest) else os.remove(dest)
                shutil.move(item_path, dest)
                print(f"导出: {item} -> {exports_dir}/")
                moved_exports += 1
            
            # 文档文件
            elif is_doc_file(item):
                dest = os.path.join(docs_dir, item)
                if os.path.exists(dest):
                    shutil.rmtree(dest) if os.path.isdir(dest) else os.remove(dest)
                shutil.move(item_path, dest)
                print(f"文档: {item} -> {docs_dir}/")
                moved_docs += 1
            
            # 代码文件
            else:
                dest = os.path.join(src_dir, item)
                if os.path.exists(dest):
                    shutil.rmtree(dest) if os.path.isdir(dest) else os.remove(dest)
                shutil.move(item_path, dest)
                print(f"代码: {item} -> {src_dir}/")
                moved_src += 1
        
        except Exception as e:
            print(f"✗ 移动失败: {item} - {str(e)}")
    
    print("\n" + "=" * 80)
    print("✓ 整理完成！")
    print(f"  文档: {moved_docs} 个")
    print(f"  代码: {moved_src} 个")
    print(f"  导出: {moved_exports} 个")
    print(f"  根目录保留: {kept_root} 个")
    print("=" * 80)
    
    print("\n目录结构:")
    print(f"  {docs_dir}/     - 所有文档和说明")
    print(f"  {src_dir}/      - 所有代码文件")
    print(f"  {exports_dir}/  - 导出的文章")
    print(f"  根目录/         - 配置文件和启动脚本")

if __name__ == "__main__":
    # 确认操作
    print("\n⚠️  警告：此操作会移动大量文件！")
    print("建议先备份项目或使用 git 管理")
    print()
    response = input("确认整理项目结构？(输入 yes 继续): ")
    
    if response.lower() == 'yes':
        organize_project()
    else:
        print("已取消")
