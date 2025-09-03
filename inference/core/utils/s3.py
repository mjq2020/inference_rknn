import os
from typing import List

from botocore.client import BaseClient
from inference.core.utils.ip_discover import discover_model_service
from inference.core.models.rknn import RknnConverterClient


def download_s3_files_to_directory(
    bucket: str,
    keys: List[str],
    target_dir: str,
    s3_client: BaseClient,
) -> None:
    os.makedirs(target_dir, exist_ok=True)
    server_info = discover_model_service()
    for key in keys:
        target_path = os.path.join(target_dir, key)
        s3_client.download_file(
            bucket,
            key,
            target_path,
        )
        if target_path.endswith(".onnx"):
            rknn_file = target_path.replace(".onnx", ".rknn")
            rknn_converter_client = RknnConverterClient(
                onnx_file=target_path,
                rknn_file=rknn_file,
                service_ip=server_info["ip"],
                service_port=server_info["port"],
                timeout=120,
            )
            rknn_converter_client.convert_onnx_to_rknn()
