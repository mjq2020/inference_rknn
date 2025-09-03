import requests
import time
import json

import onnx


class RknnConverterClient:
    def __init__(
        self,
        onnx_file: str,
        rknn_file: str,
        service_ip: str,
        service_port: int = 8080,
        timeout: int = 60,
    ):
        self.service_ip = service_ip
        self.service_port = service_port
        self.upload_and_create_task_url = (
            f"http://{self.service_ip}:{self.service_port}/api/upload_and_create_task"
        )
        self.onnx_file = onnx_file
        self.rknn_file = rknn_file
        self.timeout = timeout

    def convert_onnx_to_rknn(self):
        task_id = self.upload_and_create_task()
        while self.timeout > 0:
            time.sleep(1)
            self.timeout -= 1
            task_info = self.query_task_by_id(task_id)
            if task_info["status"] == "completed":
                break
        self.download_result(task_id)

    def parse_onnx_file(self):
        onnx_model = onnx.load(self.onnx_file)
        onnx.checker.check_model(onnx_model)
        for input in onnx_model.graph.input:
            print(input.name)
        return onnx_model

    def upload_and_create_task(self):
        # Prepare form data (optional configuration)
        config = {
            "target_platform": "rv1126b",
            "quantized_dtype": "w8a8",
            "do_quantization": False,
            "dataset": "./images.txt",  # Can specify dataset path in config
            "input_size_list": [[1, 3, 640, 640]],
        }

        data = {
            "config": json.dumps(
                config
            )  # Optional: conversion configuration, use default if not provided
            # No need to specify output_path anymore, server will auto-generate
        }

        try:
            with open(self.onnx_file, "rb") as f:
                files = {"file": f}

                # Send request using multipart/form-data format
                response = requests.post(
                    self.upload_and_create_task_url, data=data, files=files
                )

            print("Upload and create task:", response.json())
            print()
            if response.status_code == 200:
                result = response.json()
                task_id = result["task_id"]
                print(f"Expected output path: {result.get('output_path', 'N/A')}")
                return task_id
            else:
                return None
        except Exception as e:
            print(f"Upload failed: {e}")
            return None

    def query_task_by_id(self, task_id):
        url = f"http://{self.service_ip}:{self.service_port}/api/tasks/{task_id}"
        response = requests.get(url)

        if response.status_code == 200:
            task = response.json()

            print(f"Query task details: {task_id}")
            print("-" * 40)
            print(f"Status: {task['status']}")
            print(f"Progress: {task.get('progress', 0)}%")

            if task.get("is_historical", False):
                print(f"Type: Historical task")
                print(f"Model name: {task.get('model_name', 'N/A')}")
                print(f"Completion time: {task.get('completed_at', 'N/A')}")
            else:
                print(f"Type: Current task")
                print(f"Creation time: {task.get('created_at', 'N/A')}")
                print(f"Start time: {task.get('started_at', 'N/A')}")
                print(f"Completion time: {task.get('completed_at', 'N/A')}")

            if task.get("error_message"):
                print(f"Error message: {task['error_message']}")

            if task.get("result_path"):
                print(f"Result path: {task['result_path']}")

            print("-" * 40)
            return task
        else:
            print("Failed to query task details:", response.json())
            return None

    def download_result(self, task_id):
        url = f"http://{self.service_ip}:{self.service_port}/api/download/{task_id}"
        response = requests.get(url)
        print("download result>>>>>>>>", self.rknn_file)
        if response.status_code == 200:
            with open(self.rknn_file, "wb") as f:
                f.write(response.content)
        else:
            raise Exception("Failed to download result!")


if __name__ == "__main__":
    onnx_file = r"H:\Model_Zoo\rec_sim.onnx"
    rknn_file = r"H:\Model_Zoo\rec_sim.rknn"
    service_ip = "192.168.1.66"
    service_port = 8080
    timeout = 60
    rknn_converter_client = RknnConverterClient(
        onnx_file, rknn_file, service_ip, service_port, timeout
    )
    rknn_converter_client.convert_onnx_to_rknn()
