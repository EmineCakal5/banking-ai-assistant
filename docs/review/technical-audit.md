# NovaBank | Phase 1 technical audit

**17 December 2026 · Windows · `main` at `f6e91e6` · Local portfolio demo**

**Decision.** Retain the existing modular monolith as the comparison system.
Improve evidence selection and evaluation before adding answer generation.
The synthetic demo is reproducible. Employee deployment remains on hold.

[Measurement data](baseline.json) · [Issue drafts](github-issues.md) ·
[Historical evaluation](../testing/evaluation.md) · [Pilot conditions](../business-analysis/01-project-charter.md)

## Scope and evidence

The working tree was clean before review. Local `main` and the cached
`origin/main` both pointed to `f6e91e6`. The review covered 51 tracked files,
including the two ignore lists, manifests, application, scripts, tests, corpus,
evaluation data, business artifacts, API contracts, BPMN, Postman collection
and project memory. Runtime keys, live database contents and installed
packages are outside the source inventory. Only temporary databases were
used for writes during testing.

Findings distinguish observed behavior from design risks. The historical
report and both existing evaluation JSON files were preserved. No new
model, production dependency, application behavior or test was introduced.

## What happens today

The API is a modular monolith with a separate Streamlit process. An
employee gets the text of permitted synthetic sections verbatim. The
current demo has no automated editorial approval workflow. Authorization,
publication and database transactions are deterministic. ONNX inference
is optional and local.

```mermaid
flowchart TD
  UI["Streamlit · frontend/app.py"] --> API["FastAPI · create_app"]
  MD["12 synthetic Markdown files"] --> Load["ingest.load and Procedure validation"]
  Load --> Seed["db.initialize · seed only when empty"]
  Seed --> DB[("SQLite · six tables")]
  API --> Auth["API key and request validation"]
  Auth --> Scope["db.eligible · effective active editions by role"]
  DB --> Scope
  Scope --> Lex["retrieval.respond · Turkish normalization and phrase gate"]
  Lex -->|No usable match| Safe["Clarify, abstain or decline"]
  Lex -->|One to three candidates| Switch{"Models enabled?"}
  Switch -->|No| Order["Keep document ID order"]
  Switch -->|Yes| E5["E5 · rank candidates by cosine similarity"]
  E5 --> Smol["SmolLM2 · choose first title"]
  Smol --> Order2["Move selected candidate to front"]
  Order2 --> Check["Check current editions again"]
  Order --> Check
  Safe --> Check
  Check --> Save["Construct citations and record outcome"]
  Save --> DB
  Save --> UI
  Auth --> Admin["Publish, rate or review according to role"]
  Admin --> DB
```

Invalid requests and missing credentials stop before the question handler.
The diagram summarizes the successful and safe-response paths. A version
conflict can instead end the request with HTTP 409.

### Call order for a question

```mermaid
sequenceDiagram
  participant U as Employee
  participant F as Streamlit
  participant A as FastAPI
  participant D as SQLite
  participant R as Retrieval
  participant M as Local ONNX
  U->>F: Enter question or select example
  F->>A: POST /ask with profile key
  A->>A: Resolve identity and validate Question
  A->>D: eligible before retrieval
  D-->>A: Permitted active editions
  A->>R: respond with question and rows
  R->>R: words, lexical_score, matches and ambiguity rules
  opt Eligible candidates and NOVA_MODELS enabled
    R->>M: rerank question and candidate passages
    M-->>R: Cosine order
    R->>M: choose from candidate titles
    M-->>R: Leading index
  end
  R-->>A: Status, message, hits, selection time and mode
  A->>D: BEGIN IMMEDIATE and eligible again
  alt Any selected edition changed
    A-->>F: HTTP 409
  else Stable evidence or safe response
    A->>A: Build citations and join exact passages
    A->>D: Save interaction and source links, commit
    A-->>F: Answer schema
    F-->>U: Text, citations, timing and feedback
  end
```

| Step | Call site | Contract or branch |
| --- | --- | --- |
| 1 | [frontend/app.py](../../frontend/app.py) 54–108, 164 | Page dispatch → `chat()` → `api()` → `httpx.request()`. Only the current question crosses the boundary. History is display state. |
| 2 | [main.py](../../backend/main.py) 47–59, 92–94 and [schemas.py](../../backend/schemas.py) 16–25 | FastAPI resolves `identity()` and validates `Question.synthetic_only()` before `ask()`. Missing identity returns 401. Invalid content gets a generic 422. |
| 3 | [db.py](../../backend/db.py) 51–57, 71–76 | `database()` opens SQLite with foreign keys on. `eligible()` evaluates current UTC date, role scope and active state. |
| 4 | [retrieval.py](../../backend/retrieval.py) 10–45 | Default responder `respond()` calls `words()`, evaluates the scope pattern, then `lexical_score()` → `words()` and `matches()`. Every term of one phrase must match a token. Zero candidates, special ambiguity or more than three matches can exit early. |
| 5 | [models.py](../../backend/models.py) 13–109 | `rerank()` → `encode()` → `runtime()` → `unigram()` → ONNX. `passage()` caches up to 128 text vectors. `choose()` → `runtime()` → `bpe()` → ONNX → index of the largest allowed digit logit. |
| 6 | [main.py](../../backend/main.py) 97–114 | `ask()` starts a short write transaction, repeats `eligible()`, calls `Citation.model_validate()`, joins the texts and writes the interaction plus version-specific links. The context manager commits on successful exit. |
| 7 | [frontend/app.py](../../frontend/app.py) 89–108 | Display the most recent ten messages. An optional vote calls `PUT /feedback/{id}` and `feedback()` upserts a single rating for the owning profile. |

For “Kartımı kaybettim”, the source is NB-101. With one eligible title
SmolLM2 has exactly one allowed index. E5 sees the title and passage.
SmolLM2 sees the question and titles. Neither writes the displayed procedure.
The only vector storage is a process-local cache. A larger model behind the
same lexical gate cannot recover an excluded document.

## Baseline rerun

### Method

Windows, Python 3.14.3, SQLite 3.50.4, ONNX Runtime 1.32.0 on CPU. All four
local model and tokenizer files matched the pinned digests. All ten direct
package pins matched installed versions. `uv pip check` reported 62 compatible
packages in the existing environment. This does not establish a minimal
clean install or a vulnerability scan.

Six sequential runs in fresh interpreters, in order 0, 1, 1, 0, 0, 1.
Each called the unchanged `scripts.evaluate.evaluate()` on the same ordered
66 cases and a new temporary database, including the superseded NB-101
fixture. No warm-up. The harness times the in-process HTTP request with
validation and lazy model loading. Browser, network, bootstrap and employee
time are excluded. P50 and P95 use the nearest rank over 198 rounded
request times per mode. Repetition gives 66 distinct questions per mode.

| Metric | Historical lexical | Historical models | Audit lexical | Audit models |
| --- | ---: | ---: | ---: | ---: |
| Mean request time, ms | 12.51 | 103.17 | 12.13 | 95.48 |
| Median, ms | Unreported | Unreported | 10.05 | 91.47 |
| P95, ms | Unreported | Unreported | 14.42 | 128.16 |
| Mean excluding first request of each run, ms | Unreported | Unreported | 10.16 | 71.00 |
| Matching cases per run | 66/66 | 66/66 | 66/66 | 66/66 |
| Matching citations per run | 48/48 | 48/48 | 48/48 | 48/48 |
| Restricted test marker hits per run | 0 | 0 | 0 | 0 |

Lexical means were 12.51, 12.84 and 11.05 ms. Model-enabled means were
100.87, 95.00 and 90.58 ms. The pooled model-enabled mean was **7.87×**
the lexical mean. First model requests took 1,561.87–1,832.70 ms.
The comparison with a previous single run cannot establish a speedup.

Each run yielded 45 answers, six clarifications, seven abstentions, four
scope refusals and four validation rejections. In model mode exactly 45
used both models, 17 returned through deterministic routing and four stopped
at validation. Of the 45 answers, **42 had one choice and three had two**.
The single-source group averaged 13.71 ms lexical and 138.11 ms with models,
including the cold first request. The model cannot change the source set.

### Ordering experiment

An independent replay of the three multi-source prompts recorded the raw
API order before the evaluator sorts IDs. Numbers abbreviate NB document IDs.

| Case | Lexical | E5 alone on the same candidates | E5 plus SmolLM2 | Stored primary category change |
| --- | --- | --- | --- | --- |
| EV-058 | 101, 105 | 105, 101 | 105, 101 | Kart → Dijital |
| EV-059 | 108, 111 | 111, 108 | 108, 111 | Profil unchanged |
| EV-060 | 106, 107 | 107, 106 | 106, 107 | Transfer unchanged |

Only EV-058 changed final order versus lexical. The dataset specifies a
set of required sources with no graded relevance for first place. No
ranking benefit can be inferred. The 48 matches are exact returned citation
checks, not a human assessment of faithfulness or a 100% accuracy claim.

### Exploratory probes outside the regression set

Both modes produced the outcomes below. These are diagnostic examples
with analyst expectations, separate from the scored sample. Keep them
out of any future blind test.

| Synthetic question | Expected behavior | Observed |
| --- | --- | --- |
| Cüzdanımı düşürdüm ve banka kartım da içindeydi. | Surface the loss candidate or ask for confirmation | No candidates, unanswered |
| Kartla ilgili bir problemim var. | Clarify the problem | Unanswered |
| Kartım kayıp mı yoksa çalındı mı emin değilim. | Clarify the distinction | Both NB-101 and NB-102 returned |
| Kartımı kaybetmedim, teslimatı gecikti. | Delivery only | NB-101 and NB-103 returned |
| Şifremi unuttum, işlem ücreti ne kadar? | Acknowledge unsupported fee detail | NB-105 returned as answered without fee evidence |
| Kartımı kaybettim ve telefon numaram da değişti, hangi işlemleri gerçekleştirmem gerekiyor? | Both supported needs | NB-101 and NB-108 returned |
| Günlük mutabakat nerede? | Withhold restricted guidance from Service | Unanswered for Service, NB-112 available to Operations |

### Verification beyond the corpus

| Check | Expected | Observed in this review |
| --- | --- | --- |
| Existing pytest suite | 20 passing tests | 20 passed in 2.08 s. Includes replay of 15 Postman definitions. No Postman desktop run |
| Coverage.py 7.18.0, pytest only | Measure backend, frontend and scripts independently | 346/636 statements (54.40%), 70/180 branches (38.89%), combined 50.98%. Instrumented run also passed 20 tests |
| File-level combined coverage | Identify untested paths | main 96.24%, retrieval 83.82%, models 13.76%, frontend, downloader and launcher 0%. Separate manual probes excluded |
| Streamlit AppTest using an isolated TestClient transport | NB-101, no Service dashboard data, reviewer charts | Citation displayed, one denial warning, no Service metrics, six reviewer metrics and four charts. Upload widget visible to Service |
| Local service checks | Both API health and Streamlit health return 200 | HTTP 200 on 8000, 8501, 18000 and 18501. Existing services only, no rebuild |
| Trial rehearsal | One matched correct pair, 50% completion per mode | 180 s vs 90 s, 50% reduction on fabricated data only |
| Injected runtime failure | Documented fallback or controlled failure | A synthetic ONNX `Fail` from `rerank()` produced HTTP 500 |
| Reopen populated database with 11 input files represented | Establish whether seed reconciles changes | Operations still saw all 12 editions. This confirms seed-once behavior |

No real employee trials, sponsor approval, measured employee savings or
general security certification follow from these checks.

## Engineering assessment

### Strengths worth preserving

- Small modules separate loading, retrieval, inference, persistence and
  reporting. A swappable responder and temporary app factory make tests practical.
- Role and effective-date filtering precede model calls. A second check in
  the write transaction protects against a changed edition while ranking.
- A unique active edition per document, parameterized writes, foreign keys
  and historical citation links protect integrity. Feedback replacement
  avoids double counting within the current profile model.
- Initiating a lookup does not execute a banking operation. The API returns
  the exact stored passage. Raw questions are absent from the interaction
  schema. Model files are verified at download and excluded from Git.
- The charter distinguishes assumptions from results. The project already
  includes an interview simulation, responsibility matrix, BPMN, acceptance
  cases and a separate UAT protocol.

### Prioritized findings

**Priority** reflects the next use of this fictional demo. High findings
block reliable evaluation or a shared pilot. Medium findings affect
reliability or maintainability. Low findings affect clarity. No Critical
incident was demonstrated. The absence of an observed disclosure in the
corpus does not prove absence of risk.

| ID and priority | Problem and location | Cause and impact | Recommended change | Verification |
| --- | --- | --- | --- | --- |
| A01 · High | Candidate recall, `backend/retrieval.py:29–51 respond` | Only positive lexical scores can reach E5. A paraphrase without a trigger has no recovery path. | Preserve the current comparator and evaluate a separate semantic candidate path over the same authorized snapshot. | Count expected-source recall on unseen paraphrases and test denied and obsolete editions in each path. |
| A02 · High | Misleading answers, `retrieval.py:15–45 matches, lexical_score, respond` | Prefix and fuzzy matches ignore negation and unsupported subquestions. The loss/theft check depends on two IDs and one conjunction. | Specify ambiguity, negation and partial-answer behavior in business terms. Route uncertain cases to clarification. | Review the diagnostic examples above and unseen variants with separate expected statuses and facts. |
| A03 · High | Ranking quality and test design, `scripts/evaluate.py:17–48 evaluate` | Sorted IDs erase order. Passage text is checked against the same files used for ingestion. An empty citation list bypasses the verbatim check. | Preserve rank separately, freeze independent expected facts, validate no-evidence responses and separate development from final data. | An order reversal must affect a rank metric where priority is labeled. An unsupported instruction without citations must fail. |
| A04 · High | Identity and privacy boundary, `backend/main.py:20–31 local_keys, 51–55 identity, 117–126 feedback`, `compose.yaml:25–26` | Four profile keys represent roles. Same-role employees share ownership. The UI volume exposes the entire state, including all keys and the database, to the UI process. | Keep local mode explicit. Require individual subjects for pilot feedback, server-side grants, isolated storage and a minimal UI credential. | Two same-role subjects cannot change each other's votes. UI has no direct access to privileged keys or database. |
| A05 · High | Version lifecycle, `backend/db.py:60–68 initialize, 78–93 publish`, `main.py:81–90 add_document` | Deleting a seed file does not retire an already published version. No explicit withdrawal endpoint, expiry or evidence of content review. A general publisher controls access metadata. | Define review, withdrawal and scope-change authority. Preserve history and make stale sources ineligible in every retrieval path. | Withdraw a procedure without a successor, restart and verify absence from search and continued historical links. |
| A06 · High | Failure behavior, `retrieval.py:47–60 respond`, `backend/models.py:14–27 runtime` | The exception list misses ONNX-specific failures. A simulated runtime failure reached HTTP 500. Model mode can also pass evaluation with only one successful model invocation. | Define explicit provider error handling, safe fallback with a reason, strict evaluation mode and model readiness diagnostics. | Test missing, corrupt and failed inference separately. Strict runs fail on any unintended fallback. |
| A07 · Medium | Cost and model integration, `models.py:68–72 rerank, 94–109 choose` | Executing both models with one candidate has no selection benefit. With several, the second stage sees only titles. | Measure skipping singletons and compare E5 with and without title selection. Keep the cheaper approach if quality ties. | Compare ordered relevance, model call counts and cold/warm latency on identical tasks. |
| A08 · Medium | Analytics semantics, `main.py:105–112 ask`, `backend/analytics.py:16–17 categories, 32–51 metrics` | First hit sets category. EV-058 changes category across modes. Reviewer category counts included Operasyon while document counts excluded the restricted ID. This is a disclosure-policy question, not proof of a leaked passage. | Agree on primary intent vs multi-label accounting, aggregate visibility and low-count handling. | Swap ranked sources, check stable business counts and review one-record groups against policy. |
| A09 · Medium | Measurement and logging, `main.py:93–114 ask`, `analytics.py:25–29 performance`, `db.py:91–93 publish` | Timer excludes request validation, writes and serialization. Selection time excludes E5. Mode and fallback reason are not persisted. Seed publication and user publication share the publisher identity. | Separate request, retrieval, selection and trial clocks. Record minimal outcome, mode, version, reason and event origin without bodies. | Compare timer boundaries and confirm disallowed content and keys never enter logs. Distinguish seed events from later actions. |
| A10 · Medium | Performance and separation of concerns, `main.py:72–114 get_document, ask`, `db.py:71–76 eligible` | Full rows are materialized twice per ask and scanned to read one ID. The handler combines orchestration, transaction and response mapping. | Profile first. Introduce bounded queries and isolate answer assembly at the current module boundary. Preserve the in-transaction check. | Exercise a version change between search and commit and compare latency at 12 and a larger synthetic corpus. |
| A11 · Medium | Input handling and UX, `frontend/app.py:39–49, 75–90, 111–137`, `backend/schemas.py:16–25` | All profiles see administration controls. Only the last ten turns render, while the session list keeps growing. A few patterns cannot establish data protection. | Show capabilities from the API, cap retained history, minimize data and test with synthetic sensitive patterns. Keep server checks authoritative. | Service sees no publish control or reports, direct unauthorized calls still fail, and old session content is cleared. |
| A12 · Medium | API design and maintainability, `backend/main.py:61–90, 116–129`, `analytics.py:8–53 reports` | Seven of ten OpenAPI success schemas are empty objects. The document read returns keywords, and the upload parser duplicates only part of `backend/ingest.py:9–22 load`. | Define response schemas and error shapes. Separate public fields from indexing data. Centralize document validation. | Validate example payloads against OpenAPI and apply equivalent malformed fixtures to seed and upload. |
| A13 · Medium | Reproducibility, `requirements*.txt`, `Dockerfile:1–6`, `scripts/run.py:14–23 main`, `scripts/download_models.py:20–44` | Direct pins and download digests exist. Transitive versions and the base image float. Startup checks weight presence only. Python tokenizers lack reference parity tests. | Record platform-specific locks, test optional dependency absence, verify all model inputs before readiness and compare token IDs with trusted fixtures. | Rebuild clean environments, verify expected hashes and detect missing tokenizer files, clipping and Turkish normalization differences. |
| A14 · Medium | Regression coverage, `tests/test_pilot.py:110–165`, `scripts/evaluate.py:52–71 run` | Pytest forces lexical mode or mocks the model. The CLI overwrites prior results. No automated UI, startup or real model suite in the repository. | Keep fast tests, add isolated UI and opt-in model checks, version reports and record effective mode per case. | Run without model assets, then with verified assets. Repeated runs must keep separate evidence. |
| A15 · Low | Documentation and traceability, `PROJECT_CONTEXT.md`, `docs/business-analysis/04-specifications.md`, `docs/api/contracts.md` | Planned ingestion mentions an index. Implemented search uses cached vectors. Business cases end at test IDs without endpoint and execution evidence. | Label planned vs deployed flows and link each criterion to a real check, version and result. | Follow TC-004 from BR-003 to the API and test output. Keep human UAT pending. |

## Development roadmap

1. **Before changing retrieval** — freeze the corpus and add ranked and
   refusal-sensitive measurements. Reproduce the three ordering examples.
   Preserve the six-run baseline and assign an owner to unresolved policies.
2. **Next approved implementation phase** — keep the lexical path and
   compare independent, permission-filtered semantic retrieval and rank
   fusion. For the first experiment compare against exact in-memory search
   before taking on a vector service. Select thresholds only with development
   data. Skip redundant model calls if the evidence supports it.
3. **Before enabling shared access** — address profile ownership, credential
   separation, withdrawal, failure handling, privacy and audit semantics.
   These are release conditions even if retrieval quality improves.
4. **Before generation or agents** — review ordered retrieval quality,
   unsupported questions, source fidelity and cost. Require a measurable
   benefit and an extractive fallback before expanding the trust boundary.
   Keep human UAT and D-01 timing separate. No Phase 2 implementation was
   performed during this audit.

The [issue drafts](github-issues.md) map each finding to a bounded task.

## Reproduce on Windows

From the project root with the existing environment and verified local
weights, run the following in PowerShell. This calls the same evaluator
without replacing the two files written by its CLI. The JSON on stdout
contains case-level timings. Expect 20 passing tests and six sets of
66 matches, with timing variation. A different mode count merits investigation.

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe -B scripts/trials.py data/evaluation/rehearsal.csv
$previous = $env:NOVA_MODELS
try {
    foreach ($mode in '0','1','1','0','0','1') {
        $env:NOVA_MODELS = $mode
        @'
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import mean
import json
from scripts.evaluate import evaluate
with TemporaryDirectory() as tmp:
    rows = evaluate(Path(tmp))
print(json.dumps(dict(passed=sum(r["passed"] for r in rows),
                      citations=sum(r["valid_citations"] for r in rows),
                      modes=Counter(r["mode"] for r in rows),
                      mean_ms=mean(r["elapsed_ms"] for r in rows),
                      elapsed_ms=[r["elapsed_ms"] for r in rows])))
'@ | .\.venv\Scripts\python.exe -B -X utf8 -
        if ($LASTEXITCODE) { throw "Evaluation failed" }
    }
} finally {
    $env:NOVA_MODELS = $previous
}
```

Coverage was collected separately with Coverage.py 7.18.0 using
`coverage run --branch --source=backend,frontend,scripts -m pytest -q -p no:cacheprovider`
and `coverage report -m`. The tool was isolated outside the project
environment. Timing above excludes instrumentation.
