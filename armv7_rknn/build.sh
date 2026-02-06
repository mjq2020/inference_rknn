#!/bin/bash

# RKNN Python绑定编译脚本

set -e  # 遇到错误时退出

echo "=== RKNN Python绑定编译脚本 ==="

# 检测当前架构
CURRENT_ARCH=$(uname -m)
TARGET_ARCH=${TARGET_ARCH:-$CURRENT_ARCH}

echo "当前架构: $CURRENT_ARCH"
echo "目标架构: $TARGET_ARCH"

# 检查是否需要交叉编译
if [[ "$CURRENT_ARCH" != "armv7l" && "$TARGET_ARCH" == "armv7l" ]]; then
    echo "检测到需要交叉编译到ARM平台"
    
    # 检查交叉编译工具链
    if ! command -v /home/dq/github/RV1126B_Linux_IPC_SDK/tools/linux/toolchain/arm-rockchip1240-linux-gnueabihf/bin/arm-rockchip1240-linux-gnueabihf-g++ &> /dev/null; then
        echo "错误: 未找到ARM交叉编译工具链"
        echo "请安装: sudo apt-get install gcc-arm-linux-gnueabihf g++-arm-linux-gnueabihf"
        exit 1
    fi
    
    export ARM_CXX=/home/dq/github/RV1126B_Linux_IPC_SDK/tools/linux/toolchain/arm-rockchip1240-linux-gnueabihf/bin/arm-rockchip1240-linux-gnueabihf-g++
    echo "使用交叉编译器: $ARM_CXX"
fi

# 检查conda环境
if [[ "$CONDA_DEFAULT_ENV" != "roboflow" ]]; then
    echo "警告: 当前不在roboflow conda环境中"
    echo "请激活conda环境: conda activate roboflow"
    echo "是否继续? (y/N)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查必要的依赖
echo "检查依赖..."

# 检查pybind11
python -c "import pybind11" 2>/dev/null || {
    echo "安装pybind11..."
    pip install pybind11
}

# 检查numpy
python -c "import numpy" 2>/dev/null || {
    echo "安装numpy..."
    pip install numpy
}

# 检查opencv-python (可选)
python -c "import cv2" 2>/dev/null || {
    echo "警告: opencv-python未安装，图像预处理功能可能受限"
    echo "如需安装: pip install opencv-python"
}

echo "✓ 依赖检查完成"

# 检查RKNN库文件
if [ ! -f "lib/librknnrt.so" ]; then
    echo "错误: 未找到librknnrt.so库文件"
    echo "请确保lib/librknnrt.so文件存在"
    exit 1
fi

# 显示库文件信息
echo "RKNN库文件信息:"
file lib/librknnrt.so

# ARM交叉编译：修补Python头文件
if [[ "$CURRENT_ARCH" != "armv7l" && "$TARGET_ARCH" == "armv7l" ]]; then
    echo "修补Python头文件以支持交叉编译..."
    ./patch_python_headers.sh
fi

# 清理之前的编译文件
echo "清理之前的编译文件..."
make clean

# 编译Python扩展
echo "编译Python扩展..."
if [[ "$CURRENT_ARCH" != "armv7l" && "$TARGET_ARCH" == "armv7l" ]]; then
    echo "进行交叉编译..."
    export TARGET_ARCH=armv7l
fi

make python

# 检查编译结果
if [ -f rknn_infer*.so ]; then
    echo "✓ Python扩展编译成功"
    ls -la rknn_infer*.so
    
    # 显示编译的库文件架构信息
    echo "编译的Python扩展架构信息:"
    file rknn_infer*.so
    
    # 如果是交叉编译，显示依赖信息
    if [[ "$CURRENT_ARCH" != "$TARGET_ARCH" ]]; then
        echo ""
        echo "动态库依赖检查:"
        readelf -d rknn_infer*.so | grep NEEDED || true
        echo ""
        echo "注意：请确保ARM设备上有以下库："
        echo "  - librknnrt.so（在lib/目录）"
        echo "  - ARM标准库（通常已预装）"
    fi
else
    echo "✗ Python扩展编译失败"
    exit 1
fi

# 如果在相同架构上编译，测试导入
if [[ "$CURRENT_ARCH" == "$TARGET_ARCH" ]]; then
    echo "测试模块导入..."
    python -c "import rknn_infer; print('✓ 模块导入成功')" || {
        echo "✗ 模块导入失败"
        exit 1
    }
else
    echo "跳过模块导入测试 (交叉编译)"
fi

echo ""
echo "=== 编译完成 ==="
echo "使用方法:"
echo "1. 测试推理: python test_python.py <model_path>"
echo "2. 使用示例: python example_usage.py <model_path> [image_path]"
echo "3. 在Python中使用:"
echo "   import rknn_infer"
echo "   infer = rknn_infer.RKNNInfer('model.rknn')"
echo "   output = infer.run(input_array)"

if [[ "$CURRENT_ARCH" != "$TARGET_ARCH" ]]; then
    echo ""
    echo "=========================================="
    echo "交叉编译完成！"
    echo "=========================================="
    echo ""
    echo "📦 生成的文件:"
    ls -lh rknn_infer*.so
    echo ""
    echo "📤 部署到ARM设备:"
    echo "   1. 复制文件到ARM设备:"
    echo "      scp rknn_infer*.so lib/librknnrt.so user@arm-device:/path/to/"
    echo ""
    echo "   2. 在ARM设备上测试:"
    echo "      python3 test_import_arm.py"
    echo ""
    echo "   详细部署指南请查看: DEPLOY_TO_ARM.md"
    echo ""
fi 