#include "rknn_infer.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdexcept>
#include <chrono>

RKNNInfer::RKNNInfer(const std::string& model_path) 
    : model_path_(model_path), ctx_(0), initialized_(false),
      input_width_(0), input_height_(0), input_channels_(0) {
    init_model();
}

RKNNInfer::~RKNNInfer() {
    if (initialized_) {
        rknn_destroy(ctx_);
    }
}

unsigned char* RKNNInfer::load_model(const char* filename, int* model_size) {
    FILE* fp = fopen(filename, "rb");
    if (fp == NULL) {
        printf("Open file %s failed.\n", filename);
        return NULL;
    }
    
    fseek(fp, 0, SEEK_END);
    int size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    
    unsigned char* data = (unsigned char*)malloc(size);
    if (data == NULL) {
        printf("Buffer malloc failure.\n");
        fclose(fp);
        return NULL;
    }
    
    int ret = fread(data, 1, size, fp);
    fclose(fp);
    
    if (ret != size) {
        printf("Read model file failed.\n");
        free(data);
        return NULL;
    }
    
    *model_size = size;
    return data;
}

void RKNNInfer::init_model() {
    int ret;
    int model_data_size = 0;
    
    // 加载模型
    unsigned char* model_data = load_model(model_path_.c_str(), &model_data_size);
    if (model_data == NULL) {
        throw std::runtime_error("Failed to load model: " + model_path_);
    }
    
    // 初始化RKNN上下文
    ret = rknn_init(&ctx_, model_data, model_data_size, 0, NULL);
    free(model_data);
    
    if (ret < 0) {
        throw std::runtime_error("rknn_init failed with error: " + std::to_string(ret));
    }
    
    // 查询输入输出数量
    ret = rknn_query(ctx_, RKNN_QUERY_IN_OUT_NUM, &io_num_, sizeof(io_num_));
    if (ret < 0) {
        rknn_destroy(ctx_);
        throw std::runtime_error("rknn_query IN_OUT_NUM failed with error: " + std::to_string(ret));
    }
    
    printf("Model input num: %d, output num: %d\n", io_num_.n_input, io_num_.n_output);
    
    // 查询输入属性
    input_attrs_.resize(io_num_.n_input);
    for (int i = 0; i < io_num_.n_input; i++) {
        input_attrs_[i].index = i;
        ret = rknn_query(ctx_, RKNN_QUERY_INPUT_ATTR, &input_attrs_[i], sizeof(rknn_tensor_attr));
        if (ret < 0) {
            rknn_destroy(ctx_);
            throw std::runtime_error("rknn_query INPUT_ATTR failed with error: " + std::to_string(ret));
        }
    }
    
    // 查询输出属性
    output_attrs_.resize(io_num_.n_output);
    for (int i = 0; i < io_num_.n_output; i++) {
        output_attrs_[i].index = i;
        ret = rknn_query(ctx_, RKNN_QUERY_OUTPUT_ATTR, &output_attrs_[i], sizeof(rknn_tensor_attr));
        if (ret < 0) {
            rknn_destroy(ctx_);
            throw std::runtime_error("rknn_query OUTPUT_ATTR failed with error: " + std::to_string(ret));
        }
    }
    
    // 获取输入尺寸信息
    if (input_attrs_[0].fmt == RKNN_TENSOR_NCHW) {
        printf("Model is NCHW input format\n");
        input_channels_ = input_attrs_[0].dims[1];
        input_height_ = input_attrs_[0].dims[2];
        input_width_ = input_attrs_[0].dims[3];
    } else {
        printf("Model is NHWC input format\n");
        input_height_ = input_attrs_[0].dims[1];
        input_width_ = input_attrs_[0].dims[2];
        input_channels_ = input_attrs_[0].dims[3];
    }
    
    printf("Model input: height=%d, width=%d, channels=%d\n", 
           input_height_, input_width_, input_channels_);
    
    initialized_ = true;
}

std::vector<std::vector<float>> RKNNInfer::infer(const std::vector<uint8_t>& input_data,
                                                 int height, int width, int channels) {
    if (!initialized_) {
        throw std::runtime_error("Model not initialized");
    }
    
    // 检查输入数据尺寸
    size_t expected_size = input_height_ * input_width_ * input_channels_;
    if (input_data.size() != expected_size) {
        throw std::runtime_error("Input data size mismatch. Expected: " + 
                                std::to_string(expected_size) + ", Got: " + 
                                std::to_string(input_data.size()));
    }
    
    // 设置输入
    rknn_input inputs[1];
    memset(inputs, 0, sizeof(inputs));
    inputs[0].index = 0;
    inputs[0].type = RKNN_TENSOR_UINT8;
    inputs[0].size = input_data.size();
    inputs[0].fmt = RKNN_TENSOR_NHWC;
    inputs[0].pass_through = 0;
    inputs[0].buf = (void*)input_data.data();
    
    int ret = rknn_inputs_set(ctx_, io_num_.n_input, inputs);
    if (ret < 0) {
        throw std::runtime_error("rknn_inputs_set failed with error: " + std::to_string(ret));
    }
    
    // 执行推理
    auto start_time = std::chrono::high_resolution_clock::now();
    int number=100;
    while (number) {
        ret = rknn_run(ctx_, NULL);
        number--;
    }
    auto end_time = std::chrono::high_resolution_clock::now();
    
    // 计算推理耗时
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end_time - start_time);
    printf("Inference time: %.2f ms\n", duration.count() / 100000.0);
    
    if (ret < 0) {
        throw std::runtime_error("rknn_run failed with error: " + std::to_string(ret));
    }
    
    // 获取输出
    rknn_output outputs[io_num_.n_output];
    memset(outputs, 0, sizeof(outputs));
    for (int i = 0; i < io_num_.n_output; i++) {
        outputs[i].index = i;
        outputs[i].want_float = 1;  // 获取float格式的输出
    }
    
    ret = rknn_outputs_get(ctx_, io_num_.n_output, outputs, NULL);
    if (ret < 0) {
        throw std::runtime_error("rknn_outputs_get failed with error: " + std::to_string(ret));
    }
    
    // 转换输出数据为vector
    std::vector<std::vector<float>> results;
    for (int i = 0; i < io_num_.n_output; i++) {
        int output_size = outputs[i].size / sizeof(float);
        float* output_buf = (float*)outputs[i].buf;
        
        std::vector<float> output_vec(output_buf, output_buf + output_size);
        results.push_back(output_vec);
    }
    
    // 释放输出
    ret = rknn_outputs_release(ctx_, io_num_.n_output, outputs);
    if (ret < 0) {
        printf("Warning: rknn_outputs_release failed with error: %d\n", ret);
    }
    
    return results;
}

std::vector<int> RKNNInfer::get_input_shape() {
    if (!initialized_) {
        throw std::runtime_error("Model not initialized");
    }
    return {input_height_, input_width_, input_channels_};
}

int RKNNInfer::get_output_num() {
    if (!initialized_) {
        throw std::runtime_error("Model not initialized");
    }
    return io_num_.n_output;
}

bool RKNNInfer::is_initialized() const {
    return initialized_;
}