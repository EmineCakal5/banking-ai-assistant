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
