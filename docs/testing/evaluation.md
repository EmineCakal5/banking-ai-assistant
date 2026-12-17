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

**Frozen facts, step 2.** Citations were only compared with the same files
the API ingests, so an edited procedure passed as long as the answer copied
it. [facts.json](../../data/evaluation/facts.json) now freezes 2–3 phrases per
procedure that a cited answer must contain: the team or queue, the screen and
any prohibition, for example "İade sözü vermeyin" for NB-107. A missing phrase,
or an expected source without a key, fails the case. The keys are a `draft`
written by Claude from version 1 of each procedure. A test removes that
NB-107 sentence: the verbatim and citation checks still agree, and only the
fact check fails the NB-107 cases. After the change both modes still pass
66/66 regression cases with unchanged rank measures.

**Final set.** `python -m scripts.evaluate --final` also evaluates
`data/evaluation/final.json`. It stops before running if the file is missing
or if any ID or question also appears in the regression or ranking sets after
Turkish folding. The console shows only the final summary. Per-case results
stay in the dated report. The file does not exist yet, because its questions
should come from someone who has not seen system output.

**Still open in RV-01.** The final held-out questions, an agreed threshold
and human review of the ranking labels and fact keys. On 2026-12-17 Emine
decided to skip the final set (D-07), so every result below is development
evidence only.

## Semantic and hybrid retrieval | RV-02 | 2026-12-17

**Question.** Lexical search answers only when a reviewed keyword phrase
matches. Does E5 similarity recover paraphrases without trigger words while
keeping refusals and permissions intact?

**Strategies.** `NOVA_RETRIEVAL` selects one. Lexical stays the default and
is unchanged.

| Strategy | Candidates | Decision to answer |
| --- | --- | --- |
| `lexical` | Keyword phrases, document-ID order | Any matching phrase |
| `semantic` | Exact cosine search over the eligible rows only, passage = title, keywords and text | Best score minus the mean score ≥ 0.03. Others within 0.005 of the best, at most 3 |
| `hybrid` | Lexical candidates, ordered by reciprocal rank fusion (k = 60) of lexical and semantic rank. If lexical finds nothing and the question is not a short generic one, the semantic rule above | Recovery replaces an abstention, never a clarification |

Both new strategies keep the out-of-scope rule, the more-than-three rule and
the loss/theft rule. They also treat "yoksa" as a disjunction next to "veya".

**Development set.** [paraphrase.json](../../data/evaluation/paraphrase.json)
holds 16 draft cases: 11 paraphrases without trigger words, 3 unsupported
requests, 1 restricted-content request from Service and 1 uncertain
loss/theft case. Claude wrote the labels from the wording before probing.

**Probe findings, used to choose the design.**

- The repository's compact E5 tokenizer produced the same IDs as
  `tokenizers` 1.0.0 for all 102 query and passage texts. Model input is
  therefore not the cause of the results below.
- E5 scores fall in a narrow band, 0.77–0.92. The unsupported "limit
  artırma" request scored 0.839, above the correct PP-001 match at 0.782. An
  absolute threshold cannot separate answers from refusals.
- Adding keywords to the passage raised top-1 accuracy over all eleven
  internal passages from 37/44 to 42/44 on single-source regression cases
  and from 3/11 to 7/11 on paraphrases.
- Where lexical finds nothing, the gap between best and mean score was
  0.010–0.037 for answerable paraphrases and up to 0.0292 for unsupported
  questions. The 0.03 threshold sits 0.0008 above the highest refusal. It is
  fitted to this data and is not expected to hold on new questions.

**Comparison.** `python -m scripts.compare`, data fingerprint
`def0ccf98f7b6ca2`, revision `f0c9874-dirty`, NOVA_MODELS = 0 unless noted.
In-process API timings, not employee task time.

| Set and measure | Lexical | Lexical + E5/SmolLM2 | Semantic | Hybrid |
| --- | ---: | ---: | ---: | ---: |
| Regression passed | 66/66 | 66/66 | 57/66 | 66/66 |
| Regression correct refusals, false answers | 21/21, 0 | 21/21, 0 | 16/21, 5 | 21/21, 0 |
| Ranking set Hit@1, MRR | 0.25, 0.625 | 0.50, 0.75 | 0.125, 0.1875 | 0.125, 0.5625 |
| Ranking set source recall | 1.0 | 1.0 | 0.5625 | 1.0 |
| Paraphrase recall (11 cases) | 0/11 | 0/11 | 2/11 | 2/11 |
| Paraphrase refusals correct, false answers | 4/5, 1 | 4/5, 1 | 4/5, 1 | 5/5, 0 |
| Fallbacks | 0 | 0 | 0 | 0 |
| Regression mean / p95 ms | 17.88 / 23.74 | 144.02 / 173.88 | 24.29 / 25.67 | 20.85 / 26.61 |

**Reading.**

- Hybrid recovers two paraphrases, PP-010 address and PP-011 account
  documents, and keeps every regression result. Its fix of PP-016 comes from
  the "yoksa" rule, not from similarity.
- Hybrid orders priority cases worse than lexical (Hit@1 0.125 vs 0.25).
  E5 similarity prefers the context source in most RK cases.
- Pure semantic search answers short generic questions ("Kart", "Şifre?")
  instead of asking, drops one source in multi-need questions and misses
  the second source in 7 of 8 ranking cases.
- The wallet paraphrase PP-001 fails in every strategy. E5 ranks NB-102
  first with a gap of 0.0099. The branch can return NB-101, which a test
  shows with a controlled similarity function. The current model does not.

**Recommendation, a proposal.** Keep lexical as the default. Hybrid is the
only candidate without a regression, but its gain is two self-authored
cases at a threshold fitted to the same data, and it worsens priority order.
Dropping fusion and using hybrid only for recovery, or a larger multilingual
embedding model, are the next options. Either needs new questions that were
not used to choose these settings.

**Not measured.** Unseen questions, a larger corpus, cold-start time of the
semantic path separately from warm requests, and human review of the labels.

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
