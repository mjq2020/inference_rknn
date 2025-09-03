# RKNN Python绑定部署指南

## 项目完成状态

✅ **已完成的工作:**
1. 完整的C++推理类实现 (`RKNNInfer`)
2. pybind11 Python绑定代码
3. 编译脚本和配置文件
4. 测试脚本和使用示例
5. 完整的文档

✅ **代码结构验证:**
- 所有C++代码语法正确
- 头文件结构完整
- pybind11绑定代码通过语法检查

## 文件结构总览

```
armv7_rknn/
├── include/
│   ├── rknn_api.h          # RKNN API定义
│   └── rknn_infer.h        # 推理类头文件
├── src/
│   └── rknn_infer.cc       # 推理类实现
├── python_binding/
│   └── rknn_python.cc     # Python绑定
├── lib/
│   └── librknnrt.so       # RKNN运行时库(ARM)
├── demo.cc                # 原始示例代码
├── setup.py               # Python扩展配置
├── Makefile               # 编译配置
├── build.sh               # 自动编译脚本
├── build_arm.sh           # ARM平台专用编译脚本
├── test_structure.py      # 代码结构测试
├── test_python.py         # Python功能测试
├── example_usage.py       # 使用示例
├── README.md              # 详细说明文档
└── DEPLOYMENT.md          # 本部署指南
```

## 在ARM平台上编译和部署

### 步骤1: 准备ARM环境
```bash
# 在ARM设备上
conda activate roboflow
pip install pybind11 numpy opencv-python
```

### 步骤2: 编译Python扩展
```bash
cd armv7_rknn
./build_arm.sh
```

### 步骤3: 测试安装
```bash
# 基本功能测试
python test_python.py your_model.rknn

# 使用示例
python example_usage.py your_model.rknn test_image.jpg
```

## Python使用接口

### 基本用法
```python
import numpy as np
import rknn_infer

# 1. 初始化推理器
infer = rknn_infer.RKNNInfer("model.rknn")

# 2. 获取模型信息
input_shape = infer.get_input_shape()  # [height, width, channels]
output_num = infer.get_output_num()    # 输出数量

# 3. 准备输入数据（numpy数组，uint8类型，HWC格式）
height, width, channels = input_shape
input_image = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)

# 4. 执行推理
output = infer.run(input_image)  # 返回1D float数组
print(f"推理结果: {output.shape}")
```

### 使用真实图像
```python
import cv2
import numpy as np
import rknn_infer

# 初始化
infer = rknn_infer.RKNNInfer("model.rknn")
height, width, channels = infer.get_input_shape()

# 图像预处理
img = cv2.imread("test.jpg")
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
img = cv2.resize(img, (width, height))
img = img.astype(np.uint8)

# 推理
result = infer.run(img)
```

## API参考

### RKNNInfer类

#### 构造函数
- `RKNNInfer(model_path: str)`: 加载RKNN模型并初始化推理器

#### 方法
- `run(input_array: np.ndarray) -> np.ndarray`: 
  - 输入: 3D numpy数组 (H,W,C)，uint8类型
  - 输出: 1D numpy数组，float类型
  
- `get_input_shape() -> List[int]`: 返回模型输入尺寸 [H, W, C]

- `get_output_num() -> int`: 返回模型输出数量

- `is_initialized() -> bool`: 检查模型是否成功初始化

## 性能考虑

1. **模型初始化**: 只需要初始化一次，推理器可以重复使用
2. **内存布局**: 确保输入numpy数组是连续的内存布局
3. **数据类型**: 输入必须是uint8类型，输出自动转换为float32
4. **多线程**: 每个线程需要独立的推理器实例

## 故障排除

### 编译问题
- 确保在ARM平台上编译
- 检查conda环境是否正确激活
- 验证所有依赖包已安装

### 运行时问题
- 检查模型文件路径
- 验证输入数据尺寸与模型要求匹配
- 确保输入数据类型为uint8

### 内存问题
- 推理器会自动管理RKNN上下文
- 避免同时创建过多推理器实例
- 大批量推理时考虑复用推理器

## 下一步开发建议

1. **批量推理支持**: 添加批量处理接口
2. **异步推理**: 实现非阻塞推理接口
3. **内存优化**: 添加零拷贝输入输出选项
4. **性能监控**: 添加推理时间统计功能
5. **错误处理**: 增强异常信息和恢复机制

## 技术特点

✅ **已实现特性:**
- 面向对象的Python接口
- 自动内存管理
- 异常安全处理
- 完整的错误检查
- 灵活的输入输出格式
- 详细的文档和示例

✅ **平台兼容性:**
- 专为ARMv7l平台优化
- 支持RKNN NPU加速
- 兼容Python 3.6+
- 支持numpy生态系统

这个实现提供了一个完整、安全、易用的RKNN Python接口，可以直接在ARM平台上编译和部署使用。 