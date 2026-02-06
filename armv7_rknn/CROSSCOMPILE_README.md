# ARM交叉编译说明

## 问题描述

在x86_64平台上为ARMv7交叉编译Python扩展时，会遇到以下错误：

```
error: #error "LONG_BIT definition appears wrong for platform (bad gcc/glibc config?)."
```

## 问题根源

- Python的`pyconfig.h`定义了`SIZEOF_LONG=8`（x86_64平台）
- ARM平台的`limits.h`定义了`LONG_BIT=32`（32位）
- Python的`pyport.h`检查：`LONG_BIT != 8 * SIZEOF_LONG`
- 结果：`32 != 8 * 8 = 64`，编译失败

## 解决方案

我们采用了以下方案来解决这个问题：

### 1. 修补Python头文件（patch_python_headers.sh）

创建一个临时的Python头文件副本，并修改其中的平台相关定义：
- 将`SIZEOF_LONG`从8改为4
- 将`SIZEOF_VOID_P`从8改为4  
- 将`SIZEOF_SIZE_T`从8改为4
- 注释掉`pyport.h`中的LONG_BIT检查

### 2. 修改编译配置（setup.py）

- 在ARM交叉编译时自动使用修补后的头文件
- 添加ARM特定的编译选项（`-march=armv7-a`, `-mfpu=neon`等）
- 定义必要的预处理器宏来标识ARM平台

### 3. 交叉编译修复头文件（cross_compile_fix.h）

提供了一个在编译时最先包含的头文件，确保：
- 清除x86_64相关的宏定义
- 设置ARM平台标识
- 定义正确的WORDSIZE

## 使用方法

### 方法1：使用build.sh脚本（推荐）

```bash
export TARGET_ARCH=armv7l
./build.sh
```

脚本会自动：
1. 检测交叉编译环境
2. 修补Python头文件
3. 执行编译

### 方法2：手动编译

```bash
# 1. 修补Python头文件
./patch_python_headers.sh

# 2. 编译
export TARGET_ARCH=armv7l
python setup.py build_ext --inplace
```

## 验证编译结果

```bash
# 查看生成的文件
ls -la rknn_infer*.so

# 验证架构
file rknn_infer*.so
# 应该显示：ELF 32-bit LSB shared object, ARM, EABI5 version 1
```

## 注意事项

1. **修补的头文件仅用于编译**：生成的二进制文件应该在ARM平台上使用原生Python运行。

2. **依赖项**：确保安装了必要的依赖：
   - ARM交叉编译工具链
   - pybind11
   - numpy

3. **清理**：编译完成后可以删除`temp_python_include`目录，但下次编译前需要重新运行`patch_python_headers.sh`。

## 文件说明

- `patch_python_headers.sh` - 修补Python头文件的脚本
- `cross_compile_fix.h` - 交叉编译修复头文件
- `pyconfig.h` - Python配置包装头文件（已弃用）
- `pyport.h` - Python移植层包装头文件（已弃用）
- `temp_python_include/` - 修补后的Python头文件临时目录

## 技术细节

此解决方案基于以下技术：

1. **头文件修补**：通过sed命令修改Python配置头文件中的平台相关定义
2. **包含路径优先级**：将修补后的头文件目录放在包含路径的前面
3. **预处理器宏**：使用`-D`和`-U`选项来控制平台宏定义
4. **编译器选项**：添加ARM特定的机器码生成选项

## 参考

- Python Issue: https://bugs.python.org/issue1080
- GCC Cross-compilation: https://gcc.gnu.org/onlinedocs/gcc/Cross-compilation.html
