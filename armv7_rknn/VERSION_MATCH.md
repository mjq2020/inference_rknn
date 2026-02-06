# Python版本匹配指南

## ⚠️ 重要提示

**Python扩展模块必须使用与目标设备相同的Python版本编译！**

## 问题示例

```
ImportError: Python version mismatch: module was compiled for Python 3.10, 
but the interpreter version is incompatible: 3.11.6
```

这个错误表示：
- 编译时使用了 Python 3.10
- ARM设备运行的是 Python 3.11
- 两者ABI不兼容

## 🔍 如何检查版本

### 在ARM设备上检查

```bash
ssh user@arm-device
python3 --version
# 输出例如: Python 3.11.6
```

### 在开发机上编译前检查

```bash
# 检查当前Python版本
python --version

# 检查可用的Python版本
uv python list
```

## 🛠️ 解决方案

### 方法1：使用快速编译脚本（推荐）

```bash
# 编译Python 3.11版本
./build_with_python_version.sh 3.11

# 编译Python 3.10版本
./build_with_python_version.sh 3.10

# 编译Python 3.12版本
./build_with_python_version.sh 3.12
```

脚本会自动：
1. 创建对应版本的虚拟环境
2. 安装依赖
3. 修补Python头文件
4. 编译扩展

### 方法2：手动编译

```bash
# 1. 创建对应版本的虚拟环境
uv venv --python 3.11 .venv311
source .venv311/bin/activate

# 2. 安装依赖
uv pip install pybind11 numpy setuptools

# 3. 修补头文件
./patch_python_headers.sh

# 4. 编译
export TARGET_ARCH=armv7l
python setup.py build_ext --inplace
```

## 📦 生成的文件名

不同Python版本生成的文件名不同：

| Python版本 | 文件名 |
|-----------|--------|
| 3.9  | `rknn_infer.cpython-39-arm-linux-gnueabihf.so` |
| 3.10 | `rknn_infer.cpython-310-arm-linux-gnueabihf.so` |
| 3.11 | `rknn_infer.cpython-311-arm-linux-gnueabihf.so` |
| 3.12 | `rknn_infer.cpython-312-arm-linux-gnueabihf.so` |

注意文件名中的版本号（如`cpython-311`）

## 🔧 在开发机上管理多个Python版本

### 使用uv（推荐）

```bash
# 列出可用版本
uv python list

# 安装特定版本
uv python install 3.11
uv python install 3.10

# 创建虚拟环境
uv venv --python 3.11 .venv311
uv venv --python 3.10 .venv310
```

### 使用系统包管理器

```bash
# Ubuntu/Debian
sudo apt install python3.11 python3.11-dev

# 验证
python3.11 --version
```

## 📊 版本兼容性矩阵

| 编译版本 | ARM设备版本 | 是否兼容 |
|---------|------------|---------|
| 3.10    | 3.10       | ✅ 完全兼容 |
| 3.10    | 3.11       | ❌ 不兼容 |
| 3.11    | 3.11       | ✅ 完全兼容 |
| 3.11    | 3.10       | ❌ 不兼容 |
| 3.11.6  | 3.11.14    | ✅ 小版本兼容 |

**规则**: 主版本号和次版本号必须匹配（如3.11），补丁版本号可以不同。

## 🎯 最佳实践

### 1. 提前确认目标版本

```bash
# 在开始编译前，先SSH到ARM设备确认Python版本
ssh user@arm-device python3 --version
```

### 2. 使用版本标记命名

建议在部署时包含版本信息：

```bash
# 打包时包含版本号
tar czf rknn_infer_py311_arm.tar.gz \
    rknn_infer.cpython-311-arm-linux-gnueabihf.so \
    lib/librknnrt.so
```

### 3. 在ARM设备上验证

```bash
# 简单测试
python3 -c "import rknn_infer; print('OK')"

# 详细测试
python3 test_import_arm.py
```

### 4. 维护多个版本

如果需要支持多个Python版本：

```bash
# 编译多个版本
./build_with_python_version.sh 3.10
cp rknn_infer.cpython-310*.so dist/

./build_with_python_version.sh 3.11
cp rknn_infer.cpython-311*.so dist/

./build_with_python_version.sh 3.12
cp rknn_infer.cpython-312*.so dist/

# 打包所有版本
tar czf rknn_infer_all_versions.tar.gz dist/*.so lib/librknnrt.so
```

## 🐛 故障排除

### 问题：uv找不到指定的Python版本

```bash
# 安装所需版本
uv python install 3.11

# 或者使用系统Python
uv venv --python /usr/bin/python3.11 .venv311
```

### 问题：编译时版本不匹配

```bash
# 确保激活了正确的虚拟环境
source .venv311/bin/activate
python --version  # 应该显示3.11.x

# 重新修补头文件（会自动检测当前Python版本）
./patch_python_headers.sh

# 重新编译
rm -rf build/ *.so
export TARGET_ARCH=armv7l
python setup.py build_ext --inplace
```

### 问题：ARM设备上有多个Python版本

```bash
# 明确使用特定版本
python3.11 -c "import rknn_infer"

# 或者设置默认版本
sudo update-alternatives --config python3
```

## 📝 检查清单

编译前：
- [ ] 确认ARM设备的Python版本（例如：`ssh user@arm python3 --version`）
- [ ] 在开发机上安装/创建对应版本的环境
- [ ] 激活正确的虚拟环境

编译后：
- [ ] 验证生成的文件名包含正确的版本号（如`cpython-311`）
- [ ] 检查架构信息（`file *.so` 应显示ARM）
- [ ] 检查依赖库（`readelf -d *.so | grep NEEDED`）

部署后：
- [ ] 在ARM设备上测试导入（`python3 -c "import rknn_infer"`）
- [ ] 运行完整测试脚本（`python3 test_import_arm.py`）
- [ ] 测试实际推理功能

## 🔗 相关资源

- [Python C API稳定性](https://docs.python.org/3/c-api/stable.html)
- [PEP 384: Stable ABI](https://www.python.org/dev/peps/pep-0384/)
- [交叉编译指南](CROSSCOMPILE_README.md)
- [部署指南](DEPLOY_TO_ARM.md)

---

**记住**: 总是使用与目标设备相同的Python版本编译！🎯
