from pybind11.setup_helpers import Pybind11Extension, build_ext
from pybind11 import get_cmake_dir
import pybind11
from setuptools import setup, Extension
import os
import platform

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 检查目标平台
target_arch = os.environ.get('TARGET_ARCH', platform.machine())
print(f"目标架构: {target_arch}")

# 设置编译器和编译选项
extra_compile_args = ['-std=c++11', '-fPIC', '-O2']
extra_link_args = []

# 如果是交叉编译到ARM
if target_arch in ['armv7l', 'armhf', 'arm']:
    # 使用ARM交叉编译器
    arm_compiler = os.environ.get('ARM_CXX', 'arm-linux-gnueabihf-g++')
    print(f"使用ARM交叉编译器: {arm_compiler}")
    
    # 设置环境变量
    os.environ['CXX'] = arm_compiler
    os.environ['CC'] = arm_compiler.replace('g++', 'gcc')
    
    # 添加ARM特定的编译选项
    extra_compile_args.extend(['-march=armv7-a', '-mfpu=neon', '-mfloat-abi=hard'])

# 定义扩展模块
ext_modules = [
    Pybind11Extension(
        "rknn_infer",
        [
            "python_binding/rknn_python.cc",
            "src/rknn_infer.cc",
        ],
        include_dirs=[
            "include",
            pybind11.get_include(),
        ],
        libraries=["rknnrt"],
        library_dirs=["lib"],
        language='c++',
        cxx_std=11,
        extra_compile_args=extra_compile_args,
        extra_link_args=extra_link_args,
    ),
]

setup(
    name="rknn_infer",
    ext_modules=ext_modules,
    cmdclass={"build_ext": build_ext},
    zip_safe=False,
    python_requires=">=3.6",
) 