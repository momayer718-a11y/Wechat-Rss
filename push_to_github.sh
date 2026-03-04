#!/bin/bash

echo "正在推送到 GitHub..."
echo ""

# 设置 Git 配置
git config user.name "momayer718-a11y"
git config user.email "momayer718@Gmail.com"

# 检查远程仓库
echo "检查远程仓库配置..."
git remote -v

echo ""
echo "开始推送..."
echo "如果提示输入密码，请使用你的 Personal Access Token"
echo ""

# 推送
GIT_CURL_VERBOSE=1 git push -u origin main

echo ""
echo "推送完成！"
