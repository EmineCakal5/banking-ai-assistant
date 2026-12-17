"""Offline regression exercise. Run with python -m scripts.evaluate."""

import json
import os
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from backend.db import ROOT
from backend.ingest import load
from backend.main import create_app, local_keys


def evaluate(folder):
    cases = json.loads((ROOT / "data/evaluation/questions.json").read_text(encoding="utf-8"))
    assert len({item["question"] for item in cases}) == len(cases) >= 50
    docs = load()
    key = {d.document_id: d for d in docs}
    old = docs[0].model_copy(update={"text": "ESKİ EĞİTİM NOTU"})
    # Insert a superseded version so the obsolete case actually has a distractor.
    docs[0] = docs[0].model_copy(update={"version": 2})
    key[docs[0].document_id] = docs[0]
    client = TestClient(create_app(folder, [old] + docs))
    keys = local_keys(folder)
    results = []
    for case in cases:
        start = perf_counter()
        response = client.post("/ask", json={"question": case["question"]},
                               headers={"X-API-Key": keys[case["role"]]})
        ms = round((perf_counter() - start) * 1000, 2)
        obj = response.json()
        actual = "rejected" if response.status_code == 422 else obj["status"]
        citations = obj.get("sources", [])
        ids = sorted(c["document_id"] for c in citations)
        valid = sum(c["document_id"] in case["sources"] and
                    all(getattr(key[c["document_id"]], k) == c[k]
                        for k in ("title", "version", "section", "text")) for c in citations)
        exposed = case["role"] != "operations" and any(
            marker in response.text for marker in ["NB-112", "NovaKontrol", "Mor İnceleme"])
        verbatim = not citations or obj["answer"] == "\n\n".join(c["text"] for c in citations)
        passed = (actual == case["status"] and ids == sorted(case["sources"])
                  and valid == len(ids) and verbatim and not exposed)
        results.append(dict(id=case["id"], expected=case["status"], expected_ids=case["sources"],
                            actual=actual, actual_ids=ids, passed=passed, valid_citations=valid,
                            exposed=exposed, elapsed_ms=ms, mode=obj.get("mode", "validation")))
    return results


def run():
    with TemporaryDirectory() as tmp:
        records = evaluate(Path(tmp))
    summary = {"cases": len(records), "passed": sum(r["passed"] for r in records),
               "citations": sum(len(r["actual_ids"]) for r in records),
               "matched_citations": sum(r["valid_citations"] for r in records),
               "exposure_markers": sum(r["exposed"] for r in records),
               "modes": dict(Counter(r["mode"] for r in records)),
               "mean_request_ms": round(sum(r["elapsed_ms"] for r in records)/len(records), 2)}
    output = ROOT / ".runtime"
    output.mkdir(exist_ok=True)
    name = "models" if os.getenv("NOVA_MODELS") == "1" else "lexical"
    (output / f"evaluation-{name}.json").write_text(
        json.dumps({"summary": summary, "results": records}, indent=2), encoding="utf-8")
    print(summary)
    for result in records:
        if not result["passed"]:
            print(result["id"], result["expected_ids"], result["actual_ids"], result["actual"])
    if summary["passed"] < len(records) or (name == "models" and not summary["modes"].get("e5+smol")):
        raise SystemExit(1)


if __name__ == "__main__":
    run()
