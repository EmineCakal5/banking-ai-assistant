# HTTP contracts | V1

Local base URL http://127.0.0.1:8000. Use the X-API-Key header for the
server-configured demo identity. Interactive contracts at /docs and JSON
schemas at /openapi.json. All bodies and responses use JSON. Timestamps
are UTC. Versions are positive integers. Examples show selected fields.

| Method and route | Role | Input | Success | Negative Postman case |
| --- | --- | --- | --- | --- |
| GET /health | Public | None | 200 status, database and models readiness | POST gives 405. Database unavailable or empty 503 |
| POST /ask | Employee | {"question":"Kartımı kaybettim"} | 200 status, answer, sources, interaction_id | Blank or sensitive input 422. Model failure in strict mode 503 |
| GET /documents | Employee | None | 200 array of permitted editions | Missing key 401 |
| GET /documents/{id} | Employee | Business ID | 200 permitted document | Missing or denied ID 404 |
| POST /documents | Publisher | See example below | 201 published version | Duplicate or older 409, reader 403 |
| PUT /feedback/{id} | Owner | {"rating":1} | 200 current rating | Foreign ID 404, value outside −1 and 1 gives 422 |
| GET /metrics | Reviewer | Optional start, end | 200 totals, feedback and trends | Reader 403, start after end 422 |
| GET /analytics/categories | Reviewer | Optional start, end | 200 category counts | Reader 403 |
| GET /analytics/unanswered | Reviewer | Optional start, end | 200 unresolved counts | Reader 403 |
| GET /analytics/performance | Reviewer | Optional start, end | 200 latency and sample count | Reader 403 |

Report routes accept optional `start` and `end` query parameters as
YYYY-MM-DD. Both bounds are inclusive UTC days of the interaction time.
Omitting both keeps the all-time totals, for example
`GET /metrics?start=2026-12-11&end=2026-12-17`. A non-ISO date or a start
after the end returns 422.

Publisher and reviewer identities may use shared employee features subject
to document permissions. Restricted Operations material requires a matching
department. Denial must not expose protected titles or text.

## Model failures and readiness

Every model failure becomes one typed outcome with a reason code: `missing`
(files absent), `dependency` (onnxruntime or numpy not installed),
`malformed` (files present but not loadable) or `runtime` (inference failed).
Provider messages are dropped because they contain file paths.

| Mode | Setting | Outcome of a model failure |
| --- | --- | --- |
| Demo | default | 200 with lexical candidates and a mode ending in `-fallback`. The reason appears in `/health` |
| Strict | `NOVA_STRICT=1` | 503 `{"detail":"Model şu anda kullanılamıyor.","model":"e5","reason":"malformed"}`. No interaction is stored |

`/health` returns 503 only when the database is unavailable or has no active
edition. Models are optional, so their state never changes the status code.
It does not load models. It reports the state of the last call, or `missing`
when files are absent and nothing has run. Example after a corrupt E5 file
in demo mode, captured on 2026-12-17 with a temporary model folder:

```json
{"status":"ok","database":"ready",
 "models":{"enabled":true,"strict":false,
  "e5":{"state":"malformed","failures":1,"last_error":"InvalidProtobuf"},
  "smol":{"state":"not_loaded","failures":0,"last_error":null}}}
```

States are per API process and reset on restart. No question, path or key
is included.

## Example publication

```json
{
  "document_id":"NB-901", "title":"Deneme Talimatı", "version":1,
  "section":"1", "category":"Deneme", "access_level":"internal",
  "effective_date":"2026-01-01", "keywords":["deneme talimatı"],
  "text":"Bu içerik yalnızca kurgu test içindir."
}
```

## Outcomes

An answered request includes exact source fields. Clarification, insufficient
evidence and out-of-scope requests return 200 with no instructions.
Use a generic detail message for invalid input. Never echo a rejected body.
Feed the returned interaction ID into the rating request. Test both 1
(positive) and -1 (negative) and confirm only one vote is counted.
