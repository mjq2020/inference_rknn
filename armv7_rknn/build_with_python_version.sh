#!/bin/bash

# 使用指定Python版本编译ARM版本的RKNN Python扩展

set -e

echo "=== RKNN Python扩展 - 多版本编译脚本 ==="
echo ""

# 检查参数
PYTHON_VERSION=${1:-3.11}  # 默认3.11

echo "目标Python版本: ${PYTHON_VERSION}"
echo ""

# 检查或创建对应版本的虚拟环境
VENV_DIR=".venv${PYTHON_VERSION//./}"  # 例如: .venv311

if [ ! -d "$VENV_DIR" ]; then
    echo "创建Python ${PYTHON_VERSION}虚拟环境..."
    uv venv --python ${PYTHON_VERSION} "$VENV_DIR"
    
    echo "安装依赖..."
    source "$VENV_DIR/bin/activate"
    uv pip install pybind11 numpy setuptools
else
    echo "使用现有虚拟环境: $VENV_DIR"
    source "$VENV_DIR/bin/activate"
fi

# 验证Python版本
ACTUAL_VERSION=$(python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "实际Python版本: $ACTUAL_VERSION"

if [ "$ACTUAL_VERSION" != "$PYTHON_VERSION" ]; then
    echo "警告: 请求的版本 $PYTHON_VERSION 与实际版本 $ACTUAL_VERSION 不匹配"
    echo "继续使用 $ACTUAL_VERSION"
fi

echo ""
echo "修补Python头文件..."
./patch_python_headers.sh

echo ""
echo "开始编译..."
rm -rf build/ *.so
export TARGET_ARCH=armv7l
python setup.py build_ext --inplace

echo ""
echo "=== 编译完成 ==="
echo ""

# 显示结果
if [ -f rknn_infer*.so ]; then
    echo "生成的文件:"
    ls -lh rknn_infer*.so
    echo ""
    echo "架构信息:"
    file rknn_infer*.so
    echo ""
    echo "✅ 编译成功！"
    echo ""
    echo "📤 部署到ARM设备（Python ${ACTUAL_VERSION}）:"
    echo "   scp rknn_infer*.so lib/librknnrt.so user@arm-device:/path/to/"
    echo ""
else
    echo "❌ 编译失败"
    exit 1
fi
