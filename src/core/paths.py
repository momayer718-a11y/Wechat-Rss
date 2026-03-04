#!/usr/bin/env python3
"""
路径配置模块 - 统一管理所有项目路径
确保所有脚本使用一致的路径配置
"""

import os
from pathlib import Path

# ============================================================================
# 项目根目录
# ============================================================================

def get_project_root():
    """
    获取项目根目录
    无论从哪里调用，都返回正确的项目根目录
    """
    # 当前文件是 src/core/paths.py
    current_file = Path(__file__).resolve()
    # 向上两级到达项目根目录
    project_root = current_file.parent.parent.parent
    return project_root

# 项目根目录
PROJECT_ROOT = get_project_root()

# ============================================================================
# 主要目录
# ============================================================================

# 源代码目录
SRC_DIR = PROJECT_ROOT / "src"

# 文档目录
DOCS_DIR = PROJECT_ROOT / "docs"

# 导出目录
EXPORTS_DIR = PROJECT_ROOT / "exports"

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"

# 静态文件目录
STATIC_DIR = SRC_DIR / "static"

# ============================================================================
# 数据文件
# ============================================================================

# 数据库文件
DATABASE_FILE = DATA_DIR / "db.db"

# 授权文件
LICENSE_FILE = DATA_DIR / "wx.lic"

# 缓存目录
CACHE_DIR = DATA_DIR / "cache"

# ============================================================================
# 导出路径
# ============================================================================

# Markdown + PDF 导出目录
EXPORT_MD_PDF_DIR = EXPORTS_DIR / "文章_MD_PDF"

# HTML 导出目录
EXPORT_HTML_DIR = EXPORTS_DIR / "文章_HTML"

# 带图片导出目录
EXPORT_WITH_IMAGES_DIR = EXPORTS_DIR / "文章_带图片"

# ============================================================================
# 配置文件
# ============================================================================

# 主配置文件
CONFIG_FILE = PROJECT_ROOT / "config.yaml"

# 示例配置文件
CONFIG_EXAMPLE_FILE = PROJECT_ROOT / "config.example.yaml"

# ============================================================================
# 静态资源
# ============================================================================

# 二维码文件
QR_CODE_FILE = STATIC_DIR / "wx_qrcode.png"

# 二维码URL路径（Web访问）
QR_CODE_URL = "/static/wx_qrcode.png"

# ============================================================================
# 脚本路径
# ============================================================================

# 主程序
MAIN_SCRIPT = PROJECT_ROOT / "main.py"

# Web服务
WEB_SCRIPT = PROJECT_ROOT / "web.py"

# 命令行工具
WERSS_SCRIPT = PROJECT_ROOT / "werss.py"

# 稳定采集脚本
STABLE_FETCH_SCRIPT = SRC_DIR / "稳定采集.py"

# 添加公众号脚本
ADD_MP_SCRIPT = SRC_DIR / "add_mp_by_article.py"

# 导出脚本
EXPORT_MD_PDF_SCRIPT = SRC_DIR / "export_articles_md_pdf.py"
EXPORT_WITH_IMAGES_SCRIPT = SRC_DIR / "export_articles_with_images.py"

# ============================================================================
# 工具函数
# ============================================================================

def ensure_dir(path):
    """
    确保目录存在，不存在则创建
    
    Args:
        path: 目录路径（Path对象或字符串）
    
    Returns:
        Path: 目录路径对象
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path

def get_export_dir(export_type="md_pdf"):
    """
    获取导出目录，自动创建
    
    Args:
        export_type: 导出类型 (md_pdf, html, with_images)
    
    Returns:
        Path: 导出目录路径
    """
    export_dirs = {
        "md_pdf": EXPORT_MD_PDF_DIR,
        "html": EXPORT_HTML_DIR,
        "with_images": EXPORT_WITH_IMAGES_DIR,
    }
    
    export_dir = export_dirs.get(export_type, EXPORT_MD_PDF_DIR)
    return ensure_dir(export_dir)

def get_mp_export_dir(mp_name, export_type="md_pdf"):
    """
    获取公众号导出目录
    
    Args:
        mp_name: 公众号名称
        export_type: 导出类型
    
    Returns:
        Path: 公众号导出目录路径
    """
    base_dir = get_export_dir(export_type)
    mp_dir = base_dir / mp_name
    return ensure_dir(mp_dir)

def get_relative_path(path, base=None):
    """
    获取相对于项目根目录的相对路径
    
    Args:
        path: 绝对路径或相对路径
        base: 基准目录（默认为项目根目录）
    
    Returns:
        str: 相对路径字符串
    """
    path = Path(path).resolve()
    base = Path(base).resolve() if base else PROJECT_ROOT
    
    try:
        return str(path.relative_to(base))
    except ValueError:
        # 如果不在同一个根目录下，返回绝对路径
        return str(path)

def init_project_dirs():
    """
    初始化项目所需的所有目录
    """
    dirs_to_create = [
        DATA_DIR,
        CACHE_DIR,
        EXPORTS_DIR,
        STATIC_DIR,
    ]
    
    for dir_path in dirs_to_create:
        ensure_dir(dir_path)
    
    return True

# ============================================================================
# 路径验证
# ============================================================================

def validate_paths():
    """
    验证关键路径是否存在
    
    Returns:
        dict: 验证结果
    """
    results = {
        "project_root": PROJECT_ROOT.exists(),
        "src_dir": SRC_DIR.exists(),
        "data_dir": DATA_DIR.exists(),
        "config_file": CONFIG_FILE.exists(),
        "database_file": DATABASE_FILE.exists(),
    }
    
    return results

def print_paths():
    """
    打印所有路径配置（用于调试）
    """
    print("=" * 70)
    print("  项目路径配置")
    print("=" * 70)
    print(f"\n项目根目录: {PROJECT_ROOT}")
    print(f"\n主要目录:")
    print(f"  源代码: {SRC_DIR}")
    print(f"  文档: {DOCS_DIR}")
    print(f"  导出: {EXPORTS_DIR}")
    print(f"  数据: {DATA_DIR}")
    print(f"  静态: {STATIC_DIR}")
    print(f"\n数据文件:")
    print(f"  数据库: {DATABASE_FILE}")
    print(f"  授权: {LICENSE_FILE}")
    print(f"  缓存: {CACHE_DIR}")
    print(f"\n配置文件:")
    print(f"  配置: {CONFIG_FILE}")
    print(f"  示例: {CONFIG_EXAMPLE_FILE}")
    print(f"\n导出目录:")
    print(f"  MD+PDF: {EXPORT_MD_PDF_DIR}")
    print(f"  HTML: {EXPORT_HTML_DIR}")
    print(f"  带图片: {EXPORT_WITH_IMAGES_DIR}")
    print(f"\n静态资源:")
    print(f"  二维码: {QR_CODE_FILE}")
    print(f"  二维码URL: {QR_CODE_URL}")
    print("\n" + "=" * 70)

# ============================================================================
# 自动初始化
# ============================================================================

# 在模块导入时自动初始化目录
try:
    init_project_dirs()
except Exception as e:
    print(f"警告: 初始化项目目录失败: {e}")

# ============================================================================
# 使用示例
# ============================================================================

if __name__ == "__main__":
    # 打印所有路径
    print_paths()
    
    # 验证路径
    print("\n路径验证:")
    results = validate_paths()
    for key, exists in results.items():
        status = "✓" if exists else "✗"
        print(f"  {status} {key}: {exists}")
    
    # 测试导出目录创建
    print("\n测试导出目录:")
    test_mp_dir = get_mp_export_dir("测试公众号", "md_pdf")
    print(f"  创建目录: {test_mp_dir}")
    print(f"  相对路径: {get_relative_path(test_mp_dir)}")
