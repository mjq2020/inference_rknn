from pybind11.setup_helpers import Pybind11Extension, build_ext
from pybind11 import get_cmake_dir
import pybind11
from setuptools import setup, Extension
from distutils.util import get_platform
import os
import platform
import sys
import sysconfig

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 检查目标平台
target_arch = os.environ.get('TARGET_ARCH', platform.machine())
print(f"目标架构: {target_arch}")

# ARM交叉编译：使用修补后的Python头文件
temp_python_include = None
if target_arch in ['armv7l', 'armhf', 'arm']:
    temp_python_include = os.path.join(current_dir, 'temp_python_include')
    if not os.path.exists(temp_python_include):
        print(f"错误: 未找到修补后的Python头文件目录: {temp_python_include}")
        print("请先运行: ./patch_python_headers.sh")
        exit(1)
    print(f"使用修补后的Python头文件: {temp_python_include}")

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
    
    # 重要：设置交叉编译的平台标识，避免链接x86_64的Python库
    os.environ['_PYTHON_HOST_PLATFORM'] = 'linux-armv7l'
    # 修改sysconfig以使用ARM平台
    os.environ['SETUPTOOLS_EXT_SUFFIX'] = f'.cpython-{sys.version_info.major}{sys.version_info.minor}-arm-linux-gnueabihf.so'
    
    # 添加ARM特定的编译选项
    extra_compile_args.extend([
        '-march=armv7-a', 
        '-mfpu=neon', 
        '-mfloat-abi=hard',
        # 修复交叉编译时的LONG_BIT问题
        # 使用-include强制在所有文件之前包含我们的修复头文件
        '-include', 'python_binding/cross_compile_fix.h',
        # 强制定义为32位ARM平台
        '-D__arm__',
        '-D__ARM_ARCH_7A__',
        # 取消x86_64相关定义
        '-U__x86_64__',
        '-U__amd64__',
        '-U_LP64',
        # 将#error降级为警告，允许编译继续
        '-Wno-error',
        '-Wno-cpp',  # 禁用预处理器警告
    ])
    
    # ARM链接选项：不要链接x86_64的Python库
    extra_link_args.extend([
        '-Wl,--no-as-needed',  # 确保所有需要的库都被链接
    ])

# 自定义build_ext类以处理交叉编译
class CrossCompileBuildExt(build_ext):
    def get_ext_filename(self, ext_name):
        # 如果是ARM交叉编译，生成正确的文件名
        if target_arch in ['armv7l', 'armhf', 'arm']:
            # 生成ARM平台的文件名
            ext_path = ext_name.split('.')
            # 使用ARM平台标识
            return os.path.join(*ext_path) + f'.cpython-{sys.version_info.major}{sys.version_info.minor}-arm-linux-gnueabihf.so'
        return super().get_ext_filename(ext_name)
    
    def build_extensions(self):
        # 如果是ARM交叉编译，不要链接Python库
        if target_arch in ['armv7l', 'armhf', 'arm']:
            for ext in self.extensions:
                # 移除Python库的链接（会自动添加x86_64的libpython）
                ext.extra_link_args = [arg for arg in ext.extra_link_args if not arg.startswith('-lpython')]
                # 添加 -undefined dynamic_lookup (类似macOS) 或者使用 --unresolved-symbols=ignore-all
                if not any('-Wl,--unresolved-symbols' in arg for arg in ext.extra_link_args):
                    ext.extra_link_args.append('-Wl,--unresolved-symbols=ignore-all')
        super().build_extensions()

# 构建include目录列表
include_dirs = [
    "python_binding",  # 最先搜索，包含我们的修复头文件
    "include",
    pybind11.get_include(),
]

# ARM交叉编译：添加修补后的Python头文件目录
if temp_python_include:
    include_dirs.append(temp_python_include)

# 定义扩展模块
ext_modules = [
    Pybind11Extension(
        "rknn_infer",
        [
            "python_binding/rknn_python.cc",
            "src/rknn_infer.cc",
        ],
        include_dirs=include_dirs,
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
    cmdclass={"build_ext": CrossCompileBuildExt},
    zip_safe=False,
    python_requires=">=3.11",
) 