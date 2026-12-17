# Card enquiries | Process analysis

This is a simulation based on [Q1–Q5](customer-service-interview.md). Validate
the paths with employees before assigning frequencies or times.

## AS-IS

```mermaid
flowchart LR
  A((Report)) --> B[Employee searches portal] --> C[Compare titles and versions]
  C --> D{Applicable source clear?}
  D -->|Yes| E[Check section] --> F((Record result))
  D -->|No| G[Consult team lead] --> H{Confirmed?}
  H -->|Yes| E
  H -->|No| I((Unresolved))
```

## TO-BE

```mermaid
flowchart TD
  A((Report)) --> B[Employee asks in Turkish] --> C{Valid request?}
  C -->|No| D[Reject safely]
  C -->|Yes| E{Clear intent?}
  E -->|No| F[Ask for detail] --> B
  E -->|Yes| G[Filter by role and effective version]
  G --> H{Sufficient evidence?}
  H -->|No| I[Withhold steps]
  H -->|Yes| J[Show steps and sources] --> K[Employee verifies section]
  I --> L[Record outcome]
  K --> L --> M((Optional rating))
```

## BPMN process model

Open [the editable internal process](card-enquiry.bpmn) in a BPMN 2.0 modeler.
Employee and Assistant lanes separate responsibility. Exclusive gateways
route invalid, ambiguous, insufficient and supported cases. Clarification
loops to submission. The external caller and technical timeout handling
are outside this internal view. The employee's verification is observed
in the trial. The API itself records a response before the employee reads it.

## Gap analysis

| Current hypothesis | Target | Check |
| --- | --- | --- |
| Search terms mix loss and theft | Separate supported instructions or clarify | BR-001 |
| Training notes resemble procedures | Current version, exact excerpt and provenance | BR-002, BR-006 |
| A lead must resolve uncertainty | Explicit abstention when evidence is unavailable | BR-003 |
| Call length obscures search time | Separate task and service timers | BR-004 |
| No structured relevance signal | Optional rating linked to a response | BR-005 |

## Use case diagram

```mermaid
flowchart LR
  E[Employee] --> A([UC-001 Find guidance])
  E --> B([UC-002 Resolve ambiguity or missing evidence])
  E --> C([UC-003 Rate own response])
  P[Publisher] --> D([UC-004 Publish a version])
  R[Reviewer] --> F([UC-005 Review aggregate results])
  A -.-> B
```
