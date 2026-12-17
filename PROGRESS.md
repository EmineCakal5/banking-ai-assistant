# Project Progress

## Current Phase

Post-V1 improvement cycle, Phase 1 technical audit completed on 2026-12-17
against `f6e91e6`. The original roadmap reached the local V1 demonstration.
The [Project Charter](docs/business-analysis/01-project-charter.md) remains
at version 1.0 for planning. Pilot authorization and human review are pending.
Emine handles commits and pushes. Wait for explicit approval before Phase 2.
The frontend redesign was committed by Emine as `2572358`. Phase 2 started
on 2026-12-17. RV-01 steps 1 and 2 are done (step 1 in `f0c9874`). RV-02
comparison and RV-06 failure handling are done and uncommitted. Phase 2 is
complete within the scope of D-06.

## Completed Tasks

- Inspected the initial checkout. The GitHub remote had no refs, and the
  local working directory contained only Git metadata.
- Reviewed the project brief and recorded scope, target roles, assumptions,
  planned architecture and the phase sequence in [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md).
- Documented mentoring, coding and verification rules in [AGENTS.md](AGENTS.md).
- Created only the business analysis directory and a first charter draft.
  Explained the purpose of a charter and how it differs from a BRD.
- Recorded Emine's D-01 decision and drafted a manual timing protocol.
- Verified the initial documentation commit `23fcaec` on local `main`.
- Recorded D-02 and distinguished the lost and stolen card examples.
- Prepared a [simulated Customer Service interview](docs/business-analysis/customer-service-interview.md)
  with five responses and candidate requirements BR-001 through BR-004.
- Drafted the [stakeholder analysis](docs/business-analysis/stakeholder-analysis.md)
  with a power–interest matrix, review questions and a RACI matrix for D-03.
- Recorded Emine's approval of the fictional responsibility assignments under D-03.
- Phase 1. Recorded D-04, the BRD, process comparisons, use cases and
  planned acceptance checks in [the specification](docs/business-analysis/04-specifications.md).
- Phase 2. Prepared the proposed [backlog](docs/agile/backlog.md) and CSV.
  No Jira account changes were made.
- Phase 3. Documented the [architecture](docs/architecture/design.md), ER
  model and [API contracts](docs/api/contracts.md).
- Phases 4–5. Tested the isolated Python environment and local FastAPI
  application. Generated per-profile keys and versioned SQLite records.
- Phases 6–7. Ingested 12 Turkish procedures. Exercised lexical and local
  ONNX ranking. Only authorized passages are eligible for selection.
- Phases 8–9. Tested Streamlit chat, document browsing, aggregate charts
  and the anonymous trial calculator using fabricated data.
- Phase 10. Ran the [automated evaluation](docs/testing/evaluation.md).
  [Employee acceptance scenarios](docs/testing/uat.md) remain pending.
- Phase 11. Built the local Docker image and ran both Compose services.
  Documented setup, demo scenarios and known limitations.
- Post-V1 Phase 1. Audited all 51 tracked files, traced the request path,
  repeated the baseline in both modes and documented 15 findings in the
  [technical audit](docs/review/technical-audit.md). The eight
  [GitHub issue drafts](docs/review/github-issues.md) are local only.
- Frontend redesign (requested 2026-12-17). Split `frontend/app.py` into
  components, views, services, utils and assets with a Streamlit theme in
  `.streamlit/config.toml`. Added a sign-in screen, role-based sidebar,
  six suggestion cards, cited answers with copy and feedback, a procedure
  library, a reviewer dashboard with date periods and a read-only settings
  page. The only backend change is an optional inclusive UTC `start`/`end`
  filter on the four report routes. Docker now ships the theme file.
- Phase 2, RV-01 step 1. The evaluator keeps API source order next to the
  set check and reports Hit@1, MRR and nDCG@3. It requires known non-answer
  messages for uncited responses, counts fallbacks and keeps dated run files.
  Eight draft priority cases in `data/evaluation/ranking.json` await review.
- Phase 2, RV-01 step 2. `data/evaluation/facts.json` freezes 2–3 required
  phrases per procedure, and cited answers must contain them. `--final`
  runs a held-out `final.json` after an overlap check. Keys are drafts.
- Phase 2, RV-02. `NOVA_RETRIEVAL` adds `semantic` and `hybrid` strategies
  next to the unchanged lexical default. `scripts/compare.py` compares four
  configurations on regression, ranking and 16 draft paraphrase cases.
  Hybrid keeps 66/66 and recovers 2/11 paraphrases. Lexical stays default.
- Phase 2, RV-06. Model failures become `ModelUnavailable` with a reason
  code and no provider message. Demo mode falls back, `NOVA_STRICT=1`
  returns 503. `/health` reports database and model readiness separately.
  Strict evaluation names the case IDs of any fallback.

## In Progress Tasks

- Review the demo permission mapping before any employee exercise.
- Validate the candidate needs and distinguish search difficulty from
  uncertainty about which document is authoritative.

## Pending Tasks

- Validate stakeholder hypotheses separately from automated checks.

## Known Issues

- Frontend gaps, proposals only. No Değerlendirme page: evaluation results
  are local files without an API (proposal `GET /evaluation/latest`). The
  UI maps keys to profiles from keys.json because there is no `GET /me`.
  The `/ask` call is synchronous, so loading shows one real stage. Documents
  have no department field, so the library filters by access level.

- No measured employee baseline, field interviews, named sponsor or pilot approval.
- The automated source comparison ignores order. Reordering can change
  reported category counts. The diagnostic probes also found negation
  errors and a simulated ONNX failure that returned HTTP 500.
- No numeric time threshold until baseline data is available. Neither
  30 seconds nor a 50% reduction has been adopted as an acceptance rule.
- The demo has shared role identities and synthetic permissions. It is
  unsuitable for real employees or data without identity and privacy work.
- Windows Application Control blocked native components in SQLAlchemy,
  tokenizers and pandas. The tested paths use sqlite3, limited Python
  tokenization and Plotly graph objects. No system policy was changed.
- The lexical candidate filter may miss paraphrases. The model reorders
  matching passages. It does not perform free-form generation.

## Test Results

| Check | Expected | Observed |
| --- | --- | --- |
| Initial repository inspection | Identify existing files and history | Only Git metadata, no commits and no remote refs |
| Document structure | Four UTF-8 Markdown files, consistent tables and valid relative links | Passed on all four files |
| Project memory | Ten context headings and eight progress headings | All 18 present |
| Charter identifiers | Four unique risk IDs and four unique decision IDs | Both sets passed |
| Time reduction from 240 seconds | 50% at 120 seconds and 87.5% at 30 seconds | Both calculations passed |
| Interview exercise | Five questions, four candidate IDs with question references, valid links | All five questions covered, four distinct IDs and nine valid repository links |
| Stakeholder analysis | One A and at least one R per activity, coverage of all four candidate requirements, valid links | All seven activities passed across nine roles, all four IDs covered and 13 links resolved in six files |
| D-03 consistency | Agreed responsibilities in all three records, launch and time threshold pending | Charter v0.5, stakeholder analysis and progress log agree. Launch and threshold remain open |
| Phase 1 | 15 BRD sections and planned coverage | 15 sections and 12 distinct test IDs checked |
| Planning and design | 11 epic entries, 10 API operations | CSV parsed, 10 operations in OpenAPI |
| Role access | 11 common documents and one Operations-only document | Service saw 11, Operations saw 12 |
| Local UI | Source-backed response and reporting | Lost card answer, six metrics and four charts observed in AppTest |
| API and regression | Pytest and expected status/source sets | 20 passed including replay of 15 Postman definitions. 66/66 cases matched in each mode |
| BPMN | Unique IDs and valid internal references | XML parsed, 67 IDs and 106 references verified |
| Docker Compose | UI health and API docs return 200, cross-container lookup returns NB-101 | All three passed using lexical mode |
| Audit rerun | 20 pytest tests and prior source checks in each mode | 20 passed. Three runs per mode each matched 66/66 cases and 48/48 citations |
| [Audit baseline](docs/review/baseline.json) | Record in-process timing separately from employee KPIs | Mean 12.13 ms lexical, 95.48 ms model-enabled. 42 of 45 answers had one candidate per run |
| Audit coverage | Measure existing pytest suite separately | 346/636 statements and 70/180 branches covered. Separate UI and model probes excluded |
| Frontend redesign pytest | Previous 20 tests pass, new unit, consistency, retrieval and AppTest flows pass | 38 passed (20 previous, 1 report-period API test, 17 frontend tests) |
| Frontend mutation check | Tests fail when reviewer gating, sign-out clearing or Markdown escaping is removed | All three mutations failed the tests. Files restored |
| Browser run, Edge via Playwright | No horizontal overflow on four pages at 1920×1080, 1366×768, 768×1024 and 390×844, no console errors | 16 of 16 page checks without overflow after stacking dashboard charts at narrow widths. No console errors |
| RV-01 evaluator self-tests | Reversed order changes rank scores with set checks stable; uncited guidance fails all 7 unanswered cases; 66/66 baseline unchanged | All passed in `tests/test_evaluation.py`. Full suite 43 passed |
| RV-01 step 2 self-tests | Removing "İade sözü vermeyin" from NB-107 fails only NB-107 cases while verbatim checks agree; every key phrase exists in its source; a case-changed copy is flagged as overlap | All passed. Full suite 46 passed |
| Evaluation after fact keys | 66/66 in both modes, rank measures unchanged | 66/66 in both modes, 0 fallbacks. Ranking Hit@1 0.25 lexical and 0.50 models, unchanged. `--final` without the file stops with a message |
| RV-02 strategy tests | Rules hold with a controlled similarity: recovery, abstention, loss/theft clarification, no clarification override, fallback, unknown strategy, encoder sees no retired or denied text | 12 passed. Removing the access filter failed both encoder tests. Full suite 58 passed |
| E5 tokenizer parity | Same IDs as `tokenizers` 1.0.0 | 102/102 texts identical |
| RV-02 comparison, real E5 | Report recall, ranking, refusals, latency, fallbacks for all strategies | Lexical 66/66, 0/11 paraphrases. Semantic 57/66, 5 false answers. Hybrid 66/66, 2/11 paraphrases, ranking Hit@1 0.125. Wallet paraphrase missed everywhere |
| RV-06 failure tests | Missing, corrupt and tokenizer damage fall back in demo and raise typed errors in strict mode; runtime failure hides the provider path; strict API 503 stores nothing; health redacts paths and keys; one fallback names EV-002 | 9 passed in `tests/test_model_failures.py`. Full suite 67 passed. Repository model files unchanged |
| RV-06 real-model checks | Strict model evaluation 66/66 exit 0; corrupt E5 copy gives fallback in demo and 503 in strict | Both observed. Health showed `malformed`, `InvalidProtobuf`, no path |
| Ranking development set, 8 draft cases | No prior target. Source sets correct in both modes | Sets 8/8 in both modes. Hit@1 0.25 lexical vs 0.50 models, MRR 0.625 vs 0.75, nDCG@3 0.8475 vs 0.8983. Signal only, self-authored labels |
| Docker image with theme | Image builds, API healthy, UI loads the theme and answers a suggestion | Separate tag and ports. Health ok, primaryColor #0F2744, NB-103 cited. The running demo stack was not touched |

No employee acceptance tests or pilot measurements have run.

## Next Steps

Phase 2 is complete within D-06. Emine reviews the draft labels (RK, PP)
and fact keys, decides whether lexical stays the default and commits the
RV-02 and RV-06 work. The final set was skipped (D-07). Open audit findings
outside D-06 remain documented limitations. Obtain trial permissions, participants and time limits before
collecting employee timings. V2 remains deferred.

## Important Decisions

- D-07. On 2026-12-17 Emine skipped the held-out final set and started
  RV-02. RV-01's third criterion stays partly open: retrieval changes are
  tuned and judged on development data only, so no blind result exists.
- D-06. On 2026-12-17 Emine limited Phase 2 to RV-01, RV-02 and RV-06, in
  that order. RV-03, RV-04, RV-05, RV-07 and RV-08 will not be done. Their
  audit findings stay open and are reported as known limitations.
- D-05. On 2026-12-17 Emine chose order-sensitive evaluation (RV-01) as the
  first Phase 2 task, before any retrieval change.
- D-04. Emine accepted the fictional plan on 2026-12-17. Start with Customer
  Service, use 10–15 documents and plan four weeks of evaluation after
  development with 50 participants across two departments. Apply the charter
  quality limits. No launch authorization was given.

- D-01. Measure the manual baseline first. Set the pilot time threshold
  after reviewing the baseline and before assisted testing.
- D-02. Emine selected lost or stolen card reports as the first pilot
  scenario. No transaction or card status change is in scope.
- D-03. Emine approved the responsibility assignments. The executive sponsor
  decides on pilot launch, the Card Operations Lead confirms content and the
  Information Security Lead approves access rules. Specific permissions and
  pilot launch remain pending.
- Prioritize business analysis before implementation. Create files as needed.
- Use a small synthetic corpus and keep the assistant informational.
- Enforce document permissions in Version 1. Detailed role management
  and agent orchestration belong to Version 2.
- Prefer local, free tools. Defer model selection until a hardware review.
