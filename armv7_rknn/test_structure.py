#!/usr/bin/env python3
"""
代码结构测试脚本
用于验证C++代码的语法和结构是否正确
"""

import subprocess
import sys
import os

def test_cpp_compilation():
    """测试C++代码是否能够编译通过"""
    print("=== 测试C++代码编译 ===")
    
    try:
        # 尝试编译C++源文件 (不链接)
        cmd = [
            "g++", "-std=c++11", "-Iinclude", 
            "-c", "src/rknn_infer.cc", 
            "-o", "/tmp/test_rknn_infer.o"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
        
        if result.returncode == 0:
            print("✓ C++代码编译通过")
            # 清理测试文件
            if os.path.exists("/tmp/test_rknn_infer.o"):
                os.remove("/tmp/test_rknn_infer.o")
            return True
        else:
            print("✗ C++代码编译失败:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"✗ 编译测试失败: {e}")
        return False

def test_header_syntax():
    """测试头文件语法"""
    print("=== 测试头文件语法 ===")
    
    try:
        # 创建简单的测试文件
        test_cpp = """
#include "rknn_infer.h"
int main() {
    return 0;
}
"""
        
        with open("/tmp/test_header.cc", "w") as f:
            f.write(test_cpp)
        
        cmd = [
            "g++", "-std=c++11", "-Iinclude", 
            "-c", "/tmp/test_header.cc", 
            "-o", "/tmp/test_header.o"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
        
        # 清理测试文件
        for f in ["/tmp/test_header.cc", "/tmp/test_header.o"]:
            if os.path.exists(f):
                os.remove(f)
        
        if result.returncode == 0:
            print("✓ 头文件语法正确")
            return True
        else:
            print("✗ 头文件语法错误:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"✗ 头文件测试失败: {e}")
        return False

def test_pybind_syntax():
    """测试pybind11绑定代码语法"""
    print("=== 测试pybind11绑定语法 ===")
    
    try:
        # 检查pybind11是否可用
        result = subprocess.run(
            ["python", "-c", "import pybind11; print(pybind11.get_include())"],
            capture_output=True, text=True
        )
        
        if result.returncode != 0:
            print("✗ pybind11不可用")
            return False
        
        pybind11_include = result.stdout.strip()
        print(f"pybind11 include路径: {pybind11_include}")
        
        # 获取Python头文件路径
        python_include_result = subprocess.run(
            ["python", "-c", "import sysconfig; print(sysconfig.get_path('include'))"],
            capture_output=True, text=True
        )
        python_include = python_include_result.stdout.strip()
        
        # 尝试编译pybind11绑定代码 (不链接)
        cmd = [
            "g++", "-std=c++11", "-fPIC",
            "-Iinclude", f"-I{pybind11_include}", f"-I{python_include}",
            "-c", "python_binding/rknn_python.cc",
            "-o", "/tmp/test_pybind.o"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
        
        # 清理测试文件
        if os.path.exists("/tmp/test_pybind.o"):
            os.remove("/tmp/test_pybind.o")
        
        if result.returncode == 0:
            print("✓ pybind11绑定代码语法正确")
            return True
        else:
            print("✗ pybind11绑定代码语法错误:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"✗ pybind11测试失败: {e}")
        return False

def main():
    print("RKNN Python绑定代码结构测试\n")
    
    # 检查文件是否存在
    required_files = [
        "include/rknn_infer.h",
        "include/rknn_api.h", 
        "src/rknn_infer.cc",
        "python_binding/rknn_python.cc",
        "lib/librknnrt.so"
    ]
    
    print("检查必需文件...")
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} (缺失)")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n错误: 缺失 {len(missing_files)} 个必需文件")
        return False
    
    print("\n所有必需文件都存在")
    
    # 运行测试
    tests = [
        test_header_syntax,
        test_cpp_compilation,
        test_pybind_syntax,
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    # 总结
    success_count = sum(results)
    total_count = len(results)
    
    print("=== 测试总结 ===")
    print(f"通过: {success_count}/{total_count}")
    
    if success_count == total_count:
        print("✓ 所有测试通过，代码结构正确")
        print("\n下一步:")
        print("1. 在ARM平台上运行: ./build_arm.sh")
        print("2. 或使用交叉编译: TARGET_ARCH=armv7l ./build.sh")
        return True
    else:
        print("✗ 部分测试失败，请检查代码")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 