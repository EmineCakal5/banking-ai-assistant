# Banking Knowledge Assistant | Business Requirements Document

Version 1.0 · Fictional case study · Requirements for review

## Executive summary

A NovaBank employee taking a lost-card call needs the right instruction while
the customer waits. The pilot will test whether verified Turkish guidance
reduces lookup time without reducing correct completion or exposing another
team's material. No measured benefit is claimed.

## Project overview

Version 1 serves internal staff. The [charter](01-project-charter.md) records
the evaluation plan. The [interview](customer-service-interview.md) supplies
hypotheses and the [RACI](stakeholder-analysis.md) identifies decision owners.

## Problem statement

A short note may outrank the applicable procedure in an employee's search.
Even a quick result can cost time if a team lead must verify the version.
The first study must separate difficulty finding text from difficulty
establishing authority.

## Business objectives

1. Shorten verified lookup time while maintaining correct completion.
2. Keep the source of every instruction visible to its authorized reader.
3. Detect missing evidence and prevent unauthorized exposure.
4. Give the sponsor comparable outcomes for the two task variants.

## Stakeholders

Employees complete tasks. Customer Service owns the exercise, Card Operations
confirms content, Document Management maintains versions and Security approves
access. Compliance reviews data handling. IT enforces rules, the analyst
reports results and the executive sponsor decides on launch.

## Current situation

The simulated manager describes portal searches and occasional escalation.
Call duration combines multiple activities. Neither the share spent searching
nor the rate of obsolete guidance has been observed.

## Proposed solution

Search current permitted Turkish procedures, answer from cited passages
and request clarification or abstain when evidence is insufficient.
Collect structured outcomes and optional ratings without raw questions.

## Project scope

Start manual measurement with Customer Service. Include Operations in the
50-person fictional pilot. Use 10–15 synthetic documents, separate loss and
theft tasks, source inspection, controlled publication, feedback and reporting.

## Out of scope

Customer accounts, real data, card status changes, money movement, customer
chat, autonomous actions, production identity integration and bank-wide rollout.

## Business requirements

| ID | Outcome | Basis | Evidence for review |
| --- | --- | --- | --- |
| BR-001 | Identify the applicable instruction for a loss or theft report. | Q1, Q3 | Separate task keys checked by Card Operations |
| BR-002 | Verify the current permitted title, ID, version, section and excerpt. | Q3, Q5 | Reviewers compare the citation and effective source |
| BR-003 | Recognize insufficient evidence without unsupported steps or disclosure. | Q4, scope | Restricted, obsolete and ambiguous cases |
| BR-004 | Compare speed and correct completion by task and department. | Q2, Q5, D-01 | Matched timed trials including failed attempts |
| BR-005 | Let staff rate an answer and let reviewers identify weak topics. | Project brief | One current rating per interaction and aggregate reports |
| BR-006 | Keep published guidance current and auditable. | D-03, RISK-001 | Controlled publication and retirement checks |

BR-005 and BR-006 extend the interview candidates using project scope.
All six are proposed specifications. No stakeholder acceptance test has run.

## Success metrics

Freeze the question set, allowed sources, expected passages and roles before
the run. Calculate percentages as 100 times each ratio. A zero denominator
is unavailable. Always publish sample counts and separate human from automated
evidence. D-04 governs the first four rows.

| Measure | Formula | Evidence and method | Target | Actual |
| --- | --- | --- | --- | --- |
| Answer accuracy | Correct answers / answerable tasks | Human key review, abstentions on answerable items fail | ≥90% | Unmeasured |
| Citation accuracy | Correct citations / all citations | Verify scope, version, passage and support. Flag uncited answers separately | ≥95% | Unmeasured |
| Hallucination | Answers with unsupported claims / substantive answers | Review every claim against permitted evidence | ≤5% | Unmeasured |
| Disclosure | Count of unauthorized exposures | Check UI, responses, citations and logs across roles | 0 | Unmeasured |
| Correct completion | Correct attempts / all attempts | Matched manual and assisted tasks including timeouts | No decline proposed | Unmeasured |
| Search time reduction | 100 × (manual mean − assisted mean) / positive manual mean | Time from task display to verified submission on correct attempts | Set after baseline | Unmeasured |
| System latency | Sum of request durations / requests | Server timer through response preparation | ≤5 s proposed | Unmeasured |
| Generation latency | Sum of local model durations / model calls | Time only the generation step | Observe separately | Unmeasured |
| Satisfaction | Positive ratings / ratings | Latest rating per interaction, report response count | ≥85% proposed | Unmeasured |

## Assumptions

The four-minute baseline, daily volume, available participants and ability
to review each answer are scenario assumptions. A rehearsal cannot estimate
employee performance.

## Constraints

Use synthetic content and free local services. Keep access decisions outside
the model. Stop on unauthorized disclosure. Reserve four weeks after development.

## Risks

RISK-001 through RISK-004 in the charter cover obsolete versions, leakage,
unsupported claims and misleading speed. Review missing baseline data and
low rating participation before drawing conclusions.

## Dependencies

Approved answer keys, permission mapping, participant availability, an
agreed timeout, the D-01 threshold and sponsor authorization precede assisted
employee testing. Local technical checks can proceed independently.
