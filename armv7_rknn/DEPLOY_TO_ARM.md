# ARMv7l平台部署指南

## 📦 部署前准备

### 在x86_64开发机上编译

```bash
cd /home/dq/tmp/inference_rknn/armv7_rknn

# 1. 修补Python头文件（首次或清理后需要）
./patch_python_headers.sh

# 2. 编译ARM版本
export TARGET_ARCH=armv7l
python setup.py build_ext --inplace

# 3. 验证编译结果
file rknn_infer.cpython-310-arm-linux-gnueabihf.so
# 应显示: ELF 32-bit LSB shared object, ARM
```

## 📤 部署到ARM设备

### 方法1：复制单个.so文件（简单）

```bash
# 在开发机上
scp rknn_infer.cpython-310-arm-linux-gnueabihf.so user@arm-device:/path/to/project/
scp lib/librknnrt.so user@arm-device:/path/to/project/
```

### 方法2：打包整个目录

```bash
# 在开发机上
tar czf rknn_infer_arm.tar.gz \
    rknn_infer.cpython-310-arm-linux-gnueabihf.so \
    lib/librknnrt.so \
    test_import_arm.py \
    example_usage.py

# 传输到ARM设备
scp rknn_infer_arm.tar.gz user@arm-device:/tmp/

# 在ARM设备上解压
ssh user@arm-device
cd /path/to/project
tar xzf /tmp/rknn_infer_arm.tar.gz
```

### 方法3：使用pip安装（推荐）

```bash
# 在开发机上创建wheel包
export TARGET_ARCH=armv7l
python setup.py bdist_wheel

# 传输wheel包到ARM设备
scp dist/rknn_infer-*.whl user@arm-device:/tmp/

# 在ARM设备上安装
ssh user@arm-device
pip install /tmp/rknn_infer-*.whl
```

## ✅ 在ARM设备上测试

### 1. 基础导入测试

```bash
cd /path/to/project
python3 test_import_arm.py
```

期望输出：
```
============================================================
RKNN Python扩展导入测试
============================================================

系统信息:
  架构: armv7l
  系统: Linux
  Python版本: 3.10.x
  ...

✅ 模块导入成功!
✅ 所有测试通过!
```

### 2. 检查依赖库

```bash
# 检查.so文件的依赖
ldd rknn_infer.cpython-310-arm-linux-gnueabihf.so

# 应该显示所有依赖都能找到
# 如果librknnrt.so找不到，需要设置LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/path/to/lib:$LD_LIBRARY_PATH
```

### 3. 实际推理测试

```python
import rknn_infer

# 创建推理实例
infer = rknn_infer.RKNNInfer('model.rknn')

# 准备输入数据（示例：640x640x3的图像）
import numpy as np
input_data = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)

# 执行推理
results = infer.run(input_data)
print(f"推理结果: {len(results)} 个输出")
```

## 🔧 常见问题排查

### 问题1：ImportError: cannot import name 'rknn_infer'

**原因**：模块文件不在Python搜索路径中

**解决**：
```bash
# 方法1：在模块所在目录运行
cd /path/to/module
python3 your_script.py

# 方法2：添加到PYTHONPATH
export PYTHONPATH=/path/to/module:$PYTHONPATH

# 方法3：使用pip安装
pip install /path/to/wheel/file.whl
```

### 问题2：ImportError: librknnrt.so: cannot open shared object file

**原因**：找不到RKNN运行时库

**解决**：
```bash
# 临时方案
export LD_LIBRARY_PATH=/path/to/lib:$LD_LIBRARY_PATH

# 永久方案1：复制到系统库目录
sudo cp lib/librknnrt.so /usr/local/lib/
sudo ldconfig

# 永久方案2：添加到环境变量（加入~/.bashrc）
echo 'export LD_LIBRARY_PATH=/path/to/lib:$LD_LIBRARY_PATH' >> ~/.bashrc
source ~/.bashrc
```

### 问题3：Python版本不匹配

**错误信息**：
```
ImportError: ... Python.h: No such file or directory
```

**解决**：
确保ARM设备上的Python版本与编译时的版本一致（都是3.10）

```bash
# 在ARM设备上检查
python3 --version

# 如果版本不同，需要在开发机上重新编译
# 或者在ARM设备上安装对应版本的Python
```

### 问题4：架构不匹配

**错误信息**：
```
cannot execute binary file: Exec format error
```

**解决**：
确认编译的是ARM版本：
```bash
file rknn_infer.cpython-310-arm-linux-gnueabihf.so
# 必须显示: ARM, EABI5
```

## 📊 性能优化建议

### 1. 使用硬浮点ABI
编译时已经启用了硬浮点（`-mfloat-abi=hard`），确保ARM设备支持。

### 2. NEON优化
编译时已经启用了NEON（`-mfpu=neon`），在支持的设备上会自动加速。

### 3. 多线程推理
```python
# RKNN支持多核心推理
infer = rknn_infer.RKNNInfer('model.rknn')
# 内部会自动使用多核心
```

### 4. 内存管理
```python
# 对于内存受限的设备，及时释放资源
infer = rknn_infer.RKNNInfer('model.rknn')
results = infer.run(input_data)
del infer  # 释放模型
```

## 🔍 调试工具

### 查看模块信息
```bash
python3 -c "import rknn_infer; print(dir(rknn_infer))"
```

### 查看依赖库
```bash
ldd rknn_infer.cpython-310-arm-linux-gnueabihf.so
```

### 查看符号表
```bash
nm -D rknn_infer.cpython-310-arm-linux-gnueabihf.so | grep PyInit
```

### 运行时调试
```bash
# 启用Python调试输出
python3 -v -c "import rknn_infer"

# 启用LD调试
LD_DEBUG=libs python3 -c "import rknn_infer"
```

## 📝 部署清单

- [ ] 确认ARM设备Python版本是3.10
- [ ] 复制 `rknn_infer.cpython-310-arm-linux-gnueabihf.so` 到设备
- [ ] 复制 `lib/librknnrt.so` 到设备
- [ ] 设置 `LD_LIBRARY_PATH` 环境变量
- [ ] 运行 `test_import_arm.py` 测试导入
- [ ] 使用实际模型测试推理
- [ ] 记录性能指标（FPS、内存使用等）

## 🎯 下一步

部署成功后，可以：
1. 集成到您的应用程序中
2. 编写推理服务（如Flask API）
3. 优化推理性能
4. 添加预处理和后处理逻辑

祝部署顺利！🚀
