# Banking Knowledge Assistant

## Project Overview

The `banking-ai-assistant` repository is a learning and portfolio project for
an internal knowledge assistant at NovaBank, a fictional bank. Employees ask
questions in Turkish and check the answer against a current procedure they
are allowed to read. The assistant provides guidance only. It cannot perform
banking transactions or change customer records.

Version 1 covers business analysis, a working knowledge assistant and its
evaluation. Version 2 explores agent workflows after Version 1 is verified.
This file describes intentions. See [PROGRESS.md](PROGRESS.md) for evidence
of completed work and [AGENTS.md](AGENTS.md) for collaboration rules.

## Business Problem

An employee handling a customer request may need to find the right procedure,
check its version and locate the applicable section. Delays and reliance on
colleagues can increase waiting time. Using an obsolete or inapplicable
instruction can cause operational errors. These are hypotheses to examine
in the simulated business analysis.

## Project Objectives

- Reduce the time it takes employees to find and verify the right guidance.
- Provide relevant steps and cite the document title, ID, section and version.
  Refer the employee to the appropriate department when the source supports it.
- Limit retrieval to authorized, current sources. Request clarification for
  ambiguous questions and abstain when evidence is insufficient.
- Measure quality, task time, system latency and user experience separately.
- Build a traceable portfolio from business need through acceptance testing.

## Business Assumptions

All business figures are fictional planning inputs. No employee pilot has
run. The [technical audit](docs/review/technical-audit.md) reports separate
local software measurements on synthetic cases.

| Item | Scenario value |
| --- | --- |
| Employees / branches | 5,000 / 250 |
| Internal procedures / daily searches | 1,200 / 8,000 bank-wide |
| Average employee search time | 4 minutes assumed, 30 seconds proposed, threshold unset |
| Pilot | 50 employees across Customer Service and Operations |
| Initial content | A small set of synthetic Turkish procedures |

The first pilot scenario is a lost or stolen card report (D-02). Verify
each variant against the applicable synthetic source. D-04 starts manual
measurement in Customer Service with 10–15 synthetic documents and four
weeks of evaluation after development. Require zero unauthorized disclosures.
Specific pilot permissions still need review. Other candidate topics include
account opening documents, late card delivery, mobile password recovery,
pending transfers, duplicate payments, phone number changes and complaint tracking.
Never use real customer information or confidential banking material.

| Proposed indicator | Target | Actual |
| --- | --- | --- |
| Answer accuracy | ≥ 90% | Unmeasured |
| Citation accuracy | ≥ 95% | Unmeasured |
| Mean system response time | ≤ 5 seconds | Unmeasured |
| Hallucination rate | ≤ 5% | Unmeasured |
| User satisfaction | ≥ 85% | Unmeasured |
| Reduction in employee search time | ≥ 50% candidate only | Unmeasured |

D-01 in the [charter](docs/business-analysis/01-project-charter.md) records
Emine's decision to measure manual search before setting a pilot threshold.
With a hypothetical 240-second baseline, 30 seconds would be an 87.5%
reduction and 120 seconds would be a 50% reduction. Both remain examples.
Define time boundaries, samples, denominators,
data sources and treatment of unsuccessful searches before collecting data.
Do not extrapolate bank-wide benefits from pilot assumptions.

## Technology Stack

The table preserves the original candidates. The verified local V1 demo
uses Python 3.14, FastAPI, Pydantic, Uvicorn, SQLite via sqlite3, Streamlit
and Plotly. The optional CPU path uses ONNX Runtime, multilingual E5 and
SmolLM2 for constrained ranking. See [README.md](README.md) for setup.
No paid service, external inference, Ollama, ChromaDB or agents are required.

| Area | Candidates and rationale |
| --- | --- |
| API | Python, FastAPI, Pydantic, Uvicorn for validated HTTP contracts and interactive API documentation |
| Interface | Streamlit and Plotly for a Turkish chat interface and a pilot dashboard |
| Documents | Markdown first or PDF with PyMuPDF if needed to preserve page references |
| Retrieval | Multilingual Sentence Transformers with Turkish support and ChromaDB for semantic search |
| Generation | Ollama with a local open model selected after hardware checks. Evaluate LangChain only where useful |
| Relational storage | SQLite and SQLAlchemy for documents, interactions, feedback and reporting |
| Verification | Pytest, HTTPX and Postman for repeatable checks |
| Delivery | Git, GitHub, VS Code, PowerShell, Python virtual environment, later Docker Compose |
| Analysis and planning | Markdown, Mermaid, Draw.io, Jira, Confluence and GitHub Issues as appropriate |
| Version 2 | LangGraph and Model Context Protocol (MCP) for controlled workflows and tool integration |

## Architecture

Start with a modular monolith. Keep responsibilities separately testable and
introduce distributed services only when a demonstrated need justifies them.

| Layer | Planned responsibility |
| --- | --- |
| Presentation | Chat, feedback, document management and analytics views |
| API | Request validation, response schemas, authorization checks and errors |
| Application | Coordinate chat, documents, feedback and analytics |
| AI | Retrieval, embeddings, context preparation, prompts and generation |
| Data | Document files, vector index and relational records |
| Security and monitoring | Enforce permissions, privacy, validation, audit events and performance metrics across layers |

### Verified V1 flow at f6e91e6

The demo seeds one curated section per document edition into SQLite. For
each question it filters current permitted editions before lexical matching.
Optional E5 ranking and SmolLM2 title selection reorder existing hits.
The API checks edition eligibility again and returns verbatim text with
citations. No independent semantic candidate search or free-form answer
generation is active. The [call trace](docs/review/technical-audit.md)
records the current behavior and known limitations.

### Planned information flows

1. **Document ingestion.** Extract and clean synthetic text, split by meaningful
   sections, attach metadata, embed and index. Preserve `document_id`,
   `document_title`, `category`, `department`, `version`, `page_number` when
   applicable, `section`, `access_level`, `effective_date` and `chunk_id`.
2. **Question answering.** Validate input, determine permissions, embed the
   question and retrieve eligible passages. Check relevance and sufficiency.
   Supply only permitted evidence to the language model, check claims and
   citations, return the result and record privacy-preserving metrics.
   Similarity measures retrieval relevance and cannot establish correctness.

Candidate entities are `users`, `documents`, `interactions`, `feedback`,
`sources` and `audit_logs`. Discuss keys, relationships, integrity,
normalization and indexes using an ER diagram during design.

Candidate API routes are `GET /health`, `POST /ask`, `GET /documents`,
`POST /documents`, `GET /documents/{id}`, `PUT /feedback/{id}`, `GET /metrics`
and `GET /analytics/{categories|unanswered|performance}` (three reports).
Document each contract, examples, permissions, validation, errors, status
codes and Postman cases. Keep Swagger available.

Analytics should distinguish answered and unanswered requests and cover
latency, categories, feedback, satisfaction, document use, daily trends and
department use. Never log raw questions or sensitive data by default.

### Version 2 boundary

Consider an orchestrator, knowledge, analytics and compliance agents with
controlled tools, memory, context management, advanced retrieval, role
management, guardrails, evaluation and monitoring. Keep authorization outside
the model in both versions. Limit analytics tools to approved, parameterized,
read-only queries. No unrestricted SQL or transaction tools.

## Development Phases

| Phase | Focus | Expected work |
| --- | --- | --- |
| 1 | Business analysis | Charter, BRD, stakeholders, elicitation, current and future processes, gaps, requirements, use cases, stories, acceptance criteria, business rules and diagrams |
| 2 | Agile planning | Traceability, MoSCoW, epics, backlog, Jira import, sprint plan, readiness and completion criteria |
| 3 | System design | Architecture and ER diagrams, database, API contracts, technology choices and risks |
| 4 | Environment | Virtual environment, dependencies, configuration and required folders |
| 5 | Backend | Validated endpoints, application services and SQL storage |
| 6 | Knowledge base | Synthetic documents, parsing, metadata, embeddings and vector index |
| 7 | Retrieval and generation | Local model, evidence selection, citations, clarification and abstention |
| 8 | Frontend | Turkish chat, document and feedback views |
| 9 | Analytics | SQL reporting, KPIs and dashboard |
| 10 | Testing | Automated checks, Postman, evaluation dataset, UAT and performance report |
| 11 | Delivery | Docker, Compose, README, GitHub documentation and demo scenarios |
| 12 | Advanced AI engineering | Version 2 agent workflows, tools, MCP, safety and evaluation |

Plan test scenarios, risks and measurement methods before implementation.
Update traceability as the design evolves. Report actual results only after
running the relevant checks.

## Coding Conventions

Use English for code, identifiers, commits and repository documentation.
Use Turkish for the UI and fictional procedures. Prefer clear module
boundaries, small functions and explicit validation. Use PowerShell examples
on Windows. See [AGENTS.md](AGENTS.md) for delivery and review conventions.

## Learning Strategy

Work in small steps in Turkish. Start with a concrete employee problem,
explain the concept and alternatives, then make a decision together. Connect
each change to business value, engineering tradeoffs, a reproducible check
and an interview explanation. Wait for Emine's “devam” before a new phase.

## Target Job Requirements

These are personal learning goals drawn from the supplied project brief.

| Target role | Portfolio evidence to build |
| --- | --- |
| Yapı Kredi Teknoloji, Business Analyst – Generative AI | Stakeholder analysis, elicitation, process models, business requirements, AI use case selection, stories, traceability, Agile artifacts, SQL, APIs, Postman, UAT and measurable value |
| QNB Türkiye, Junior AI Engineer / AI Agent Developer | Python services, local inference, embeddings, retrieval and grounding evaluation, context and prompt design, safe tool use, agent workflows, privacy, monitoring and optimization |
