# Version 1 | Requirements and planned checks

All scenarios use fictional data. IDs refer to the [BRD](02-business-requirements.md).
The expected results below describe planned tests. No user sign-off is implied.

## Functional requirements

| ID | Required behavior |
| --- | --- |
| FR-001 | Validate Turkish questions. Reject blank, oversized or sensitive input. |
| FR-002 | Select effective, active sections allowed by the authenticated role before retrieval. |
| FR-003 | Return supported instructions with exact title, ID, version, section and excerpt. |
| FR-004 | Clarify ambiguous intent. Abstain on missing evidence without disclosing protected details. |
| FR-005 | Accept one editable rating per own interaction. |
| FR-006 | Publish versioned synthetic procedures through an authorized role and exclude superseded versions. |
| FR-007 | Report aggregate activity, outcomes, latency, source use, ratings and categories to authorized reviewers. |
| FR-008 | Capture manual and assisted trial outcomes separately from service telemetry. |

## Non-functional requirements and business rules

| ID | Rule or verification |
| --- | --- |
| NFR-001 | Zero unauthorized disclosure. Test unknown identity, cross-user actions and restricted documents. |
| NFR-002 | No raw question, secret or customer details in application logs or interaction records. Inspect test storage. |
| NFR-003 | Measure mean response latency against the proposed five-second target on named hardware. |
| NFR-004 | Review supported claims and citations against D-04 thresholds. |
| RULE-001 | Missing access grants no visibility. Denied sources cannot be cited or identified through errors. |
| RULE-002 | Only the active effective version is eligible. Preserve prior citation provenance for audit. |
| RULE-003 | Give guidance only. Do not execute operations or infer access from prompt text. |
| RULE-004 | Compare verified task outcomes using D-01. Count failures separately. |

## Use cases

| ID | Actor and precondition | Main path | Alternative and outcome |
| --- | --- | --- | --- |
| UC-001 | Authorized employee with clear question | Find evidence, read instruction, verify section | No evidence leads to UC-002 |
| UC-002 | Employee with unclear or unsupported task | Ask for clarification or report insufficient evidence | Sensitive input rejected before processing |
| UC-003 | Owner of an interaction | Submit or change rating | Deny another user's interaction |
| UC-004 | Authorized publisher with reviewed source | Validate metadata, publish new version, check visibility | Reject duplicates or invalid data without replacing active version |
| UC-005 | Reviewer with aggregate access | Compare outcomes, latency and topics | Show unavailable measures for empty samples |

## Stories

- US-001 — As a call handler, I want to distinguish loss and theft, so that I can verify the right instruction.
- US-002 — As an employee, I want to see the applicable source, so that I can check the instruction.
- US-003 — As an employee, I want explicit uncertainty, so that I can avoid unsupported advice.
- US-004 — As a manager, I want task and service measures separated, so that I can judge pilot value.
- US-005 — As a reader, I want to rate a result, so that weak answers can be identified.
- US-006 — As a publisher, I want to replace outdated content, so that staff see current guidance.

## Acceptance criteria and traceability

| Test | Criterion | Need | Use case | Story | Requirements | Given | When | Then |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | AC-001 | BR-001 | UC-001 | US-001 | FR-002, FR-003 | Separate loss and theft keys | Each question is submitted | Each expected section appears |
| TC-002 | AC-002 | BR-002 | UC-001 | US-002 | FR-003, NFR-004 | A permitted source | Employee opens the citation | All four fields and excerpt match |
| TC-003 | AC-003 | BR-003 | UC-002 | US-003 | FR-004 | Ambiguous card question | Submitted without detail | Request clarification without steps |
| TC-004 | AC-004 | BR-003 | UC-002 | US-003 | FR-002, NFR-001 | Only restricted evidence | Unprivileged reader asks | No restricted data or steps |
| TC-005 | AC-005 | BR-003 | UC-002 | US-003 | FR-001, NFR-002 | Sensitive digits | Question submitted | Reject without echo or persistence |
| TC-006 | AC-006 | BR-004 | UC-005 | US-004 | FR-007, NFR-003 | Several outcomes | Reviewer opens report | Totals reconcile and latency is separate |
| TC-007 | AC-007 | BR-005 | UC-003 | US-005 | FR-005 | Existing own rating | Employee changes it | Only latest rating counts |
| TC-008 | AC-008 | BR-006 | UC-004 | US-006 | FR-006 | Active procedure | New version published | Old text disappears from new results |
| TC-009 | AC-009 | BR-005 | UC-003 | US-005 | FR-005, NFR-001 | Someone else's interaction | Rating attempted | No change |
| TC-010 | AC-010 | BR-004 | UC-005 | US-004 | FR-008 | Correct and timed-out tasks | Calculate completion | Timeout counts in denominator only |
| TC-011 | AC-011 | BR-003 | UC-002 | US-003 | FR-004 | Missing evidence | Unsupported question submitted | Abstain without fabricated steps |
| TC-012 | AC-012 | BR-006 | UC-004 | US-006 | FR-006 | Active procedure | Duplicate version submitted | Reject and preserve active content |
