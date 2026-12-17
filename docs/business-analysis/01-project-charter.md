# NovaBank | Banking Knowledge Assistant

**Project Charter · Version 1.0 · Fictional planning baseline**

| Item | Proposal |
| --- | --- |
| Purpose | Define the pilot problem, scope and evaluation plan for requirements analysis |
| Prepared by | Emine Çakal, portfolio project |
| Pilot participants | 50 employees across Customer Service and Operations |
| Decision owners (D-03) | Executive sponsor for pilot approval, Card Operations Lead for content and Information Security Lead for access |
| Pilot approval | Pending. No sponsor review or pilot has taken place |

## 1. Business problem

A caller reports a lost or stolen card. While the caller waits, an employee must locate
the applicable procedure, confirm that it is current and find the section
that applies. A quick search can still leave the employee uncertain about
which instruction to follow. Consulting a colleague may prolong the call.

In the NovaBank scenario, 5,000 employees across 250 branches have access to
a knowledge base of 1,200 procedures. The bank assumes 8,000 daily searches
and a four-minute average search time. These figures are fictional. The
frequency of delays, obsolete instructions and escalations is unknown.

## 2. Purpose and expected value

Help employees verify the right instruction while handling a request.
The pilot will examine whether easier access to current evidence reduces
search time while preserving accuracy and respecting permissions.
Reduced customer waiting time and fewer operational errors are potential
benefits that would require separate evidence.

## 3. Pilot scope

| Included | Excluded |
| --- | --- |
| Turkish questions from employees in the two pilot departments | A public customer chatbot or bank-wide rollout |
| A small set of synthetic Turkish procedures, starting with lost or stolen card reports | Importing all 1,200 procedures or using confidential or real customer data |
| Guidance supported by current, permitted sources, with title, ID, section and version | Blocking cards, moving funds, opening accounts, approving credit or updating records |
| Clarification, an explicit lack of evidence or a source-supported referral when needed | Guessing missing steps, exposing restricted content or authorizing access through a language model |
| Employee feedback and aggregate measures of time and answer quality | Autonomous agents and advanced role administration |

### First pilot scenario — Lost or stolen card report

An employee receiving the report needs to find and verify the applicable
instruction while the caller waits. The assistant provides guidance only.
It cannot block a card or change its status.

For the manual baseline, prepare two separate prompts. In one, the caller
has lost the card. In the other, the caller reports theft. Check each
against its own expected answer. The synthetic procedures will determine
whether the instructions or sections differ.

For each answerable case, the employee must identify the correct instruction
and cite the current, permitted document by title, ID, version and section.
If the only source is expired or restricted, the assistant must withhold
unsupported instructions and avoid disclosing restricted content. Evaluate
that case separately from the time to find an available instruction.

## 4. How to evaluate the pilot

### Establish the manual baseline first

1. Agree on tasks, permitted documents, the correct section and version for
   each task, and a time limit. Include similar-looking procedures so the
   participant has to choose a source. Use only synthetic material.
2. Give each participant a Turkish task and access to the document collection
   without the assistant. Start timing when the task appears. Stop at final
   submission of the instruction, document title, ID, version and section, or on
   timeout or abandonment. Check correctness against the answer key.
3. Record anonymous participant code, department, task ID, document set
   version, elapsed seconds and outcome (correct, incorrect, abandoned or
   timed out). Keep names and raw customer details out of the record.
4. Report mean seconds for correct attempts, counts by outcome and correct
   attempts divided by all attempts, by task and department. With no correct
   attempts, report the mean as unavailable. Label any solo rehearsal as a
   rehearsal. It cannot establish employee performance.
5. Review the baseline and set the pilot threshold before evaluating the
   assistant. Use equivalent tasks of comparable difficulty, permissions
   and document versions to limit the effect of remembering an answer.

### Candidate indicators

| Measure | Proposed target | Evidence | Actual |
| --- | --- | --- | --- |
| Reduction in mean employee task time | Unset pending baseline. Candidate ≥ 50% | Matched task timings for correctly completed searches | Unmeasured |
| Mean employee task time | Unset pending baseline. Candidate 30 seconds | Employee task timings | Unmeasured |
| Mean system response time | At most 5 seconds | Time from request receipt to complete response | Unmeasured |
| Answer accuracy | At least 90% | Reviewer comparison with expected answers | Unmeasured |
| Citation accuracy | At least 95% | Reviewer check of source, version, section and supporting text | Unmeasured |
| Hallucination rate | At most 5% | Review for unsupported claims | Unmeasured |
| User satisfaction | At least 85% | Pilot feedback with response count | Unmeasured |

Calculate time reduction as `100 × (manual mean − assisted mean) / manual mean`
using a positive manual baseline. For the assumed 240 seconds, 120 seconds
means a 50% reduction and 30 seconds means an 87.5% reduction. Recalculate
against the observed baseline when data exists. A fast but incorrect answer
does not count as a successful search.

## 5. Responsibilities, risks and dependencies

The [stakeholder analysis](stakeholder-analysis.md) records the responsibilities
agreed under D-03. The sponsor sets the time threshold after the manual baseline.
The Customer Service Manager coordinates task selection. Document Management
checks version history and the Card Operations Lead confirms the current
instructions. The Information Security Lead approves access rules. IT
applies them before retrieval. The analyst prepares the pilot evidence.

| ID | Risk | Proposed response |
| --- | --- | --- |
| RISK-001 | An obsolete procedure produces incorrect guidance | Assign a content owner and test expired and conflicting versions |
| RISK-002 | An employee sees restricted guidance | Apply permissions before retrieval and test denied access |
| RISK-003 | An answer adds unsupported steps | Check each claim against its source and abstain when evidence is insufficient |
| RISK-004 | Faster results hide more failed searches | Review completion rates, failures and accuracy alongside time |

## 6. Decisions before pilot approval

| ID | Decision | Status or proposal |
| --- | --- | --- |
| D-01 | When should the employee time threshold be set? | Agreed with Emine. Measure manual search first, then set the threshold before assisted testing. No numeric threshold has been adopted |
| D-02 | Which scenario comes first? | Emine selected lost or stolen card reports. D-04 selects Customer Service for the first exercise |
| D-03 | Who owns approval, content validity and access rules? | Emine approved the responsibility assignments for the fictional pilot. Specific permissions and pilot launch remain pending |
| D-04 | What resources, schedule and quality limits are acceptable? | Emine accepted the fictional plan below on 2026-12-17. Specific permissions and launch still require review |

### D-04 evaluation plan

Plan for 10–15 synthetic documents, free local tooling and 50 participants
across Customer Service and Operations. Start the manual exercise in Customer
Service. Reserve four weeks after development for evaluation. Participant
availability, approved sources and review capacity are assumptions.

- Week 1 — verify permissions, freeze answer keys and measure manual tasks.
- Week 2 — set the time threshold under D-01. Run offline quality and access
  checks. The sponsor decides whether assisted exercises may start.
- Week 3 — run comparable assisted tasks only after authorization.
- Week 4 — compare accuracy, time, completion and feedback. Report limitations.

Require at least 90% answer accuracy and 95% citation accuracy, at most 5%
hallucinations and zero unauthorized disclosures. Hold the trial if evidence
is missing or quality limits fail. Pause on any disclosure, correct the
failure, rerun access checks and request a sponsor decision before resuming.
The weekly split is a planning proposal. No field results or launch approval
are implied. See the [BRD](02-business-requirements.md) for measurement rules.
