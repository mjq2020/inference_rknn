#!/usr/bin/env python3
"""
ARM平台导入测试脚本
在ARMv7l设备上运行此脚本来测试模块是否能正确导入
"""

import sys
import platform
import os

print("=" * 60)
print("RKNN Python扩展导入测试")
print("=" * 60)

# 显示系统信息
print(f"\n系统信息:")
print(f"  架构: {platform.machine()}")
print(f"  系统: {platform.system()}")
print(f"  Python版本: {sys.version}")
print(f"  Python实现: {platform.python_implementation()}")

# 检查架构
if platform.machine() not in ['armv7l', 'aarch64', 'arm']:
    print(f"\n⚠️  警告: 当前架构是 {platform.machine()}，不是ARM平台")
    print("    此模块是为ARMv7l编译的，可能无法在此平台运行")

# 尝试导入模块
print(f"\n尝试导入 rknn_infer 模块...")
try:
    import rknn_infer
    print("✅ 模块导入成功!")
    
    # 显示模块信息
    print(f"\n模块信息:")
    print(f"  模块路径: {rknn_infer.__file__}")
    if hasattr(rknn_infer, '__version__'):
        print(f"  模块版本: {rknn_infer.__version__}")
    
    # 尝试创建RKNNInfer实例（需要模型文件）
    print(f"\n可用的类和函数:")
    for name in dir(rknn_infer):
        if not name.startswith('_'):
            obj = getattr(rknn_infer, name)
            print(f"  - {name}: {type(obj).__name__}")
    
    print("\n✅ 所有测试通过!")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print(f"\n可能的原因:")
    print(f"  1. Python版本不匹配（需要Python 3.10）")
    print(f"  2. 缺少依赖库（librknnrt.so）")
    print(f"  3. 架构不匹配（需要ARMv7l）")
    print(f"\n调试信息:")
    print(f"  当前目录: {os.getcwd()}")
    print(f"  目录内容: {os.listdir('.')}")
    so_files = [f for f in os.listdir('.') if f.endswith('.so')]
    print(f"  .so文件: {so_files}")
    sys.exit(1)
    
except Exception as e:
    print(f"❌ 运行时错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
