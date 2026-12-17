"""Optional offline inference. Only model data files are read from disk.

Every failure inside this module leaves it as ModelUnavailable with a reason code.
Callers decide between a safe fallback and a strict failure. Reason codes and exception
class names are safe to show. Messages are not, because providers embed file paths.
"""

import json
import os
import re
import unicodedata
from functools import lru_cache, wraps

from .db import ROOT

MODEL_DIR = ROOT / ".runtime" / "models"
FILES = ("model_int8.onnx", "tokenizer.json")
REASONS = ("missing", "dependency", "malformed", "runtime")
# Process-local status for /health. Never holds questions, paths or messages.
STATUS = {name: {"state": "not_loaded", "failures": 0, "last_error": None} for name in ("e5", "smol")}


class ModelUnavailable(Exception):
    def __init__(self, model, reason, error=None):
        super().__init__(f"{model} unavailable: {reason}")
        self.model, self.reason, self.error = model, reason, error


def strict():
    return os.getenv("NOVA_STRICT") == "1"


def enabled():
    return os.getenv("NOVA_MODELS") == "1" or os.getenv("NOVA_RETRIEVAL", "lexical") != "lexical"


def readiness():
    """Model state without loading anything. Files are only checked for presence."""
    def state(name):
        current = dict(STATUS[name])
        if current["state"] == "not_loaded" and not all((MODEL_DIR / name / f).is_file() for f in FILES):
            current["state"] = "missing"
        return current
    return {"enabled": enabled(), "strict": strict(), "e5": state("e5"), "smol": state("smol")}


def guarded(name):
    """Turn any failure of a model call into ModelUnavailable and record its status."""
    def decorate(function):
        @wraps(function)
        def call(*args, **kwargs):
            try:
                result = function(*args, **kwargs)
            except ModelUnavailable as exc:
                failure = exc
            except Exception as exc:  # Provider errors do not share a base class.
                failure = ModelUnavailable(name, "runtime", type(exc).__name__)
            else:
                STATUS[name]["state"] = "ready"
                return result
            STATUS[failure.model] |= {"state": failure.reason, "last_error": failure.error,
                                      "failures": STATUS[failure.model]["failures"] + 1}
            raise failure from None  # Drop the provider message and its file path.
        return call
    return decorate


@lru_cache(maxsize=2)
def runtime(name):
    folder = MODEL_DIR / name
    if not all((folder / f).is_file() for f in FILES):
        raise ModelUnavailable(name, "missing")
    try:
        import numpy  # noqa: F401  Inference needs both packages.
        import onnxruntime as ort
    except ImportError as exc:
        raise ModelUnavailable(name, "dependency", type(exc).__name__) from None
    try:
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        session = ort.InferenceSession(str(folder / "model_int8.onnx"), options,
                                       providers=["CPUExecutionProvider"])
        spec = json.loads((folder / "tokenizer.json").read_text(encoding="utf-8"))["model"]
        if name == "e5":
            return session, {piece: (i, weight) for i, (piece, weight) in enumerate(spec["vocab"])}
        return session, (spec["vocab"], {pair: i for i, pair in enumerate(spec["merges"])})
    except Exception as exc:
        raise ModelUnavailable(name, "malformed", type(exc).__name__) from None


def unigram(text, vocab):
    """Viterbi segmentation for the short Turkish pilot inputs."""
    normalized = unicodedata.normalize("NFKC", text)
    sentence = "▁" + "▁".join(normalized.split())
    best = [(float("-inf"), 0, 3)] * (len(sentence) + 1)
    best[0] = (0, 0, 0)
    for end in range(1, len(sentence) + 1):
        for start in range(max(0, end - 32), end):
            entry = vocab.get(sentence[start:end])
            if not entry and start != end - 1:
                continue
            index, score = entry or (3, -100)
            score += best[start][0]
            if score > best[end][0]:
                best[end] = score, start, index
    result, pos = [], len(sentence)
    while pos:
        _, pos, index = best[pos]
        result.append(index)
    return [0] + result[::-1][:254] + [2]


@guarded("e5")
def encode(text):
    import numpy as np
    session, vocab = runtime("e5")
    ids = np.asarray([unigram(text, vocab)], dtype=np.int64)
    inputs = {"input_ids": ids, "attention_mask": np.ones_like(ids),
              "token_type_ids": np.zeros_like(ids)}
    output = session.run(None, {i.name: inputs[i.name] for i in session.get_inputs()})[0]
    vector = output[0].mean(axis=0)
    return vector / max(np.linalg.norm(vector), 1e-9)


@lru_cache(maxsize=128)
def passage(text):
    return encode("passage: " + text)


def rerank(question, candidates):
    query = encode("query: " + question)
    scored = [(doc, float(query @ passage(doc["title"] + " " + doc["text"])))
              for doc, _ in candidates]
    return sorted(scored, key=lambda item: -item[1])


def document_text(doc):
    """Passage text for semantic search. Keywords add the reviewed vocabulary to the body."""
    return f"{doc['title']}. {', '.join(doc['keywords'].splitlines())}. {doc['text']}"


def similarities(question, rows):
    """Exact cosine similarity against every eligible row, highest first. Only the rows
    passed in are encoded, so unauthorized and retired editions never reach the model."""
    query = encode("query: " + question)
    scored = [(doc, float(query @ passage(document_text(doc)))) for doc in rows]
    return sorted(scored, key=lambda item: -item[1])


def bpe(text, vocab, ranks):
    """Byte-level merges for the fixed instruction template and Turkish text."""
    direct = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    table = {x: chr(x) for x in direct}
    for i, b in enumerate(x for x in range(256) if x not in direct):
        table[b] = chr(256 + i)
    result = []
    for part in re.findall(r" ?[^\W\d_]+|\d| ?[^\s\w]+|_|\s", text):
        pieces = [table[b] for b in part.encode()]
        while len(pieces) > 1:
            score, i = min((ranks.get(a + " " + b, 10**9), i)
                           for i, (a, b) in enumerate(zip(pieces, pieces[1:])))
            if score == 10**9:
                break
            pieces[i:i+2] = [pieces[i] + pieces[i+1]]
        result.extend(vocab[p] for p in pieces)
    return result


@guarded("smol")
def choose(question, titles):
    """Constrained next-token generation. Only valid evidence numbers can win."""
    import numpy as np
    session, (vocab, ranks) = runtime("smol")
    choices = "\n".join(f"{i}. {title}" for i, title in enumerate(titles, 1))
    prompt = f"user\nReturn the most relevant procedure number only.\n{question}\n{choices}"
    tokens = [1] + bpe(prompt, vocab, ranks) + [2, 1] + bpe("assistant\n", vocab, ranks)
    ids = np.asarray([tokens], dtype=np.int64)
    data = {"input_ids": ids, "attention_mask": np.ones_like(ids),
            "position_ids": np.arange(ids.size, dtype=np.int64)[None, :]}
    for arg in session.get_inputs():
        if arg.name.startswith("past_key_values"):
            data[arg.name] = np.zeros((1, arg.shape[1], 0, arg.shape[3]), dtype=np.float32)
    logits = session.run(["logits"], {arg.name: data[arg.name] for arg in session.get_inputs()})[0]
    scores = [logits[0, -1, vocab[str(i)]] for i in range(1, len(titles)+1)]
    return int(np.argmax(scores))
