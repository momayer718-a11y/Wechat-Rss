# WeChat RSS - 微信公众号文章采集系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

一个简单、高效的微信公众号文章采集、管理和导出工具。

## ✨ 特性

- 🔐 **极简授权** - 扫码即可，无需登录，15秒完成授权
- 📝 **智能采集** - 自动采集公众号文章，支持批量和增量采集
- 📦 **多格式导出** - 支持导出为 Markdown 和 PDF 格式
- 🎯 **命令行操作** - 简洁的CLI工具，操作便捷
- 💾 **本地存储** - 所有数据本地保存，隐私安全
- 🔄 **自动重试** - 采集失败自动重试，稳定可靠

## 📋 系统要求

- Python 3.8+
- macOS / Linux / Windows
- 8GB+ RAM 推荐

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/wechat-rss.git
cd wechat-rss
```

### 2. 安装依赖

```bash
pip3 install -r requirements.txt
playwright install firefox chromium
```

### 3. 授权

```bash
python3 werss.py /reauth
```

访问显示的链接，使用微信扫描二维码完成授权（约15-20秒）。

### 4. 添加公众号

```bash
python3 werss.py /add https://mp.weixin.qq.com/s/xxxxx
```

输入任意一篇该公众号的文章链接即可。

### 5. 采集文章

```bash
# 采集所有公众号（每个5篇）
python3 werss.py /caiji

# 采集指定公众号10篇
python3 werss.py /caiji 公众号名 10
```

### 6. 导出文章

```bash
python3 werss.py /export
```

文章将导出到 `exports/文章_MD_PDF/` 目录，按公众号分类。

## 📖 命令说明

```bash
python3 werss.py /reauth              # 重新授权（扫码）
python3 werss.py /auth                # 检查授权状态
python3 werss.py /add <文章链接>      # 添加公众号
python3 werss.py /list                # 查看公众号列表
python3 werss.py /caiji [名称] [数量] # 采集文章
python3 werss.py /export              # 导出文章
python3 werss.py /stat                # 查看统计信息
python3 werss.py /help                # 显示帮助
```

## 🔧 配置

编辑 `config.yaml` 文件可以修改：
- 数据库路径
- 导出目录
- 采集参数
- 浏览器设置

## 📁 项目结构

```
wechat-rss/
├── 授权服务器.py          # 授权服务器（端口 8888）
├── werss.py              # 命令行工具
├── config.yaml           # 配置文件
├── requirements.txt      # 依赖列表
├── src/                  # 源代码
│   ├── core/            # 核心模块
│   ├── driver/          # 浏览器驱动
│   │   └── wx_simple.py # 简化授权模块
│   ├── jobs/            # 任务模块
│   └── ...
└── data/                 # 数据目录
    ├── db.db            # SQLite数据库
    ├── wx.lic           # 授权文件
    └── cache/           # 缓存目录
```

## 🔐 授权说明

### 授权流程

1. 运行 `python3 werss.py /reauth`
2. 访问显示的链接（如：http://localhost:8888/auth/xxx）
3. 等待二维码生成（15-20秒）
4. 使用微信扫描二维码
5. 在微信中确认授权
6. 授权完成后按 `Ctrl+C` 停止服务器

### 授权特点

- ✅ **无需登录** - 直接访问链接即可看到二维码
- ✅ **自动生成** - 每次运行都会生成新的安全链接
- ✅ **简单快速** - 只需扫码，无需输入账号密码
- ✅ **有效期长** - 授权有效期约7天

## ❓ 常见问题

### 授权过期怎么办？

```bash
python3 werss.py /reauth
```

重新扫码授权即可。

### 采集失败怎么办？

1. 检查授权状态：`python3 werss.py /auth`
2. 如果授权过期，重新授权：`python3 werss.py /reauth`
3. 使用稳定采集脚本：`python3 src/稳定采集.py`

### 如何批量添加公众号？

可以使用 `src/` 目录下的辅助脚本：
- `简易添加公众号.py` - 交互式添加
- `智能添加公众号.py` - 智能识别

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源协议。

## ⚠️ 免责声明

本工具仅供学习和研究使用，请勿用于商业用途。使用本工具采集的内容版权归原作者所有，请遵守相关法律法规。

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者。

---

如果这个项目对你有帮助，请给个 ⭐️ Star 支持一下！
