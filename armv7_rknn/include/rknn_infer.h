#ifndef RKNN_INFER_H
#define RKNN_INFER_H

#include "rknn_api.h"
#include <string>
#include <vector>
#include <memory>

class RKNNInfer {
public:
    RKNNInfer(const std::string& model_path);
    ~RKNNInfer();
    
    // 推理接口，输入为numpy数组数据，输出为原始推理结果
    std::vector<std::vector<float>> infer(const std::vector<uint8_t>& input_data, 
                                          int height, int width, int channels);
    
    // 获取模型输入尺寸信息
    std::vector<int> get_input_shape();
    
    // 获取模型输出数量
    int get_output_num();
    
    // 检查模型是否已初始化
    bool is_initialized() const;

private:
    void init_model();
    unsigned char* load_model(const char* filename, int* model_size);
    
    std::string model_path_;
    rknn_context ctx_;
    bool initialized_;
    
    // 模型信息
    rknn_input_output_num io_num_;
    std::vector<rknn_tensor_attr> input_attrs_;
    std::vector<rknn_tensor_attr> output_attrs_;
    
    // 输入尺寸信息
    int input_width_;
    int input_height_;
    int input_channels_;
};

#endif // RKNN_INFER_H