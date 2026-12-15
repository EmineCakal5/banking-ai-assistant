# NovaBank | Banking Knowledge Assistant

**Project Charter · Version 0.2 · Draft for discussion**

| Item | Proposal |
| --- | --- |
| Decision requested | Confirm the pilot problem, scope and success criteria before specifying requirements |
| Prepared by | Emine Çakal, portfolio project |
| Pilot participants | 50 employees across Customer Service and Operations |
| Sponsor and procedure owners | To be identified in the fictional scenario |
| Approval | Pending. No sponsor review or pilot has taken place |

## 1. Business problem

A caller reports a lost card. While the caller waits, an employee must locate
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
| A small set of synthetic Turkish procedures, with lost cards proposed as the first case | Importing all 1,200 procedures or using confidential or real customer data |
| Guidance supported by current, permitted sources, with title, ID, section and version | Blocking cards, moving funds, opening accounts, approving credit or updating records |
| Clarification, an explicit lack of evidence or a source-supported referral when needed | Guessing missing steps, exposing restricted content or authorizing access through a language model |
| Employee feedback and aggregate measures of time and answer quality | Autonomous agents and advanced role administration |

**Example of a useful outcome.** The employee can open the cited section
and check the applicable steps. If the only available procedure has expired,
the assistant reports that it cannot verify the steps. No action is taken
on the card.

## 4. How to evaluate the pilot

### Establish the manual baseline first

1. Agree on tasks, permitted documents, the correct section and version for
   each task, and a time limit. Include similar-looking procedures so the
   participant has to choose a source. Use only synthetic material.
2. Give each participant a Turkish task and access to the document collection
   without the assistant. Start timing when the task appears. Stop at final
   submission of the instruction, document ID, version and section, or on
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

Proposed responsibilities await review. The sponsor sets the acceptance
threshold. Department representatives select realistic tasks. Procedure
owners confirm the current version and expected answers. Information
Security defines who may see each source. The project team prepares the
prototype, test evidence and pilot report.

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
| D-02 | Which procedures and departments form the first test set? | Start with a lost-card enquiry and agree on who can read each source |
| D-03 | Who owns approval, content validity and access rules? | Identify accountable roles and the source of permission data |
| D-04 | What resources, schedule and quality limits are acceptable? | Confirm capacity, timing, quality criteria and conditions for stopping the pilot before launch |

The next deliverable after charter review is a Business Requirements
Document. It will describe the business needs and how to verify them.
This draft grants no implementation or deployment approval.
