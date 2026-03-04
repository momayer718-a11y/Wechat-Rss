#!/usr/bin/env python3
"""
预览项目整理方案（不实际移动文件）
显示哪些文件会被移动到哪里
"""

import os
from pathlib import Path

# 定义分类规则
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
    # Git 相关
    '.gitignore',
    '.github',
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
    '完整流程.sh',
    # 数据目录
    'data',
    '.kiro',
    '.vscode',
    # 隐藏文件
    '.DS_Store',
    '__pycache__',
    # 新目录
    'docs',
    'src',
    'exports',
]

EXPORT_PATTERNS = [
    '文章',
    '文章_MD_PDF',
    '问题文章_PDF',
    '测试导出',
]

def should_keep_in_root(name):
    """判断文件是否应该保留在根目录"""
    return name in KEEP_IN_ROOT

def is_export_file(name):
    """判断是否是导出文件"""
    for pattern in EXPORT_PATTERNS:
        if pattern in name:
            return True
    return False

def is_doc_file(name):
    """判断是否是文档文件"""
    # Markdown 文件
    if name.endswith('.md'):
        return True
    # docs 目录
    if name == 'docs':
        return True
    return False

def preview_organization():
    """预览整理方案"""
    print("=" * 80)
    print("  预览项目整理方案")
    print("=" * 80)
    
    base_dir = "."
    
    # 分类统计
    docs_files = []
    src_files = []
    export_files = []
    root_files = []
    
    # 遍历当前目录
    for item in os.listdir(base_dir):
        # 跳过隐藏文件（除了特殊的）
        if item.startswith('.') and item not in ['.github', '.vscode', '.kiro']:
            continue
        
        item_path = os.path.join(base_dir, item)
        
        # 判断文件类型
        if should_keep_in_root(item):
            root_files.append(item)
        elif is_export_file(item):
            export_files.append(item)
        elif is_doc_file(item):
            docs_files.append(item)
        else:
            src_files.append(item)
    
    # 显示分类结果
    print("\n📁 根目录保留（配置和启动脚本）:")
    print("-" * 80)
    for item in sorted(root_files):
        item_type = "📂" if os.path.isdir(item) else "📄"
        print(f"  {item_type} {item}")
    print(f"\n  共 {len(root_files)} 个")
    
    print("\n📚 docs/ - 文档和说明:")
    print("-" * 80)
    for item in sorted(docs_files):
        item_type = "📂" if os.path.isdir(item) else "📄"
        print(f"  {item_type} {item}")
    print(f"\n  共 {len(docs_files)} 个")
    
    print("\n💻 src/ - 代码文件:")
    print("-" * 80)
    for item in sorted(src_files):
        item_type = "📂" if os.path.isdir(item) else "📄"
        print(f"  {item_type} {item}")
    print(f"\n  共 {len(src_files)} 个")
    
    print("\n📦 exports/ - 导出的文章:")
    print("-" * 80)
    for item in sorted(export_files):
        item_type = "📂" if os.path.isdir(item) else "📄"
        print(f"  {item_type} {item}")
    print(f"\n  共 {len(export_files)} 个")
    
    print("\n" + "=" * 80)
    print("整理后的目录结构:")
    print("=" * 80)
    print("""
we-mp-rss-main/
├── docs/              # 📚 所有文档和说明
│   ├── README_终端版.md
│   ├── 命令速查表.md
│   ├── 添加公众号解决方案.md
│   └── ...
│
├── src/               # 💻 所有代码文件
│   ├── core/
│   ├── apis/
│   ├── driver/
│   ├── jobs/
│   ├── tools/
│   └── ...
│
├── exports/           # 📦 导出的文章
│   ├── 文章/
│   ├── 文章_MD_PDF/
│   └── 问题文章_PDF/
│
├── data/              # 💾 数据库和缓存（保留在根目录）
├── config.yaml        # ⚙️ 配置文件
├── main.py            # 🚀 启动脚本
├── werss.py           # 🛠️ 命令行工具
└── requirements.txt   # 📋 依赖列表
    """)
    
    print("\n如果确认无误，运行以下命令执行整理:")
    print("  python3 整理项目结构.py")

if __name__ == "__main__":
    preview_organization()
