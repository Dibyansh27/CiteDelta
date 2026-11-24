"""Lazy, revision-pinned CPU inference. Download only the model actually requested."""
from functools import cached_property, lru_cache

ENCODER = ("sentence-transformers/all-MiniLM-L6-v2", "1110a243fdf4706b3f48f1d95db1a4f5529b4d41")
VERIFIER = ("cross-encoder/nli-deberta-v3-small", "fa2804872c3b4bd748f38c0185cc85775361e735")
RERANKER = ("cross-encoder/ms-marco-MiniLM-L-6-v2", "233902d25c440f23af6f7d6e94d2946bac0bee0a")


class Models:
    def _load(self, spec):
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer
        def get(name):
            return hf_hub_download(spec[0], name, revision=spec[1])
        tokenizer = Tokenizer.from_file(get("tokenizer.json"))
        tokenizer.enable_padding(pad_id=0, pad_token="[PAD]")
        tokenizer.enable_truncation(max_length=256 if spec == ENCODER else 512)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        session = ort.InferenceSession(get("onnx/model_quint8_avx2.onnx"), options, providers=["CPUExecutionProvider"])
        return tokenizer, session

    @cached_property
    def encoder(self):
        return self._load(ENCODER)

    @cached_property
    def verifier(self):
        return self._load(VERIFIER)

    @cached_property
    def reranker(self):
        return self._load(RERANKER)

    def relevance(self, query, candidates):
        logits, _, _ = self._run(self.reranker, [(query, text) for text in candidates])
        return logits[:, 0].tolist()

    def _run(self, backend, texts):
        import numpy as np
        tokenizer, session = backend
        batch = tokenizer.encode_batch(texts)
        data = {"input_ids": [x.ids for x in batch], "attention_mask": [x.attention_mask for x in batch],
                "token_type_ids": [x.type_ids for x in batch]}
        inputs = {i.name: np.asarray(data[i.name], dtype=np.int64) for i in session.get_inputs()}
        return session.run(None, inputs)[0], np.asarray(data["attention_mask"]), any(x.overflowing for x in batch)

    def embed(self, texts):
        import numpy as np
        vectors = []
        for start in range(0, len(texts), 16):
            hidden, mask, _ = self._run(self.encoder, texts[start:start+16])
            pooled = (hidden * mask[:, :, None]).sum(1) / mask.sum(1)[:, None].clip(1)
            vectors.extend(pooled / np.linalg.norm(pooled, axis=1, keepdims=True).clip(1e-12))
        return np.asarray(vectors)

    @lru_cache(maxsize=1024)
    def verify(self, evidence, claim):
        import numpy as np
        logits, _, truncated = self._run(self.verifier, [(evidence, claim)])
        p = np.exp(logits[0] - logits[0].max())
        p /= p.sum()
        return {**{k: float(v) for k, v in zip(("contradiction", "entailment", "neutral"), p)},
                "truncated": truncated}
