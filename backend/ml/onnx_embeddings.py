
import numpy as np
import onnxruntime as ort

from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer


class OnnxEmbeddingModel:

    def __init__(self, model_name):

        try:
            model_path = hf_hub_download(
                repo_id=model_name,
                filename="onnx/model.onnx"
            )

            tokenizer_path = hf_hub_download(
                repo_id=model_name,
                filename="tokenizer.json"
            )

            self.tokenizer = Tokenizer.from_file(
                tokenizer_path
            )

            self.tokenizer.enable_truncation(
                max_length=256
            )

            self.tokenizer.enable_padding(
                pad_id=0,
                pad_token="[PAD]"
            )

            options = ort.SessionOptions()
            options.intra_op_num_threads = 1
            options.inter_op_num_threads = 1

            self.session = ort.InferenceSession(
                model_path,
                sess_options=options,
                providers=["CPUExecutionProvider"]
            )

        except Exception as exc:
            raise RuntimeError(
                "Unable to load ONNX embedding model"
            ) from exc

    def encode(
        self,
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    ):

        batches = []

        for start in range(0, len(texts), 16):

            encoded = self.tokenizer.encode_batch(
                texts[start:start + 16]
            )

            inputs = {
                "input_ids": np.array(
                    [item.ids for item in encoded],
                    dtype=np.int64
                ),
                "attention_mask": np.array(
                    [item.attention_mask for item in encoded],
                    dtype=np.int64
                ),
                "token_type_ids": np.array(
                    [item.type_ids for item in encoded],
                    dtype=np.int64
                )
            }

            required_inputs = {
                item.name for item in self.session.get_inputs()
            }

            model_inputs = {
                key: value
                for key, value in inputs.items()
                if key in required_inputs
            }

            token_embeddings = self.session.run(
                None,
                model_inputs
            )[0]

            mask = inputs["attention_mask"][
                ..., None
            ].astype(np.float32)

            embeddings = (
                (token_embeddings * mask).sum(axis=1)
                / np.maximum(mask.sum(axis=1), 1e-9)
            )

            if normalize_embeddings:

                norms = np.linalg.norm(
                    embeddings,
                    axis=1,
                    keepdims=True
                )

                embeddings = embeddings / np.maximum(
                    norms, 1e-12
                )

            batches.append(embeddings)

        if not batches:
            return np.empty((0, 384), dtype=np.float32)

        return np.concatenate(batches, axis=0)
