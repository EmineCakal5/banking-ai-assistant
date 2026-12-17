"""Summarize anonymized, comparable task attempts from a UTF-8 CSV file."""

import csv
import json
import math
import sys
from collections import defaultdict
from statistics import mean

FIELDS = {"participant", "department", "variant", "edition", "mode", "seconds", "outcome"}


def summarize(records):
    groups = defaultdict(lambda: {"manual": {}, "assisted": {}})
    for row in records:
        if set(row) != FIELDS or not all(row.values()):
            raise ValueError("Missing or unexpected trial fields")
        if row["outcome"] not in {"correct", "incorrect", "abandoned", "timeout"}:
            raise ValueError("Unknown outcome")
        seconds = float(row["seconds"])
        if not math.isfinite(seconds) or seconds <= 0 or row["mode"] not in {"manual", "assisted"}:
            raise ValueError("Invalid duration or mode")
        key = (row["department"], row["variant"], row["edition"])
        participants = groups[key][row["mode"]]
        if row["participant"] in participants:
            raise ValueError("Duplicate attempt")
        participants[row["participant"]] = (row["outcome"], seconds)

    result = []
    for (department, variant, edition), modes in groups.items():
        report = {"department": department, "variant": variant, "edition": edition}
        for mode, attempts in modes.items():
            valid = [t for status, t in attempts.values() if status == "correct"]
            report[mode] = {"attempts": len(attempts), "correct": len(valid),
                            "completion": len(valid) / len(attempts) if attempts else None,
                            "mean_seconds": mean(valid) if valid else None}
        manual, assisted = modes["manual"], modes["assisted"]
        paired = [pid for pid in manual.keys() & assisted.keys()
                  if manual[pid][0] == assisted[pid][0] == "correct"]
        report["matched_correct"] = len(paired)
        report["reduction_percent"] = (round(100 * (1 - sum(assisted[p][1] for p in paired)
                                                    / sum(manual[p][1] for p in paired)), 2)
                                       if paired else None)
        result.append(report)
    return result


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8-sig", newline="") as src:
        print(json.dumps(summarize(csv.DictReader(src)), indent=2, ensure_ascii=False))
