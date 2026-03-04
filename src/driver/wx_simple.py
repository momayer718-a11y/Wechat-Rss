#!/usr/bin/env python3
"""
简化版微信授权模块 - 只保留二维码扫码授权功能
移除了复杂的token登录、账号切换等功能
"""

import os
import time
import re
from threading import Lock
from .playwright_driver import PlaywrightController
from .success import Success, getStatus, setStatus
from .store import Store
from .cookies import expire
from core.print import print_error, print_warning, print_info, print_success


class WxSimple:
    """简化版微信授权类 - 只支持二维码扫码授权"""
    
    # 类变量
    _haslogin = False
    SESSION = None
    HasCode = False
    isLOCK = False
    
    # 微信公众平台URL
    WX_LOGIN = "https://mp.weixin.qq.com/"
    WX_HOME = "https://mp.weixin.qq.com/cgi-bin/home"
    
    # 文件路径
    wx_login_url = "src/static/wx_qrcode.png"
    lock_file_path = "data/lock.lock"
    
    # 回调函数
    CallBack = None
    Notice = None
    
    # 线程锁
    _login_lock = Lock()
    
    def __init__(self):
        """初始化"""
        self.lock_path = os.path.dirname(self.lock_file_path)
        self.controller = PlaywrightController()
        
        # 确保目录存在
        if not os.path.exists(self.lock_path):
            os.makedirs(self.lock_path)
        
        # 清理旧文件
        self.Clean()
        self.release_lock()
    
    # ========================================================================
    # 核心授权方法
    # ========================================================================
    
    def GetCode(self, CallBack=None, Notice=None):
        """
        获取二维码并启动授权流程
        
        Args:
            CallBack: 授权成功后的回调函数
            Notice: 二维码生成后的通知函数
        
        Returns:
            dict: 包含二维码URL和状态的字典
        """
        self.Notice = Notice
        
        # 检查是否已有授权流程在运行
        if self.check_lock():
            print_warning("授权流程正在运行，请勿重复运行")
            return {
                "code": f"/static/wx_qrcode.png?t={time.time()}",
                "msg": "授权流程正在运行，请勿重复运行！"
            }
        
        # 清理旧文件
        self.Clean()
        
        # 启动授权线程
        print_info("启动授权流程...")
        from core.thread import ThreadManager
        self.thread = ThreadManager(target=self.wxLogin, args=(CallBack, True))
        self.thread.start()
        
        return self.QRcode()
    
    def QRcode(self):
        """
        返回二维码信息
        
        Returns:
            dict: 包含二维码URL和是否存在的字典
        """
        return {
            "code": f"/static/wx_qrcode.png?t={time.time()}",
            "is_exists": self.GetHasCode(),
        }
    
    def wxLogin(self, CallBack=None, NeedExit=True):
        """
        微信公众平台二维码扫码授权流程
        
        流程：
        1. 打开微信公众平台登录页
        2. 截取二维码并保存
        3. 等待用户扫码登录
        4. 获取登录后的cookie和token
        5. 保存授权信息
        
        Args:
            CallBack: 授权成功后的回调函数
            NeedExit: 是否在完成后退出浏览器
        
        Returns:
            dict: 授权信息（SESSION）
        """
        try:
            # 检查锁定状态
            if self.check_lock():
                print_warning("授权流程正在运行，请勿重复运行")
                return None
            
            # 设置锁定
            self.set_lock()
            
            # 重置登录状态
            with self._login_lock:
                self._haslogin = False
            
            # 清理资源
            self.cleanup_resources()
            
            # 初始化浏览器控制器
            self.controller = PlaywrightController()
            driver = self.controller
            
            # ============================================================
            # 步骤1: 启动浏览器并打开微信公众平台
            # ============================================================
            print_info("正在启动浏览器...")
            driver.start_browser()
            driver.open_url(self.WX_LOGIN, wait_until="domcontentloaded")
            page = driver.page
            
            # ============================================================
            # 步骤2: 等待二维码加载并截图保存
            # ============================================================
            print_info("正在加载二维码...")
            
            # 等待二维码元素出现
            qr_selector = ".login__type__container__scan__qrcode"
            try:
                page.wait_for_selector(qr_selector, timeout=10000)
                print_success("二维码元素已加载")
            except Exception as e:
                raise Exception(f"二维码元素加载失败: {e}")
            
            # 等待图片加载完成
            time.sleep(3)
            
            # 获取二维码元素
            qrcode = page.query_selector(qr_selector)
            if not qrcode:
                raise Exception("未找到二维码元素")
            
            # 检查二维码src属性
            code_src = qrcode.get_attribute("src")
            if not code_src:
                print_warning("二维码src为空，等待3秒后重试...")
                time.sleep(3)
                qrcode = page.query_selector(qr_selector)
                code_src = qrcode.get_attribute("src")
            
            # 截图保存二维码
            qrcode.screenshot(path=self.wx_login_url)
            print_success(f"二维码已保存: {self.wx_login_url}")
            
            # 验证文件
            if not os.path.exists(self.wx_login_url):
                raise Exception("二维码文件未生成")
            
            file_size = os.path.getsize(self.wx_login_url)
            if file_size <= 364:
                raise Exception(f"二维码文件太小: {file_size} 字节")
            
            print_info(f"二维码文件大小: {file_size} 字节")
            self.HasCode = True
            
            # 触发通知回调
            if self.Notice is not None:
                self.Notice()
            
            # ============================================================
            # 步骤3: 等待用户扫码登录
            # ============================================================
            print_info("等待扫码登录...")
            print_info("请使用微信扫描二维码完成授权")
            
            # 监听页面导航事件
            def handle_frame_navigated(frame):
                current_url = frame.url
                if self.WX_HOME in current_url:
                    print_success("检测到登录成功，正在获取授权信息...")
            
            page.on('framenavigated', handle_frame_navigated)
            
            # 等待导航到首页（最多60秒）
            page.wait_for_event("framenavigated", timeout=60 * 1000)
            
            # ============================================================
            # 步骤4: 获取授权信息
            # ============================================================
            print_info("正在获取授权信息...")
            
            # 设置登录状态
            with self._login_lock:
                self._haslogin = True
            setStatus(True)
            
            # 保存回调函数
            self.CallBack = CallBack
            
            # 调用成功回调
            self.Call_Success()
            
            print_success("授权完成！")
            
        except Exception as e:
            if "Timeout" in str(e):
                print_warning("扫码登录超时（60秒），请重新运行授权流程")
            else:
                print_error(f"授权失败: {str(e)}")
            
            self.SESSION = None
            return self.SESSION
            
        finally:
            # 释放锁定
            self.release_lock()
            
            # 清理资源
            if NeedExit:
                self.Clean()
                self.Close()
        
        return self.SESSION
    
    # ========================================================================
    # 辅助方法
    # ========================================================================
    
    def Call_Success(self):
        """
        处理授权成功后的逻辑
        - 提取token
        - 获取cookies
        - 保存授权信息
        - 调用回调函数
        """
        if not hasattr(self, 'controller') or self.controller is None:
            print_error("浏览器控制器未初始化")
            return None
        
        # 提取token
        token = self.extract_token_from_requests()
        if not token:
            print_warning("未能提取到token")
        
        # 获取cookies
        cookies = self.controller.get_cookies()
        
        # 格式化授权信息
        self.SESSION = self.format_token(cookies, str(token))
        
        # 更新登录状态
        with self._login_lock:
            self._haslogin = False if self.SESSION["expiry"] is None else True
        
        # 保存cookies
        if self._haslogin:
            Store.save(cookies)
            print_success("授权信息已保存")
            
            # 显示过期时间
            if self.SESSION.get("expiry"):
                expiry_info = self.SESSION["expiry"]
                print_info(f"授权有效期至: {expiry_info.get('expiry_time', 'N/A')}")
        else:
            print_warning("授权信息无效")
        
        # 调用回调函数
        if self.CallBack is not None:
            self.CallBack(self.SESSION, None)
        
        return self.SESSION
    
    def extract_token_from_requests(self):
        """
        从页面中提取token
        
        Returns:
            str: token值，如果未找到则返回None
        """
        try:
            if not self.controller or not self.controller.page:
                return None
            
            page = self.controller.page
            
            # 方法1: 从URL中提取
            current_url = page.url
            token_match = re.search(r'token=([^&]+)', current_url)
            if token_match:
                return token_match.group(1)
            
            # 方法2: 从localStorage获取
            token = page.evaluate("() => localStorage.getItem('token')")
            if token:
                return token
            
            # 方法3: 从sessionStorage获取
            token = page.evaluate("() => sessionStorage.getItem('token')")
            if token:
                return token
            
            # 方法4: 从cookie获取
            cookies = page.context.cookies()
            for cookie in cookies:
                if 'token' in cookie['name'].lower():
                    return cookie['value']
            
            return None
            
        except Exception as e:
            print_error(f"提取token失败: {str(e)}")
            return None
    
    def format_token(self, cookies: list, token: str = ""):
        """
        格式化授权信息
        
        Args:
            cookies: cookie列表
            token: token值
        
        Returns:
            dict: 格式化后的授权信息
        """
        cookies_str = ""
        for cookie in cookies:
            cookies_str += f"{cookie['name']}={cookie['value']}; "
            if 'token' in cookie['name'].lower():
                token = token or cookie['value']
        
        # 计算cookie有效期
        cookie_expiry = expire(cookies)
        
        return {
            'cookies': cookies,
            'cookies_str': cookies_str,
            'token': token,
            'wx_login_url': self.wx_login_url,
            'expiry': cookie_expiry
        }
    
    # ========================================================================
    # 状态管理方法
    # ========================================================================
    
    def GetHasCode(self):
        """检查二维码文件是否存在"""
        return os.path.exists(self.wx_login_url)
    
    def HasLogin(self):
        """检查是否已登录"""
        with self._login_lock:
            return self._haslogin
    
    def check_lock(self):
        """检查锁定状态"""
        time.sleep(1)
        return os.path.exists(self.lock_file_path) or self.GetHasCode()
    
    def set_lock(self):
        """创建锁定文件"""
        with open(self.lock_file_path, 'w') as f:
            f.write(str(time.time()))
        self.isLOCK = True
    
    def release_lock(self):
        """删除锁定文件"""
        try:
            os.remove(self.lock_file_path)
            self.isLOCK = False
        except:
            pass
    
    # ========================================================================
    # 清理方法
    # ========================================================================
    
    def Clean(self):
        """清理二维码文件"""
        try:
            if os.path.exists(self.wx_login_url):
                os.remove(self.wx_login_url)
        except:
            pass
    
    def cleanup_resources(self):
        """清理所有相关资源"""
        try:
            # 清理临时文件
            self.Clean()
            
            # 重置状态
            with self._login_lock:
                self._haslogin = False
                self.HasCode = False
            
            print_info("资源清理完成")
            return True
        except Exception as e:
            print_error(f"资源清理失败: {str(e)}")
            return False
    
    def Close(self):
        """关闭浏览器"""
        try:
            if hasattr(self, 'controller') and self.controller is not None:
                self.controller.Close()
                return True
        except Exception as e:
            print_warning(f"关闭浏览器失败: {str(e)}")
        return False


# ============================================================================
# 全局实例和便捷函数
# ============================================================================

# 为了兼容性，创建Wx别名
Wx = WxSimple
WX_API = WxSimple()


def GetCode(CallBack=None, NeedExit=True):
    """
    便捷函数：获取二维码并启动授权流程
    
    Args:
        CallBack: 授权成功后的回调函数
        NeedExit: 是否在完成后退出浏览器
    
    Returns:
        dict: 包含二维码URL和状态的字典
    """
    return WX_API.GetCode(CallBack, NeedExit=NeedExit)


def Token(callback=None, isClose=True):
    """
    便捷函数：使用已保存的token登录（简化版不支持）
    
    注意：简化版只支持二维码扫码授权，不支持token登录
    """
    print_warning("简化版不支持token登录，请使用二维码扫码授权")
    return None
