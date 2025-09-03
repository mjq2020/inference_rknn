from typing import Optional, List, Dict

import time

try:
    import rknn_infer

    RKNN = None
except ImportError:
    from rknn.api import RKNN
    import onnx

import numpy as np


class RKNNInfer:
    def __init__(
        self,
        model_path: str,
        device_id: Optional[int] = None,
        target: Optional[str] = None,
    ):
        if RKNN is None:
            self.rknn = None
        else:
            self.rknn = RKNN()
        self.model_path = model_path
        self.target = target
        self.device_id = device_id
        self.load_model(model_path)

    def load_model(self, model_path: str):
        assert model_path.endswith(".onnx"), "model path must end with .rknn"
        self.rknn = rknn_infer.RKNNInfer(model_path.replace(".onnx", ".rknn"))

    def run(
        self,
        output_names: Optional[List[str]] = None,
        input_feed: Optional[Dict[str, np.ndarray]] = None,
    ) -> np.ndarray:
        input_data = (
            list(input_feed.values())[0].transpose(0, 2, 3, 1) * 255.0
        ).astype(np.uint8)

        if RKNN is not None:
            return self.rknn.inference([input_data])
        else:
            res = [self.rknn.run(input_data[0]).reshape(1, 84, 8400)]

        return res

    def get_inputs(self):
        return [np.array([1, 3, 640, 640])]
        model = onnx.load_model(self.model_path)
        input_shape = [
            s.dim_value for s in model.graph.input[0].type.tensor_type.shape.dim
        ]
        return [np.array(input_shape)]


if __name__ == "__main__":
    rknn = RKNNInfer(
        model_path="/home/dq/github/PaddleOCR/inference/rec_onnx/rec_fc_sim_v3.onnx"
    )
    img = np.random.randint(0, 255, (1, 48, 320, 3), dtype=np.uint8)
    print(rknn.run(input_feed={"images": img}))
    print(rknn.get_inputs())
