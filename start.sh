#!/bin/bash

# 家庭智能中心 - 快速启动脚本

echo "=========================================================="
echo "     Home Intelligence Center - 家庭智能中心"
echo "=========================================================="
echo ""

# 检查Python版本
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "Python版本: $python_version"

# 检查是否已安装
if ! python -c "import home_intelligence_center" 2>/dev/null; then
    echo "❌ 家庭智能中心未安装"
    echo "请先运行: pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl"
    exit 1
fi

echo "✅ 家庭智能中心已安装"
echo ""

# 检查配置文件
config_dir="$HOME/.home-intelligence-center/config"
if [ ! -d "$config_dir" ]; then
    echo "⚠️  配置目录不存在，首次启动将自动创建"
    echo "配置目录: $config_dir"
else
    echo "✅ 配置目录存在: $config_dir"
fi

echo ""
echo "=========================================================="
echo "正在启动服务..."
echo "=========================================================="

# 启动服务
python -m src.api.main

# 如果服务异常退出
echo ""
echo "=========================================================="
echo "服务已停止"
echo "=========================================================="
