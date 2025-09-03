#!/usr/bin/env python3
"""
RKNN推理Python绑定使用示例
"""

import numpy as np
import cv2
import sys
import os

try:
    import rknn_infer
except ImportError:
    print("错误: 无法导入rknn_infer模块")
    print("请先编译安装模块: make python")
    sys.exit(1)

def preprocess_image(image_path, target_height, target_width):
    """
    图像预处理函数
    将图像调整为模型所需的输入尺寸
    """
    # 读取图像
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"无法读取图像: {image_path}")
    
    # 转换颜色空间 BGR -> RGB
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # 调整尺寸
    img_resized = cv2.resize(img, (target_width, target_height))
    
    return img_resized.astype(np.uint8)

def main():
    if len(sys.argv) < 2:
        print("用法: python example_usage.py <rknn_model_path> [image_path]")
        print("示例: python example_usage.py model.rknn test.jpg")
        sys.exit(1)
    
    model_path = sys.argv[1]
    image_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 检查模型文件
    if not os.path.exists(model_path):
        print(f"错误: 模型文件不存在: {model_path}")
        sys.exit(1)
    
    try:
        # 初始化RKNN推理器
        print("正在初始化RKNN推理器...")
        infer = rknn_infer.RKNNInfer(model_path)
        
        if not infer.is_initialized():
            print("错误: 模型初始化失败")
            sys.exit(1)
        
        print("✓ 模型初始化成功")
        
        # 获取模型信息
        input_shape = infer.get_input_shape()
        output_num = infer.get_output_num()
        
        print(f"模型输入尺寸: {input_shape} (H, W, C)")
        print(f"模型输出数量: {output_num}")
        
        height, width, channels = input_shape
        
        # 准备输入数据
        if image_path and os.path.exists(image_path):
            print(f"使用图像文件: {image_path}")
            input_data = preprocess_image(image_path, height, width)
        else:
            print("使用随机测试数据")
            input_data = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)
        
        print(f"输入数据shape: {input_data.shape}, dtype: {input_data.dtype}")
        
        # 执行推理
        print("开始推理...")
        output = infer.run(input_data)
        
        print("✓ 推理完成")
        print(f"输出shape: {output.shape}, dtype: {output.dtype}")
        print(f"输出数据范围: [{np.min(output):.6f}, {np.max(output):.6f}]")
        print(f"输出数据均值: {np.mean(output):.6f}")
        
        # 如果输出较小，打印前几个值
        if output.size <= 20:
            print(f"输出数据: {output}")
        else:
            print(f"输出数据前10个值: {output.flat[:10]}")
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 