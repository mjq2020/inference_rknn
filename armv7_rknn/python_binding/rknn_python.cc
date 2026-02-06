// 交叉编译修复：必须在所有头文件之前包含
#include "cross_compile_fix.h"

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <pybind11/numpy.h>
#include "rknn_infer.h"

namespace py = pybind11;

class RKNNInferPython {
public:
    RKNNInferPython(const std::string& model_path) : infer_(model_path) {}
    
    py::array_t<float> run(py::array_t<uint8_t> input_array) {
        // 检查输入数组
        if (input_array.ndim() != 3) {
            throw std::runtime_error("Input array must be 3D (H, W, C)");
        }
        
        auto buf = input_array.request();
        uint8_t* ptr = (uint8_t*)buf.ptr;
        
        int height = buf.shape[0];
        int width = buf.shape[1];
        int channels = buf.shape[2];
        
        // 转换为vector
        std::vector<uint8_t> input_data(ptr, ptr + buf.size);
        
        // 执行推理
        auto results = infer_.infer(input_data, height, width, channels);
        
        // 如果只有一个输出，直接返回1D数组
        if (results.size() == 1) {
            auto result = py::array_t<float>(results[0].size());
            py::buffer_info result_buf = result.request();
            float* result_ptr = (float*)result_buf.ptr;
            std::copy(results[0].begin(), results[0].end(), result_ptr);
            return result;
        }
        
        // 多个输出的情况，返回拼接的1D数组
        size_t total_size = 0;
        for (const auto& result : results) {
            total_size += result.size();
        }
        
        auto result = py::array_t<float>(total_size);
        py::buffer_info result_buf = result.request();
        float* result_ptr = (float*)result_buf.ptr;
        
        size_t offset = 0;
        for (const auto& result : results) {
            std::copy(result.begin(), result.end(), result_ptr + offset);
            offset += result.size();
        }
        
        return result;
    }
    
    std::vector<int> get_input_shape() {
        return infer_.get_input_shape();
    }
    
    int get_output_num() {
        return infer_.get_output_num();
    }
    
    bool is_initialized() {
        return infer_.is_initialized();
    }

private:
    RKNNInfer infer_;
};

PYBIND11_MODULE(rknn_infer, m) {
    m.doc() = "RKNN Inference Python Binding";
    
    py::class_<RKNNInferPython>(m, "RKNNInfer")
        .def(py::init<const std::string&>(), "Initialize RKNN model with model path")
        .def("run", &RKNNInferPython::run, "Run inference on input image array")
        .def("get_input_shape", &RKNNInferPython::get_input_shape, "Get model input shape [H, W, C]")
        .def("get_output_num", &RKNNInferPython::get_output_num, "Get number of model outputs")
        .def("is_initialized", &RKNNInferPython::is_initialized, "Check if model is initialized");
} 