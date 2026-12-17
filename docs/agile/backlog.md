# Delivery plan | NovaBank

Planning exercise only. No Jira issues or sprints have been created.
Use [the CSV](jira-import.csv) to map Summary, Issue Type and the remaining
fields in a preview. Map unsupported fields into Description before import.
Dependencies are local references, not Jira issue links. Points express
relative effort for planning, not elapsed time or velocity.

| Epic | Area | Deliverable | MoSCoW | Points | Depends on | Trace |
| --- | --- | --- | --- | --- | --- | --- |
| EPIC-01 | Business analysis | Trace pilot requirements to tests | Must | 3 | None | BR-001–006 |
| EPIC-02 | Project infrastructure | Create repeatable local environment | Must | 2 | 01 | NFR-002 |
| EPIC-03 | Document management | Manage synthetic sources | Must | 5 | 02 | BR-006 |
| EPIC-04 | RAG pipeline | Retrieve permitted evidence | Must | 5 | 03 | BR-001 |
| EPIC-05 | LLM integration | Validate locally generated answers | Should | 5 | 04 | BR-003 |
| EPIC-06 | Chatbot interface | Ask questions and inspect citations | Must | 3 | 04,08 | BR-002 |
| EPIC-07 | Feedback and analytics | Rate answers and review trends | Should | 5 | 06 | BR-004,BR-005 |
| EPIC-08 | Security and validation | Enforce access and input checks | Must | 5 | 02 | NFR-001 |
| EPIC-09 | Testing and UAT | Evaluate guidance and record evidence | Must | 5 | 05,07 | NFR-004 |
| EPIC-10 | Deployment and documentation | Package local demonstration | Should | 3 | 09 | NFR-003 |
| EPIC-11 | Multi-agent architecture | Assess future agent tools | Won't | Deferred | 10 | V2 |

## Proposed sprint backlog

1. Establish scope, repeatable setup and access boundaries (01, 02, 08).
2. Load documents, retrieve evidence and verify local generation (03, 04, 05).
3. Complete employee and reviewer flows (06, 07).
4. Evaluate and package V1 (09, 10). Keep 11 outside V1.

Must items protect the core workflow. Should items add reporting, local
generation and delivery support. Additional chart filters could wait.
Agent orchestration will not enter V1. These groups do not set calendar dates.

## Working agreement

- Ready when the user, value, acceptance example, dependencies and test data are clear.
- Refine oversized epics into stories and tasks before assigning a sprint.
  Example for US-002. Task — display the source. Subtask — label the version
  in Turkish. Log a bug if a superseded passage is shown.
- Done when the change passes its checks, the reviewer can reproduce it and
  limitations are documented. A pending trial remains pending.
- At review, demonstrate a lost card and a denied lookup. At retrospective,
  identify one failure and assign an improvement to the next iteration.
