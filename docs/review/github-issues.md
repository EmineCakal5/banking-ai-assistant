# NovaBank | GitHub issue drafts

Prepared from the [Phase 1 audit](technical-audit.md). These are local drafts.
No GitHub issues were submitted. IDs below are local references. Labels,
sizes and dependencies are proposals. Start with RV-01. RV-04 through RV-06
can be planned independently of retrieval experiments.

**Scope decision 2026-12-17 (D-06).** Emine selected RV-01, RV-02 and RV-06
in that order. RV-03, RV-04, RV-05, RV-07 and RV-08 are out of scope. Their
drafts are kept as a record of known limitations, not as planned work.

## RV-01 · Preserve source order and create independent evaluation keys

**Labels** `evaluation` `priority:high` · **Findings** A03, A14 · **Estimate** 5 points · **Depends on** none

**Problem and value.** The evaluator sorts IDs and derives text from the
collection under test. A retrieval change can silently regress the first result.

**Scope.** Retain the original 66 cases. Store ranked IDs separately from set
equality. Create independently reviewed facts, refusal keys and disjoint
development and final questions. Keep results by revision, mode and run.

**Acceptance criteria**

- [x] Given a case with labeled priority, when the order reverses, then the rank score changes while the source-set check remains stable.
- [x] Given an unsupported question, when an uncited instruction is returned, then the test fails.
- [ ] A report exposes per-case results and fallback counts. Final labels are excluded from tuning.

**Progress 2026-12-17.** The first two criteria are verified by
`tests/test_evaluation.py`. Per-case results, fallback counts and dated run
files exist. Frozen fact keys gate cited answers. The `--final` run and its
overlap guard exist. The final questions, written without seeing system
output, are pending, so the third criterion stays open.

**Done when** the original baseline can be replayed and the new checks catch both intentional regressions.

## RV-02 · Compare independent semantic retrieval with the lexical baseline

**Labels** `retrieval` `priority:high` · **Findings** A01, A02 · **Estimate** 8 points · **Depends on** RV-01

**Problem and value.** A missing trigger prevents embedding search. A negated
trigger can introduce the wrong procedure.

**Scope.** Preserve lexical mode. Compare semantic and hybrid retrieval on
the same authorized snapshot. Document normalization, candidate limits, rank
fusion and the decision to answer, clarify or abstain.

**Acceptance criteria**

- [ ] Given the wallet paraphrase, when no lexical term matches, then the semantic branch can still return NB-101 for evaluation.
- [x] Given an uncertain loss or theft, when evidence is ambiguous, then a clarification appears without unsupported steps.
- [x] Retired and denied editions never reach a candidate list or model input in any mode.

**Done when** the comparison reports recall, ranking, refusals, latency and failures on frozen data, even when the new mode loses.

**Progress 2026-12-17.** `scripts/compare.py` reports all five measures for
four configurations on fingerprinted data, see
[evaluation.md](../testing/evaluation.md). Criterion 1 is not met: the branch
returns NB-101 when similarity favours it, as a test shows, but E5-small
ranks NB-102 first for the wallet paraphrase. Criterion 2 holds for hybrid
with the real model and for both strategies in the rule test. Pure semantic
answered the real PP-016 case with NB-101. Criterion 3 is verified by an
encoder spy test and a mutation that removed the access filter.

## RV-03 · Measure the marginal benefit of each model stage

**Labels** `performance` `priority:medium` · **Findings** A07, A10 · **Estimate** 3 points · **Depends on** RV-01

**Problem and value.** Most successful queries have no ranking choice. Repeated full-row reads grow with the collection.

**Scope.** Profile database reads and compare lexical, E5 and title selection on identical input. Evaluate a single-candidate shortcut.

**Acceptance criteria**

- [ ] Given one eligible passage, when the shortcut runs, then the answer and citation remain identical with no title-selection call.
- [ ] Report cold and warm timings separately for zero, one and multiple candidates at two corpus sizes.
- [ ] A changed edition between lookup and commit still prevents stale citations.

**Done when** the team can choose a default from measured quality and cost.

## RV-04 · Separate employee ownership from role-based permissions

**Labels** `privacy` `priority:high` · **Findings** A04, A11 · **Estimate** 5 points · **Depends on** none

**Problem and value.** A shared role identity cannot distinguish two employees who need separate feedback ownership.

**Scope.** Separate subject and role, limit UI state access, bound chat retention and show controls according to capabilities. Retain backend enforcement.

**Acceptance criteria**

- [ ] Given two users in the same role, when one attempts to modify the other's rating, then the original rating is unchanged.
- [ ] The UI cannot read privileged keys or the SQLite database. Switching identity clears the prior conversation.
- [ ] Service sees no publisher or reviewer controls. API denial tests still pass.

**Done when** role and ownership tests run against isolated synthetic users and the deployment boundary is documented.

## RV-05 · Define authorized publication and retirement

**Labels** `documents` `priority:high` · **Findings** A05, A12 · **Estimate** 5 points · **Depends on** none

**Problem and value.** A valid edition can become obsolete without a replacement. Editing the initial folder does not retire it.

**Scope.** Specify the authority for content and scope changes, unify metadata validation and record retirement by edition.

**Acceptance criteria**

- [ ] Given a withdrawn edition, when a new search runs after restart, then it cannot be returned. Historical links remain valid.
- [ ] A rejected publication leaves the prior edition active. Unapproved scope changes fail safely.
- [ ] Seed and upload reject the same mismatched metadata.

**Done when** lifecycle tests cover publication, replacement, withdrawal and access review.

## RV-06 · Make inference failures observable and safe

**Labels** `reliability` `priority:high` · **Findings** A06, A09, A13 · **Estimate** 3 points · **Depends on** none

**Problem and value.** An ONNX provider error can produce a generic 500. An unnoticed fallback can mislabel benchmark evidence.

**Scope.** Define readiness, typed failures, safe fallback and strict evaluation. Record model status without questions or credentials.

**Acceptance criteria**

- [x] Missing files, malformed assets and simulated runtime failures have explicit outcomes in demo and strict modes.
- [x] Given one unexpected fallback, when strict evaluation ends, then it fails with the affected case ID.
- [x] Health diagnostics distinguish database readiness and optional model readiness without leaking paths or keys.

**Done when** failure tests and redacted example diagnostics accompany the behavior.

**Progress 2026-12-17.** Before the change a corrupt or truncated ONNX file
raised `InvalidProtobuf`, which is not a subclass of the caught exceptions,
and its message held the full file path. `backend/models.py` now converts
every failure to `ModelUnavailable` with a reason code. Tests in
`tests/test_model_failures.py` cover missing, corrupt and tokenizer damage,
a provider runtime failure, the strict 503, health redaction and the
strict evaluation message. The redacted example is in
[contracts.md](../api/contracts.md#model-failures-and-readiness).

## RV-07 · Keep business counts independent of display order

**Labels** `analytics` `priority:medium` · **Findings** A08, A09 · **Estimate** 3 points · **Depends on** none

**Problem and value.** EV-058 changes the recorded category when the ranking order changes. The business cannot attribute trend changes reliably.

**Scope.** Agree on the unit of counting, visibility of restricted aggregates and treatment of multi-topic questions. Separate task, API, retrieval and model clocks.

**Acceptance criteria**

- [ ] Given the same EV-058 source set in two orders, when the reviewer runs the same report, then topic counts remain stable.
- [ ] Totals reconcile under the documented counting rule. A single restricted event satisfies the agreed aggregate visibility policy.
- [ ] Reports identify the duration boundary, sample count and active mode.

**Done when** documented SQL examples and tests reconcile on the same fixture.

## RV-08 · Make contracts, setup and test evidence reproducible

**Labels** `engineering` `priority:medium` · **Findings** A12, A13, A14, A15 · **Estimate** 5 points · **Depends on** RV-01

**Problem and value.** Seven success schemas are unspecified and the automated suite does not exercise the UI or real inference.

**Scope.** Type API responses, record dependency resolution and model fixtures, add fast UI checks and an opt-in real-model run. Link business criteria to evidence.

**Acceptance criteria**

- [ ] All ten OpenAPI success schemas have concrete types and match the examples.
- [ ] Fresh lexical setup passes without model files. A model-enabled run checks tokenizer parity and reports its mode coverage.
- [ ] The trace for TC-004 connects BR-003 to the endpoint, test name, result and revision. Human acceptance remains a separate field.

**Done when** a reviewer can reproduce a clean setup and follow a linked result without access to local secrets.
