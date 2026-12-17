# V1 evaluation | 2026-12-17

## Local regression run

The [case file](../../data/evaluation/questions.json) contains 66 distinct
synthetic Turkish questions. Run the [evaluator](../../scripts/evaluate.py)
against a fresh temporary database. It adds an obsolete version of NB-101,
checks expected status and exact source IDs, compares four citation fields
and passage text, and scans for three markers of the restricted test document.
A missing expected citation fails the case. Results are written to ignored
local JSON files with expected and observed values per case.

| Observation | Lexical mode | Model-enabled mode |
| --- | --- | --- |
| Matching cases | 66/66 | 66/66 |
| Matching returned citations | 48/48 | 48/48 |
| Restricted marker hits outside Operations | 0 | 0 |
| Cases invoking both local models | 0 | 45 |
| Mean in-process test request including validation, ms | 12.51 | 103.17 |

Single sequential Windows run on an i5-11320H with about 8 GB RAM, CPU
inference, Python 3.14.3. The in-process timer includes the test client,
initial model load and all request outcomes. It excludes browser, remote
network and employee time. A different machine or warm cache changes timing.

## Interpretation

Both modes passed the same authored examples. Ranking affects the order of
multiple citations. The comparison checks the set of IDs and does not score
that order. No improvement in relevance has been demonstrated. Neither the
test cases nor the reference procedures are independent field evidence.

The model scores existing options. It cannot add new steps to returned text.
Matching an excerpt is not a human assessment of its suitability. The tests
do not establish general answer accuracy, hallucination rate, data loss
prevention, user satisfaction or time savings. The decision remains **hold**
until reviewers complete the [UAT protocol](uat.md) and the sponsor reviews
the [charter](../business-analysis/01-project-charter.md) conditions.

## Ranking-aware measurement | 2026-12-17

The set check above ignores order, so a change that moves the main source
from first to second place still passes. The evaluator now keeps the API
order next to that check. It reports three rank measures for answered cases.

| Measure | Definition | Business reading |
| --- | --- | --- |
| Hit@1 | Share of cases whose first source has the highest relevance grade | An employee who reads only the first source gets the main procedure |
| MRR | Mean of 1 / rank of the first highest-grade source | Rank 1 scores 1, rank 2 scores 0.5 |
| nDCG@3 | DCG of the returned top three divided by the ideal DCG, gain 2^grade − 1, discount log2(rank + 1) | 1 is the ideal order. Equal grades may appear in any order |

Cases without labels give every expected source grade 1. The 66 regression
cases therefore score 1.0 whenever their source set is correct. They cannot
show a ranking difference by construction.

**Development set.** [ranking.json](../../data/evaluation/ranking.json) adds
eight synthetic questions, RK-001 to RK-008. Each names a main need (grade 2)
and a context need (grade 1). Claude proposed the labels from the wording
before the first probe run. They are marked `draft` until Emine reviews them.
RK-008 is ambiguous: the stated goal is the address, the cause is the
password. The label was not changed after seeing results. These cases are
for development and tuning. They are reported and do not set the exit code.

**Other checks.** A response without citations must now match a known
non-answer key in [evaluate.py](../../scripts/evaluate.py). Previously any
uncited text passed the verbatim check. Each run reports fallback counts and
fails in model mode on any fallback. Every run is also kept under
`.runtime/evaluations/` with the UTC time, Git revision and mode.

| Observation, 2026-12-17 | Lexical | E5 + SmolLM2 |
| --- | ---: | ---: |
| Regression cases passed | 66/66 | 66/66 |
| Regression Hit@1, MRR and nDCG@3 | 1.0 | 1.0 |
| Ranking cases with the correct source set | 8/8 | 8/8 |
| Ranking Hit@1 | 0.25 (2/8) | 0.50 (4/8) |
| Ranking MRR | 0.625 | 0.75 |
| Ranking nDCG@3 | 0.8475 | 0.8983 |
| Fallbacks | 0 | 0 |
| Mean in-process request on the ranking set, ms | 16.03 | 119.71 |

Lexical mode returns several sources in document-number order, because
`backend/db.py` sorts eligible editions by ID and the lexical path keeps
that order. Lexical Hit@1 is correct only where the main source has the
lower number (RK-004, RK-007). The models put the main source first in
RK-001, RK-002, RK-003 and RK-005, and missed RK-004, RK-006, RK-007 and
RK-008. Eight self-authored cases are a signal, not a result. One case
moves Hit@1 by 12.5 points. The combined model stage is measured. E5 alone
versus E5 with SmolLM2 belongs to RV-03.

**Still open in RV-01.** Passage text is still compared with the files used
for ingestion, so independent expected facts are pending. There is no final
held-out set written without seeing system output, no agreed threshold and
no human review of the labels.

## Integration checks

Twenty pytest tests passed, including replay of all 15 Postman request
definitions against an isolated API. The Postman desktop runner was not
used. Streamlit AppTest verified a lost-card response and a reviewer view
with six metrics and four charts. A Docker Compose build passed the web
health check and the Swagger check. A request sent from the UI container
to the API in lexical mode returned NB-101. Model-enabled tests ran on
Windows. No concurrent load or production authentication test was performed.

## Rehearsal

The included CSV has two fictitious participants, one correct matched pair
and one failure in each mode. Expected and observed mean times for correct
attempts were 180 s and 90 s with 50% completion in each mode. The paired
reduction of 50% illustrates the calculation only. D-01 remains open for
the actual threshold.
