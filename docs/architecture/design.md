# Version 1 | System design

A modular monolith keeps the query, permissions and audit transaction in
one API. The Streamlit client only uses HTTP. No agent can grant access.

```mermaid
flowchart LR
 UI[Turkish Streamlit UI] --> API[FastAPI authentication and validation]
 API --> DB[(SQLite versioned documents and interactions)]
 API --> Filter[Current permitted documents]
 Filter --> Rank[Turkish evidence ranking]
 Rank --> Local[Optional local model]
 Rank --> Validate[Passage and citation validation]
 Local --> Validate
 Validate --> API
 API --> Stats[Aggregate reporting]
```

## Decisions

- Use one curated section per synthetic document version initially. Store
  sections in SQLite. Rank the small authorized subset in memory so a stale
  index cannot bypass version checks. Use lexical matching as the offline
  baseline and measure the benefit of local vectors before adding a separate
  vector database. Consider ChromaDB for larger collections.
- Keep role mappings server-side. Each identity has a separate demo key.
  Do not place keys in URLs or log request bodies. Replace the demo scheme
  with institutional identity controls before a real pilot.
- Allow a model to select evidence only. Return verbatim passages with
  authoritative metadata. A model failure must preserve the deterministic
  retrieval result. Future paraphrasing requires claim-level evaluation.

## Logical ER diagram

```mermaid
erDiagram
 USERS ||--o{ INTERACTIONS : asks
 INTERACTIONS ||--o| FEEDBACK : receives
 INTERACTIONS ||--o{ SOURCES : cites
 DOCUMENTS ||--o{ SOURCES : supplies
 USERS ||--o{ AUDIT_LOGS : acts
 USERS {
   string id PK
   string role
   string department
 }
 DOCUMENTS {
   int id PK
   string document_id
   int version
   string access_level
   string section
 }
 INTERACTIONS {
   string id PK
   string user_id FK
   string status
   string category
   float response_ms
 }
 SOURCES {
   string interaction_id FK
   int document_pk FK
   float score
 }
 FEEDBACK {
   string interaction_id PK,FK
   int rating
 }
 AUDIT_LOGS {
   int id PK
   string user_id FK
   string event_type
 }
```

The surrogate document key fixes each citation to an immutable edition.
A unique business ID and version prevent duplicates. Source links avoid
copying a passage into every interaction. A feedback primary key also
references the interaction, so a changed rating replaces one row.
Index timestamps and document versions for reporting and version lookup.
Retain only outcome metadata. A raw prompt or response is unnecessary.
SQLite is sufficient for a single local demo instance. Concurrent writers,
retention and backup procedures require review before a wider deployment.
