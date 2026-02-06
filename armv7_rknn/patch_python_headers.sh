#!/bin/bash

# 为ARM交叉编译临时修补Python头文件

# 自动检测当前Python的include路径
PYTHON_INCLUDE=$(python -c "import sysconfig; print(sysconfig.get_path('include'))" 2>/dev/null)

if [ -z "$PYTHON_INCLUDE" ] || [ ! -d "$PYTHON_INCLUDE" ]; then
    echo "错误: 无法找到Python头文件目录"
    echo "请确保Python已正确安装并激活了虚拟环境"
    exit 1
fi

echo "检测到Python头文件目录: $PYTHON_INCLUDE"
PYTHON_VERSION=$(python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Python版本: $PYTHON_VERSION"

TEMP_INCLUDE="./temp_python_include"

echo "创建临时Python头文件目录..."
rm -rf "$TEMP_INCLUDE"
mkdir -p "$TEMP_INCLUDE"

# 复制所有Python头文件
cp -r "$PYTHON_INCLUDE"/* "$TEMP_INCLUDE/"

echo "修补pyconfig.h..."
# 修改SIZEOF_LONG从8改为4
sed -i 's/#define SIZEOF_LONG 8/#define SIZEOF_LONG 4/' "$TEMP_INCLUDE/pyconfig.h"
sed -i 's/#define SIZEOF_VOID_P 8/#define SIZEOF_VOID_P 4/' "$TEMP_INCLUDE/pyconfig.h"
sed -i 's/#define SIZEOF_SIZE_T 8/#define SIZEOF_SIZE_T 4/' "$TEMP_INCLUDE/pyconfig.h"

echo "修补pyport.h..."
# 注释掉LONG_BIT错误检查
sed -i '/#error "LONG_BIT definition appears wrong/s/^/#warning DISABLED: /' "$TEMP_INCLUDE/pyport.h"

echo "Python头文件已修补到: $TEMP_INCLUDE"
echo "请使用 -I$PWD/$TEMP_INCLUDE 替代原来的Python include路径"
