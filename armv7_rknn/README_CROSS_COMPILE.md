# ARMv7l交叉编译完全指南

## 🎯 快速开始

### 一键编译（推荐）

```bash
cd /home/dq/tmp/inference_rknn/armv7_rknn
export TARGET_ARCH=armv7l
./build.sh
```

输入 `y` 继续，脚本会自动：
1. ✅ 修补Python头文件
2. ✅ 配置交叉编译环境
3. ✅ 编译ARM版本的Python扩展
4. ✅ 生成正确的文件名

### 手动编译

```bash
# 1. 修补Python头文件（首次需要）
./patch_python_headers.sh

# 2. 编译
export TARGET_ARCH=armv7l
python setup.py build_ext --inplace

# 3. 验证
file rknn_infer*.so
```

## 📝 编译产物

编译成功后会生成：

```
rknn_infer.cpython-310-arm-linux-gnueabihf.so  (200KB)
├─ 架构: ELF 32-bit ARM
├─ ABI: EABI5 (硬浮点)
└─ 依赖: librknnrt.so + ARM标准库
```

## 🔍 问题诊断

### 编译时的问题已解决 ✅

1. ~~LONG_BIT冲突~~ → 使用修补的Python头文件
2. ~~文件名错误（x86_64）~~ → 自定义build_ext类
3. ~~链接x86_64 Python库~~ → 使用`--unresolved-symbols=ignore-all`

### 如果ARM设备无法导入

运行诊断脚本：
```bash
python3 test_import_arm.py
```

常见问题：
- **Python版本不匹配** → 确保ARM设备使用Python 3.10
- **找不到librknnrt.so** → 设置`LD_LIBRARY_PATH`
- **架构不匹配** → 检查`file rknn_infer*.so`输出

## 📚 相关文档

- `CROSSCOMPILE_README.md` - 技术细节和问题分析
- `DEPLOY_TO_ARM.md` - 完整的部署指南
- `test_import_arm.py` - ARM设备上的测试脚本

## 🛠️ 关键技术

### 1. Python头文件修补（patch_python_headers.sh）
```bash
# 修改 pyconfig.h
SIZEOF_LONG: 8 → 4
SIZEOF_VOID_P: 8 → 4
SIZEOF_SIZE_T: 8 → 4

# 禁用 pyport.h 检查
#error → #warning
```

### 2. 自定义build_ext类（setup.py）
```python
class CrossCompileBuildExt(build_ext):
    def get_ext_filename(self, ext_name):
        # 生成正确的ARM文件名
        return '...cpython-310-arm-linux-gnueabihf.so'
    
    def build_extensions(self):
        # 不链接x86_64的Python库
        ext.extra_link_args.append('-Wl,--unresolved-symbols=ignore-all')
```

### 3. 交叉编译修复（cross_compile_fix.h）
```c
// 清除x86_64定义
#undef __x86_64__
#undef _LP64

// 设置ARM标识
#define __arm__
#define __WORDSIZE 32
```

## 📊 编译参数

```bash
编译器: arm-linux-gnueabihf-g++
架构: -march=armv7-a
浮点: -mfpu=neon -mfloat-abi=hard
优化: -O2 -fPIC
链接: -Wl,--unresolved-symbols=ignore-all
```

## ✅ 验证清单

编译后验证：
```bash
# 1. 检查架构
file rknn_infer*.so
# 输出: ELF 32-bit LSB shared object, ARM ✅

# 2. 检查文件名
ls rknn_infer*.so
# 输出: rknn_infer.cpython-310-arm-linux-gnueabihf.so ✅

# 3. 检查依赖
readelf -d rknn_infer*.so | grep NEEDED
# 应该只有 librknnrt.so 和 ARM 标准库 ✅

# 4. 检查链接器
readelf -d rknn_infer*.so | grep INTERP
# 输出: ld-linux-armhf.so.3 ✅
```

## 🚀 部署到ARM设备

### 最小部署包

只需要这两个文件：
```
rknn_infer.cpython-310-arm-linux-gnueabihf.so
lib/librknnrt.so
```

### 部署步骤

```bash
# 1. 复制到ARM设备
scp rknn_infer*.so lib/librknnrt.so user@arm-device:/opt/rknn/

# 2. 在ARM设备上设置环境
export LD_LIBRARY_PATH=/opt/rknn:$LD_LIBRARY_PATH
export PYTHONPATH=/opt/rknn:$PYTHONPATH

# 3. 测试导入
python3 -c "import rknn_infer; print('Success!')"
```

详细说明见：`DEPLOY_TO_ARM.md`

## 🔧 开发者笔记

### 为什么不能直接编译？

在x86_64上为ARM交叉编译Python扩展时会遇到：

1. **LONG_BIT冲突**
   - x86_64: `SIZEOF_LONG=8`, `LONG_BIT=64`
   - ARMv7: `SIZEOF_LONG=4`, `LONG_BIT=32`
   - Python检查: `LONG_BIT != 8*SIZEOF_LONG` → 编译失败

2. **平台标识错误**
   - setuptools检测到x86_64平台
   - 生成文件名包含`x86_64`
   - ARM的Python无法识别

3. **链接问题**
   - 默认会链接x86_64的libpython
   - 导致运行时ABI不匹配

### 我们的解决方案

- ✅ 修补Python头文件（临时副本）
- ✅ 自定义build_ext类（正确文件名）
- ✅ 不链接Python库（运行时解析）
- ✅ 完整的ARM编译选项

### 文件结构

```
armv7_rknn/
├── setup.py                  # 配置了交叉编译
├── build.sh                  # 一键编译脚本
├── patch_python_headers.sh   # 头文件修补脚本
├── python_binding/
│   ├── cross_compile_fix.h   # 交叉编译修复
│   ├── pyconfig.h            # Python配置包装（废弃）
│   ├── pyport.h              # Python移植包装（废弃）
│   └── rknn_python.cc        # Python绑定代码
├── temp_python_include/      # 修补后的Python头文件
├── test_import_arm.py        # ARM设备测试脚本
├── DEPLOY_TO_ARM.md          # 部署指南
├── CROSSCOMPILE_README.md    # 技术文档
└── README_CROSS_COMPILE.md   # 本文件
```

## 🎓 学到的经验

1. **交叉编译Python扩展很复杂**
   - 需要处理平台差异
   - 需要修补头文件
   - 需要正确的链接选项

2. **文件名很重要**
   - Python根据文件名判断平台
   - 必须包含正确的平台标识

3. **不要链接libpython**
   - Python扩展应该在运行时解析符号
   - 避免ABI不匹配

4. **测试很重要**
   - 在目标平台上测试导入
   - 检查依赖库
   - 验证推理功能

## 📞 需要帮助？

如果遇到问题：

1. 检查 `DEPLOY_TO_ARM.md` 的故障排除部分
2. 运行 `test_import_arm.py` 诊断脚本
3. 查看编译输出中的警告信息
4. 使用 `ldd` 和 `readelf` 检查库依赖

---

编译成功！祝使用愉快！🎉
