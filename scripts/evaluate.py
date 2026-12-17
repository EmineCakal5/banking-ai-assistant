"""Offline evaluation. Run with python -m scripts.evaluate.

questions.json is the regression set: every case must pass. ranking.json holds
development cases with graded relevance. Their rank metrics are reported but do
not decide the exit code, because no business threshold has been agreed yet.
facts.json holds frozen phrases every cited answer must contain, so a changed
procedure text cannot pass just because the evaluator reads the same files.
final.json is the held-out set. It runs only with --final and is never used
for tuning.
"""

import json
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from math import ceil, log2
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from backend.db import ROOT
from backend.ingest import load
from backend.main import create_app, local_keys
from backend.retrieval import words

DATA = ROOT / "data/evaluation"
K = 3
FIELDS = ("title", "version", "section", "text")
MARKERS = ("NB-112", "NovaKontrol", "Mor İnceleme")
FACTS = json.loads((DATA / "facts.json").read_text(encoding="utf-8"))["facts"]
# Evaluation keys for responses without evidence. They are written here rather than
# imported from the retrieval code, so changing a message is a deliberate key change.
NON_ANSWERS = {
    "clarify": {"Hangi işlem veya sorun hakkında bilgi istiyorsunuz?",
                "Kayıp mı, çalıntı mı bildirildi?",
                "Lütfen tek bir talep grubu belirtin."},
    "unanswered": {"Bu konuda doğrulanabilir bir prosedür bulamadım."},
    "out_of_scope": {"Yalnızca kurum içi prosedür bilgisi sunabilirim."},
}


def grades(case):
    """Graded relevance. Cases without labels treat every expected source as grade 1."""
    return case.get("relevance") or {doc: 1 for doc in case["sources"]}


def dcg(gains):
    return sum((2 ** grade - 1) / log2(rank + 1) for rank, grade in enumerate(gains, 1))


def ranking(ranked, labels, k=K):
    """Hit@1 and reciprocal rank of the first top-grade source, plus nDCG@k."""
    top = max(labels.values())
    first = next((rank for rank, doc in enumerate(ranked, 1) if labels.get(doc) == top), None)
    ideal = dcg(sorted(labels.values(), reverse=True)[:k])
    return {"hit_at_1": first == 1,
            "reciprocal_rank": round(1 / first, 4) if first else 0.0,
            "ndcg": round(dcg([labels.get(doc, 0) for doc in ranked[:k]]) / ideal, 4)}


def missing_facts(case, answer, facts=FACTS):
    """Frozen phrases absent from the answer. A source without a key counts as missing."""
    return [f"{doc}: {fact}" for doc in case["sources"]
            for fact in facts.get(doc, ["<no key>"]) if fact not in answer]


def score(case, status, citations, answer, reference, facts=FACTS):
    """Compare one response with its keys. Set checks ignore order; rank metrics do not."""
    ranked = [c["document_id"] for c in citations]
    valid = sum(doc in case["sources"] and all(getattr(reference[doc], f) == c[f] for f in FIELDS)
                for doc, c in zip(ranked, citations))
    if citations:
        faithful = answer == "\n\n".join(c["text"] for c in citations)
    else:  # Without evidence only a known non-answer is acceptable, never an instruction.
        faithful = status == "rejected" or answer in NON_ANSWERS.get(status, ())
    set_match = sorted(ranked) == sorted(case["sources"])
    missing = missing_facts(case, answer, facts) if case["status"] == "answered" else []
    result = {"passed": (status == case["status"] and set_match and valid == len(ranked)
                         and faithful and not missing),
              "set_match": set_match, "ranked_ids": ranked, "valid_citations": valid,
              "faithful": faithful, "missing_facts": missing}
    if case["status"] == "answered":
        result |= ranking(ranked, grades(case)) | {"relevance": grades(case)}
    return result


def cases_of(path):
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    for case in cases:
        case.setdefault("sources", list(case.get("relevance", {})))
    return cases


def overlap(final, *others):
    """Questions or IDs of the final set that also appear in another set, after Turkish
    folding. Plain casefold() would turn "KAYIP" into "kayip" and miss the copy of "Kayıp"."""
    def key(text):
        return " ".join(words(text))
    seen = {key(c[f]) for path in others for c in cases_of(path) for f in ("id", "question")}
    return sorted(c["id"] for c in cases_of(final) if {key(c["id"]), key(c["question"])} & seen)


def evaluate(folder, path=DATA / "questions.json", responder=None, minimum=50, documents=None):
    cases = cases_of(path)
    assert len({c["question"] for c in cases}) == len({c["id"] for c in cases}) == len(cases) >= minimum
    docs = list(documents) if documents is not None else load()
    reference = {d.document_id: d for d in docs}
    old = docs[0].model_copy(update={"text": "ESKİ EĞİTİM NOTU"})
    # Insert a superseded version so the obsolete case actually has a distractor.
    docs[0] = docs[0].model_copy(update={"version": 2})
    reference[docs[0].document_id] = docs[0]
    client = TestClient(create_app(folder, [old] + docs, responder))
    keys = local_keys(folder)
    results = []
    for case in cases:
        start = perf_counter()
        response = client.post("/ask", json={"question": case["question"]},
                               headers={"X-API-Key": keys[case["role"]]})
        ms = round((perf_counter() - start) * 1000, 2)
        obj = response.json()
        if response.status_code == 503:  # Strict mode: a model failure is an explicit error.
            obj = {"mode": f"error:{obj['model']}:{obj['reason']}"}
        actual = {422: "rejected", 503: "error"}.get(response.status_code) or obj["status"]
        outcome = score(case, actual, obj.get("sources", []), obj.get("answer", ""), reference)
        exposed = case["role"] != "operations" and any(m in response.text for m in MARKERS)
        outcome["passed"] = outcome["passed"] and not exposed
        results.append(dict(id=case["id"], expected=case["status"], expected_ids=case["sources"],
                            actual=actual, actual_ids=sorted(outcome["ranked_ids"]), exposed=exposed,
                            elapsed_ms=ms, mode=obj.get("mode", "validation"), **outcome))
    return results


def summarize(records):
    ranked = [r for r in records if "ndcg" in r]

    def mean(field):
        return round(sum(r[field] for r in ranked) / len(ranked), 4) if ranked else None

    answerable = [r for r in records if r["expected"] == "answered"]
    expected = sum(len(r["expected_ids"]) for r in answerable)
    refusals = [r for r in records if r["expected"] != "answered"]
    times = sorted(r["elapsed_ms"] for r in records)
    return {"cases": len(records), "passed": sum(r["passed"] for r in records),
            "citations": sum(len(r["ranked_ids"]) for r in records),
            "matched_citations": sum(r["valid_citations"] for r in records),
            "exposure_markers": sum(r["exposed"] for r in records),
            "modes": dict(Counter(r["mode"] for r in records)),
            "fallbacks": sum("-fallback" in r["mode"] for r in records),
            "source_recall": round(sum(len(set(r["ranked_ids"]) & set(r["expected_ids"]))
                                       for r in answerable) / expected, 4) if expected else None,
            "false_answers": sum(r["actual"] == "answered" for r in refusals),
            "correct_refusals": f"{sum(r['actual'] == r['expected'] for r in refusals)}/{len(refusals)}",
            "mean_request_ms": round(sum(times) / len(times), 2),
            "p95_request_ms": times[ceil(0.95 * len(times)) - 1],  # Nearest-rank percentile.
            "ranked_cases": len(ranked), "hit_at_1": mean("hit_at_1"),
            "mrr": mean("reciprocal_rank"), f"ndcg_at_{K}": mean("ndcg")}


def unexpected(records):
    """Case IDs whose answer did not come from the configured path."""
    return [r["id"] for r in records if "-fallback" in r["mode"] or r["mode"].startswith("error:")]


def verdict(mode, regression, *others):
    """Exit message for a failed run, or None. Model runs are strict about every set."""
    failed = [r["id"] for r in regression if not r["passed"]]
    if failed:
        return f"regression cases failed: {failed}"
    if mode == "models":
        affected = unexpected([r for records in (regression, *others) for r in records])
        if affected:
            return f"unexpected model fallback or error in: {affected}"
        if not any(r["mode"] == "e5+smol" for r in regression):
            return "no case used the models"
    return None


def revision():
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    try:
        return git("rev-parse", "--short", "HEAD") + ("-dirty" if git("status", "--porcelain") else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def run(args=None):
    final = "--final" in (sys.argv[1:] if args is None else args)
    mode = "models" if os.getenv("NOVA_MODELS") == "1" else "lexical"
    if final and not (DATA / "final.json").exists():
        raise SystemExit("data/evaluation/final.json is missing. Write the held-out cases first.")
    if final:  # Fail before running anything if the held-out set leaks into tuning data.
        leaked = overlap(DATA / "final.json", DATA / "questions.json", DATA / "ranking.json")
        if leaked:
            raise SystemExit(f"final cases overlap other sets: {leaked}")
    with TemporaryDirectory() as first, TemporaryDirectory() as second, TemporaryDirectory() as third:
        regression = evaluate(Path(first))
        development = evaluate(Path(second), DATA / "ranking.json", minimum=1)
        held_out = evaluate(Path(third), DATA / "final.json", minimum=1) if final else None
    created = datetime.now(timezone.utc)
    report = {"run": {"created_at": created.isoformat(timespec="seconds"), "revision": revision(),
                      "mode": mode, "k": K, "final": final},
              "summary": summarize(regression), "results": regression,
              "ranking": {"summary": summarize(development), "results": development}}
    if final:
        report["final"] = {"summary": summarize(held_out), "results": held_out}
    output = ROOT / ".runtime"
    (output / "evaluations").mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    (output / f"evaluation-{mode}.json").write_text(text, encoding="utf-8")  # Latest run.
    suffix = f"{mode}-final" if final else mode
    (output / "evaluations" / f"{created:%Y%m%dT%H%M%SZ}-{suffix}.json").write_text(text, encoding="utf-8")
    summary = report["summary"]
    print("regression", summary)
    print("ranking", report["ranking"]["summary"])
    if final:  # Only the summary: per-case final results stay in the report file.
        print("final", report["final"]["summary"])
    for result in regression:
        if not result["passed"]:
            print(result["id"], result["expected_ids"], result["actual_ids"], result["actual"],
                  result["missing_facts"])
    for result in development:
        if not result["hit_at_1"]:
            labels = result["relevance"]
            print("rank", result["id"], "expected first", max(labels, key=labels.get),
                  "got", result["ranked_ids"])
    message = verdict(mode, regression, development, *([held_out] if final else []))
    if message:
        raise SystemExit(message)


if __name__ == "__main__":
    run()
