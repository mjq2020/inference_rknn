# Makefile for RKNN Python Binding

CXX = g++
CXXFLAGS = -std=c++11 -fPIC -O2 -Wall
INCLUDES = -Iinclude
LIBDIR = lib
LIBS = -lrknnrt

# 源文件
SRCDIR = src
SOURCES = $(SRCDIR)/rknn_infer.cc
OBJECTS = $(SOURCES:.cc=.o)

# 目标
TARGET_LIB = librknn_infer.so
PYTHON_MODULE = rknn_infer

.PHONY: all clean python test install

all: $(TARGET_LIB)

# 编译C++库
$(TARGET_LIB): $(OBJECTS)
	$(CXX) -shared -o $@ $^ -L$(LIBDIR) $(LIBS)

%.o: %.cc
	$(CXX) $(CXXFLAGS) $(INCLUDES) -c $< -o $@

# 编译Python扩展
python:
	python setup.py build_ext --inplace

# 安装Python模块
install:
	pip install .

# 测试
test: python
	@echo "请提供RKNN模型文件路径来测试"
	@echo "用法: make test MODEL=path/to/model.rknn"
ifdef MODEL
	python test_python.py $(MODEL)
else
	@echo "错误: 请提供MODEL参数"
	@echo "示例: make test MODEL=model.rknn"
endif

# 清理
clean:
	rm -f $(OBJECTS) $(TARGET_LIB)
	rm -rf build/
	rm -f *.so
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} +

# 显示帮助
help:
	@echo "可用目标:"
	@echo "  all      - 编译C++库"
	@echo "  python   - 编译Python扩展"
	@echo "  install  - 安装Python模块"
	@echo "  test     - 测试Python模块 (需要MODEL参数)"
	@echo "  clean    - 清理编译文件"
	@echo "  help     - 显示此帮助信息" 