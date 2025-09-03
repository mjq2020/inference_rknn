# RKNN Python绑定

这是一个将RKNN推理库封装为Python接口的项目，专门针对ARMv7l平台设计。

## 项目结构

```
armv7_rknn/
├── include/
│   ├── rknn_api.h          # RKNN API头文件
│   └── rknn_infer.h        # 推理类头文件
├── src/
│   └── rknn_infer.cc       # 推理类实现
├── python_binding/
│   └── rknn_python.cc     # Python绑定代码
├── lib/
│   └── librknnrt.so       # RKNN运行时库 (ARMv7l)
├── demo.cc                # 原始示例代码
├── setup.py               # Python扩展编译配置
├── Makefile               # 编译配置
├── build.sh               # 自动编译脚本
├── test_python.py         # Python测试脚本
└── example_usage.py       # 使用示例
```

## 功能特性

- 面向对象的RKNN模型推理接口
- 支持numpy数组作为输入
- 自动处理模型加载和初始化
- 返回float格式的推理结果
- 异常处理和错误检查

## 环境要求

### ARM平台 (目标运行环境)
- ARMv7l架构
- Linux系统
- Python 3.6+
- numpy
- opencv-python (可选，用于图像预处理)

### 开发环境依赖
- pybind11
- ARM交叉编译工具链 (如果在x86平台开发)

## 安装和编译

### 在ARM平台上直接编译

1. 激活conda环境：
```bash
conda activate roboflow
```

2. 安装依赖：
```bash
pip install pybind11 numpy opencv-python
```

3. 编译：
```bash
./build.sh
```

### 交叉编译 (在x86平台为ARM编译)

1. 安装ARM交叉编译工具链：
```bash
sudo apt-get install gcc-arm-linux-gnueabihf g++-arm-linux-gnueabihf
```

2. 设置环境变量并编译：
```bash
export TARGET_ARCH=armv7l
export ARM_CXX=arm-linux-gnueabihf-g++
./build.sh
```

## 使用方法

### Python代码示例

```python
import numpy as np
import rknn_infer

# 初始化推理器
infer = rknn_infer.RKNNInfer("model.rknn")

# 检查模型信息
print(f"输入尺寸: {infer.get_input_shape()}")
print(f"输出数量: {infer.get_output_num()}")

# 准备输入数据 (numpy数组，uint8类型，HWC格式)
height, width, channels = infer.get_input_shape()
input_image = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)

# 执行推理
output = infer.run(input_image)
print(f"推理结果shape: {output.shape}")
```

### 使用真实图像

```python
import cv2
import numpy as np
import rknn_infer

# 初始化推理器
infer = rknn_infer.RKNNInfer("model.rknn")
height, width, channels = infer.get_input_shape()

# 读取和预处理图像
img = cv2.imread("test.jpg")
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
img = cv2.resize(img, (width, height))
img = img.astype(np.uint8)

# 执行推理
output = infer.run(img)
```

## API接口

### RKNNInfer类

#### 构造函数
- `RKNNInfer(model_path: str)`: 初始化推理器，加载RKNN模型

#### 方法
- `run(input_array: np.ndarray) -> np.ndarray`: 执行推理
  - 输入: 3D numpy数组 (H, W, C)，uint8类型
  - 输出: 1D numpy数组，float类型
  
- `get_input_shape() -> List[int]`: 获取模型输入尺寸 [H, W, C]

- `get_output_num() -> int`: 获取模型输出数量

- `is_initialized() -> bool`: 检查模型是否已初始化

## 测试

### 基本测试
```bash
python test_python.py model.rknn
```

### 使用示例
```bash
python example_usage.py model.rknn test.jpg
```

## 注意事项

1. **平台兼容性**: 此库专为ARMv7l平台设计，librknnrt.so是ARM架构的库文件

2. **输入格式**: 输入图像必须是uint8类型的numpy数组，格式为HWC (Height, Width, Channels)

3. **内存管理**: 推理器会自动管理RKNN上下文的生命周期

4. **错误处理**: 所有RKNN API错误都会转换为Python异常

## 故障排除

### 编译错误
- 确保在正确的conda环境中
- 检查ARM交叉编译工具链是否安装
- 验证librknnrt.so库文件路径

### 运行时错误
- 确保在ARM平台上运行
- 检查模型文件路径是否正确
- 验证输入数据尺寸是否匹配模型要求

## 性能优化

- 推理器初始化较耗时，建议复用同一个实例
- 输入数据尽量保持连续内存布局
- 避免频繁的数据类型转换 