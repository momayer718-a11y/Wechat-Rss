#!/usr/bin/env python3
"""
极简授权服务器 - 只显示二维码，无需登录
"""

import sys
import os
import time
import secrets
from pathlib import Path

sys.path.insert(0, 'src')

from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from driver.wx_simple import WX_API

# 创建FastAPI应用
app = FastAPI(title="微信授权")

# 生成随机授权token（用于URL安全）
AUTH_TOKEN = secrets.token_urlsafe(32)
AUTH_URL = f"http://localhost:8888/auth/{AUTH_TOKEN}"

# 授权状态
auth_status = {
    "qr_generated": False,
    "auth_completed": False,
    "message": "等待生成二维码..."
}

# 挂载静态文件
app.mount("/static", StaticFiles(directory="src/static"), name="static")


@app.get("/auth/{token}", response_class=HTMLResponse)
async def show_qr_code(token: str):
    """显示二维码页面"""
    
    if token != AUTH_TOKEN:
        return HTMLResponse(content="<h1>无效的授权链接</h1>", status_code=403)
    
    html_content = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>微信公众号授权</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            max-width: 500px;
            width: 100%;
            text-align: center;
        }
        
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }
        
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        
        .qr-container {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 30px;
            margin: 20px 0;
            min-height: 300px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }
        
        #qrcode {
            max-width: 280px;
            width: 100%;
            height: auto;
            border-radius: 10px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }
        
        .loading {
            display: inline-block;
            width: 50px;
            height: 50px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .status {
            margin-top: 20px;
            padding: 15px;
            border-radius: 10px;
            font-size: 14px;
        }
        
        .status.loading {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }
        
        .status.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        
        .status.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        .instructions {
            margin-top: 20px;
            padding: 20px;
            background: #e7f3ff;
            border-radius: 10px;
            text-align: left;
        }
        
        .instructions h3 {
            color: #0066cc;
            margin-bottom: 10px;
            font-size: 16px;
        }
        
        .instructions ol {
            margin-left: 20px;
            color: #333;
            line-height: 1.8;
        }
        
        .instructions li {
            margin-bottom: 8px;
        }
        
        .footer {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            color: #999;
            font-size: 12px;
        }
        
        .icon {
            font-size: 48px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="icon">📱</div>
        <h1>微信公众号授权</h1>
        <p class="subtitle">请使用微信扫描下方二维码完成授权</p>
        
        <div class="qr-container">
            <div id="loading" class="loading"></div>
            <img id="qrcode" style="display: none;" />
            <div id="status" class="status loading">正在生成二维码，请稍候...</div>
        </div>
        
        <div class="instructions">
            <h3>📋 授权步骤</h3>
            <ol>
                <li>等待二维码生成（约15-20秒）</li>
                <li>打开微信，点击"扫一扫"</li>
                <li>扫描上方二维码</li>
                <li>在微信中确认授权</li>
                <li>授权完成后可关闭此页面</li>
            </ol>
        </div>
        
        <div class="footer">
            授权有效期：7天 | 过期后需重新授权
        </div>
    </div>
    
    <script>
        let checkCount = 0;
        const maxChecks = 60; // 最多检查60次（60秒）
        
        function checkQRCode() {
            checkCount++;
            
            fetch('/qr-status')
                .then(response => response.json())
                .then(data => {
                    const loading = document.getElementById('loading');
                    const qrcode = document.getElementById('qrcode');
                    const status = document.getElementById('status');
                    
                    if (data.qr_generated) {
                        // 二维码已生成
                        loading.style.display = 'none';
                        qrcode.src = '/static/wx_qrcode.png?t=' + new Date().getTime();
                        qrcode.style.display = 'block';
                        status.className = 'status loading';
                        status.textContent = '✓ 二维码已生成，请使用微信扫描';
                        
                        // 继续检查授权状态
                        if (!data.auth_completed) {
                            setTimeout(checkQRCode, 2000);
                        }
                    } else if (data.auth_completed) {
                        // 授权完成
                        status.className = 'status success';
                        status.textContent = '✓ 授权成功！有效期至 ' + data.expiry_time;
                        
                        // 3秒后自动关闭提示
                        setTimeout(() => {
                            status.textContent += ' | 可以关闭此页面了';
                        }, 3000);
                    } else {
                        // 继续等待
                        if (checkCount < maxChecks) {
                            setTimeout(checkQRCode, 1000);
                        } else {
                            status.className = 'status error';
                            status.textContent = '✗ 二维码生成超时，请刷新页面重试';
                            loading.style.display = 'none';
                        }
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    if (checkCount < maxChecks) {
                        setTimeout(checkQRCode, 1000);
                    }
                });
        }
        
        // 页面加载后开始检查
        window.onload = function() {
            // 触发二维码生成
            fetch('/generate-qr', {method: 'POST'})
                .then(() => {
                    checkQRCode();
                })
                .catch(error => {
                    console.error('Error:', error);
                    document.getElementById('status').className = 'status error';
                    document.getElementById('status').textContent = '✗ 启动授权失败，请刷新页面重试';
                    document.getElementById('loading').style.display = 'none';
                });
        };
    </script>
</body>
</html>
    """
    
    return HTMLResponse(content=html_content)


@app.post("/generate-qr")
async def generate_qr():
    """生成二维码"""
    
    if auth_status["qr_generated"]:
        return {"status": "already_generated"}
    
    def on_auth_success(session, ext_data):
        """授权成功回调"""
        auth_status["auth_completed"] = True
        auth_status["message"] = "授权成功"
        if session and session.get("expiry"):
            auth_status["expiry_time"] = session["expiry"].get("expiry_time", "")
        print("\n✓ 授权成功！")
        print(f"Token: {session.get('token', 'N/A')}")
        print(f"有效期: {auth_status.get('expiry_time', 'N/A')}")
    
    # 启动授权流程
    try:
        result = WX_API.GetCode(CallBack=on_auth_success)
        auth_status["qr_generated"] = True
        auth_status["message"] = "二维码已生成"
        return {"status": "success", "message": "二维码生成中..."}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/qr-status")
async def qr_status():
    """获取二维码状态"""
    return {
        "qr_generated": auth_status["qr_generated"],
        "auth_completed": auth_status["auth_completed"],
        "message": auth_status["message"],
        "expiry_time": auth_status.get("expiry_time", "")
    }


@app.get("/")
async def root():
    """根路径重定向"""
    return HTMLResponse(content=f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>授权服务器</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            background: #f5f5f5;
        }}
        .box {{
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}
        h1 {{ color: #333; }}
        .url {{
            background: #f0f0f0;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            word-break: break-all;
            font-family: monospace;
        }}
        a {{
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 12px 30px;
            border-radius: 5px;
            text-decoration: none;
            margin-top: 20px;
        }}
        a:hover {{
            background: #5568d3;
        }}
    </style>
</head>
<body>
    <div class="box">
        <h1>🔐 微信授权服务器</h1>
        <p>请访问以下链接进行授权：</p>
        <div class="url">{AUTH_URL}</div>
        <a href="/auth/{AUTH_TOKEN}">点击授权</a>
    </div>
</body>
</html>
    """)


def main():
    """启动授权服务器"""
    print("=" * 70)
    print("  微信公众号授权服务器")
    print("=" * 70)
    print()
    print("授权链接:")
    print(f"  {AUTH_URL}")
    print()
    print("说明:")
    print("  1. 访问上述链接")
    print("  2. 等待二维码生成（15-20秒）")
    print("  3. 使用微信扫描二维码")
    print("  4. 确认授权")
    print("  5. 授权完成后按 Ctrl+C 停止服务器")
    print()
    print("=" * 70)
    print()
    
    # 启动服务器
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8888,
        log_level="warning"
    )


if __name__ == "__main__":
    main()
