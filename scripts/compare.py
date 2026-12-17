"""Compare retrieval strategies on the same frozen data. Run with python -m scripts.compare.

Each configuration answers the regression, ranking and paraphrase sets through the
real API with a fresh database. The report is kept under .runtime/comparisons/ with
a fingerprint of the corpus and evaluation files, so a later run can show that it
measured the same data. The exit code does not depend on which strategy wins.
"""

import hashlib
import json
import os
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.db import ROOT
from scripts.evaluate import DATA, K, revision, summarize, evaluate

CONFIGS = {"lexical": ("lexical", "0"), "lexical+models": ("lexical", "1"),
           "semantic": ("semantic", "0"), "hybrid": ("hybrid", "0")}
SETS = {"regression": ("questions.json", 50), "ranking": ("ranking.json", 1),
        "paraphrase": ("paraphrase.json", 1)}
COLUMNS = ("passed", "source_recall", "hit_at_1", "mrr", f"ndcg_at_{K}", "correct_refusals",
           "false_answers", "fallbacks", "mean_request_ms", "p95_request_ms")


def fingerprint():
    files = sorted((ROOT / "data/documents").glob("*.md")) + [DATA / f for f, _ in SETS.values()]
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.name.encode() + path.read_bytes())
    return digest.hexdigest()[:16]


@contextmanager
def environment(**values):
    previous = {key: os.environ.get(key) for key in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def compare(configs=CONFIGS):
    report = {}
    for name, (strategy, models) in configs.items():
        with environment(NOVA_RETRIEVAL=strategy, NOVA_MODELS=models), TemporaryDirectory() as tmp:
            results = {label: evaluate(Path(tmp) / label, DATA / file, minimum=minimum)
                       for label, (file, minimum) in SETS.items()}
        report[name] = {label: {"summary": summarize(rows), "results": rows}
                        for label, rows in results.items()}
    return report


def table(report):
    lines = []
    for label in SETS:
        lines += [f"\n{label}", "| config | " + " | ".join(COLUMNS) + " |",
                  "|---" * (len(COLUMNS) + 1) + "|"]
        for name, sets in report.items():
            summary = sets[label]["summary"]
            cells = [f"{summary['passed']}/{summary['cases']}" if c == "passed" else str(summary[c])
                     for c in COLUMNS]
            lines.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def run():
    created = datetime.now(timezone.utc)
    report = {"run": {"created_at": created.isoformat(timespec="seconds"), "revision": revision(),
                      "data": fingerprint(), "k": K},
              "configs": compare()}
    output = ROOT / ".runtime" / "comparisons"
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"{created:%Y%m%dT%H%M%SZ}.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("data", report["run"]["data"], "revision", report["run"]["revision"], "->", path.name)
    print(table(report["configs"]))


if __name__ == "__main__":
    run()
