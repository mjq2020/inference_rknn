#!/usr/bin/env python3
import numpy as np
import sys
import os

try:
    import rknn_infer
    print("成功导入rknn_infer模块")
except ImportError as e:
    print(f"导入rknn_infer模块失败: {e}")
    sys.exit(1)

def test_rknn_infer(model_path):
    """测试RKNN推理"""
    try:
        # 初始化推理器
        print(f"正在初始化模型: {model_path}")
        infer = rknn_infer.RKNNInfer(model_path)
        
        # 检查是否初始化成功
        if not infer.is_initialized():
            print("模型初始化失败")
            return False
        
        print("模型初始化成功")
        
        # 获取输入尺寸
        input_shape = infer.get_input_shape()
        print(f"模型输入尺寸: {input_shape}")
        
        # 获取输出数量
        output_num = infer.get_output_num()
        print(f"模型输出数量: {output_num}")
        
        # 创建测试输入数据 (随机数据)
        height, width, channels = input_shape
        test_input = np.random.randint(0, 255, (height, width, channels), dtype=np.uint8)
        print(f"创建测试输入数据: shape={test_input.shape}, dtype={test_input.dtype}")
        
        # 执行推理
        print("开始推理...")
        output = infer.run(test_input)
        print(f"推理完成，输出shape: {output.shape}, dtype: {output.dtype}")
        
        # 打印输出的一些统计信息
        print(f"输出数据范围: [{np.min(output):.6f}, {np.max(output):.6f}]")
        print(f"输出数据均值: {np.mean(output):.6f}")
        
        return True
        
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python test_python.py <rknn_model_path>")
        print("示例: python test_python.py model.rknn")
        sys.exit(1)
    
    model_path = sys.argv[1]
    
    if not os.path.exists(model_path):
        print(f"模型文件不存在: {model_path}")
        sys.exit(1)
    
    print("=== RKNN Python绑定测试 ===")
    success = test_rknn_infer(model_path)
    
    if success:
        print("✓ 测试成功!")
    else:
        print("✗ 测试失败!")
        sys.exit(1) 