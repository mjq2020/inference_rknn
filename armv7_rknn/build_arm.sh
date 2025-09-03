#!/bin/bash

# ARM平台专用编译脚本

set -e

echo "=== ARM平台RKNN Python绑定编译 ==="

# 检查架构
ARCH=$(uname -m)
echo "当前架构: $ARCH"

if [[ "$ARCH" != "armv7l" ]]; then
    echo "警告: 当前不在ARMv7l平台上"
    echo "此脚本专为ARM平台设计"
    echo "是否继续? (y/N)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 激活conda环境
echo "激活roboflow环境..."
source ~/anaconda3/etc/profile.d/conda.sh
conda activate roboflow

# 安装依赖
echo "安装Python依赖..."
pip install pybind11 numpy opencv-python

# 编译
echo "开始编译..."
make clean
make python

# 测试
echo "测试模块导入..."
python -c "import rknn_infer; print('✓ 模块导入成功')"

echo "✓ ARM平台编译完成" 