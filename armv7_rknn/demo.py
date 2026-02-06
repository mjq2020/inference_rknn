import time
import numpy as np
import rknn_infer


# 初始化推理器
infer = rknn_infer.RKNNInfer("yolov8n.rknn")

# 检查模型信息
print(f"输入尺寸: {infer.get_input_shape()}")
print(f"输出数量: {infer.get_output_num()}")

# 准备输入数据 (numpy数组，uint8类型，HWC格式)
height, width, channels = infer.get_input_shape()
input_image = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)
t0=time.time()
number=100
while number:

# 执行推理
    output = infer.run(input_image)
    number -= 1
print(time.time()-t0)
print(f"推理结果shape: {output.shape}")
