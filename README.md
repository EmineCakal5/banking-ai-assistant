# NovaBank · Banking Knowledge Assistant

A local Turkish procedure assistant for a **fictional bank**. An employee
can ask about a lost card, inspect the exact section used, and rate the
result. A separate reviewer sees aggregate usage. The demo cannot conduct
transactions. Use synthetic inputs only.

[Business case](docs/business-analysis/02-business-requirements.md) ·
[Processes](docs/business-analysis/03-processes.md) ·
[Architecture](docs/architecture/design.md) ·
[API](docs/api/contracts.md) ·
[Evaluation](docs/testing/evaluation.md) ·
[UAT plan](docs/testing/uat.md)

| Assistant | Answer with source |
| --- | --- |
| ![Assistant home with six procedure suggestions](docs/screenshots/assistant-home.png) | ![Answer with numbered steps, cited NB-101 version 1 and feedback controls](docs/screenshots/assistant-conversation.png) |
| **Procedure library** | **Reviewer analytics** |
| ![Procedure library with search, filters and cards](docs/screenshots/knowledge-base.png) | ![Analytics dashboard with KPIs and charts](docs/screenshots/analytics-dashboard.png) |

Screens from a local lexical-mode run with synthetic questions. The
[settings](docs/screenshots/settings.png) page shows profile, connection and
search mode without revealing the key. Dashboard numbers are demo traffic,
not pilot results.

## Start on Windows

Use Python 3.14 from the repository root. On a fresh checkout in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-models.txt
.\.venv\Scripts\python.exe scripts/download_models.py
.\.venv\Scripts\python.exe scripts/run.py
```

If using uv instead of pip, install with
`uv pip install --python .venv/Scripts/python.exe -r requirements-models.txt`.
The original project workspace uses uv. To try a smaller lexical-only
installation use requirements.txt and skip the model download. Start the
existing installation with the last command only. Stop with Ctrl+C.

Open [Streamlit](http://127.0.0.1:8501) and [Swagger](http://127.0.0.1:8000/docs).
Check the API with
`Invoke-RestMethod http://127.0.0.1:8000/health | ConvertTo-Json -Depth 4`.
Expect `status` ok and `database` ready. The `models` part reports each model
as ready, missing, malformed or failing. Models are optional, so their state
never turns the health check red.

### Settings

Set these in PowerShell before `scripts/run.py`. They stay set for that window.

| Variable | Values | Effect |
| --- | --- | --- |
| `NOVA_MODELS` | `1`, `0` | Rank candidates with E5 and SmolLM2. The launcher uses `1` when the model files exist |
| `NOVA_RETRIEVAL` | `lexical` (default), `semantic`, `hybrid` | Candidate search strategy. The two new ones are experimental and need the E5 files, see [the comparison](docs/testing/evaluation.md#semantic-and-hybrid-retrieval--rv-02--2026-12-17) |
| `NOVA_STRICT` | `1`, unset | On a model failure return 503 instead of falling back to lexical results, see [model failures](docs/api/contracts.md#model-failures-and-readiness) |
| `NOVA_HOME` | a folder | Where keys and the database live. Default `.runtime` |

Reset with `Remove-Item Env:NOVA_MODELS, Env:NOVA_RETRIEVAL, Env:NOVA_STRICT`.

### Five-minute walkthrough

1. Choose **Demo profiliyle devam et** on the sign-in screen and select the
   **Kayıp Kart** card. Expand NB-101, version 1, to read the quoted section.
2. Ask **Kartım çalındı** for NB-102. Try **Kart** for clarification and
   **Döviz kuru ne kadar?** for the insufficient-evidence response.
3. Rate a response. Change the vote and check that only one vote counts.
4. Ask **Günlük mutabakat nerede?** in the default profile. Expect no
   steps. In the Operations profile the synthetic NB-112 is available.
5. Sign out, sign in with the reviewer key and open **Raporlar**. Switch
   between Bugün, Son 7 Gün and Son 30 Gün. The
   publisher may upload a revised synthetic Markdown file in **Prosedürler**.
   Use a higher version and retain the header format in [NB-101](data/documents/NB-101.md).

### Local identities

The API generates random per-profile keys on first start. The default
profile is service. Copy one key locally and paste it into the sign-in
screen's **Erişim anahtarı** field or Swagger's X-API-Key field. The UI
never displays a key after sign-in. Signing out clears the conversation.
The sidebar shows Raporlar only to the reviewer. The API enforces the same
rule independently. The command below replaces the clipboard.

```powershell
(Get-Content .runtime/keys.json -Raw | ConvertFrom-Json).reviewer | Set-Clipboard
```

Replace reviewer with operations, publisher or service to change profile.
Never share the keys, database or a screenshot of credentials. Anyone with
filesystem access to this local demo can obtain all profiles. There is no
production authentication. Keep the servers bound to loopback. For a path
outside cloud sync, set NOVA_HOME to a private local directory before launch.
Each new directory gets its own keys and database. Model files stay under
.runtime/models. The initial collection is loaded once per empty database.

## How an answer is produced

- The API authenticates the profile before selecting current permitted
  SQLite rows. A short curated section is the retrieval unit.
- Turkish spelling normalization and keyword matches gate eligibility.
  Unknown paraphrases can be missed. Similarity never grants access.
- The experimental `hybrid` strategy keeps every keyword result and uses E5
  similarity only when no keyword matches, and never in place of a request
  for clarification. `semantic` uses E5 alone. Both search only the rows the
  profile may see. Neither is the default, see the results below.
- Optional CPU inference ranks candidates using
  [multilingual E5](https://huggingface.co/Xenova/multilingual-e5-small).
  [SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct)
  selects a leading candidate from valid numbers. With one candidate the
  selection is trivial. The model cannot introduce a new instruction.
  Only verified source passages are displayed. This is extractive retrieval
  with constrained selection. Free-form synthesis is outside this demo.
- The download script pins model revisions and verifies their file hashes.
  Weights are excluded from Git. Review the linked model cards for licenses.
  The compact Python tokenizers cover the pilot inputs. For E5 they matched
  the reference `tokenizers` library on all 102 evaluation texts. The
  SmolLM2 tokenizer has not been compared.
- A model failure never becomes a server error. In the default demo mode
  the answer falls back to keyword results and is labelled as such. In
  strict mode the API returns 503 and stores nothing. Diagnostics carry a
  reason code but never a file path, question or key.
- Votes and structured interaction data persist. Questions remain in the
  current chat session, outside the analytics tables. Input filters catch
  common patterns and cannot guarantee removal of all personal data.

## Evaluation results

Measured on 2026-12-17 with synthetic data written by the project, see
[evaluation](docs/testing/evaluation.md). These are development results.
No blind test set, employee pilot or UAT exists.

| Measure | Keyword | Keyword + models | Semantic | Hybrid |
| --- | ---: | ---: | ---: | ---: |
| 66 regression cases passed | 66 | 66 | 57 | 66 |
| Wrong answers to questions that need a refusal | 0 | 0 | 5 | 0 |
| 11 paraphrases without keywords found | 0 | 0 | 2 | 2 |
| Main source first, 8 two-source cases (Hit@1) | 0.25 | 0.50 | 0.125 | 0.125 |
| Mean in-process request, ms | 18 | 144 | 24 | 21 |

Keyword search stays the default. Hybrid keeps every regression result but
gains only two self-written cases, at a threshold chosen on the same data.
Keyword search lists multiple sources in document-number order, so the main
source comes first in only 2 of 8 priority cases.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:NOVA_MODELS="0"
.\.venv\Scripts\python.exe -m scripts.evaluate
$env:NOVA_MODELS="1"; $env:NOVA_STRICT="1"
.\.venv\Scripts\python.exe -m scripts.evaluate
Remove-Item Env:NOVA_STRICT
.\.venv\Scripts\python.exe -m scripts.compare
.\.venv\Scripts\python.exe scripts/trials.py data/evaluation/rehearsal.csv
```

Expected: 67 tests pass. Each evaluation prints 66 passed regression cases
and exits with code 0. Run from the repository root:
[pytest.ini](pytest.ini) keeps temporary test folders and the cache under
`.runtime`. Model commands need the downloaded files.

- `scripts.evaluate` checks status, sources, verbatim citations, required
  [facts](data/evaluation/facts.json) and access markers per case. It also
  reports rank measures for the [ranking cases](data/evaluation/ranking.json).
  Each run is kept under `.runtime/evaluations` with time, Git revision and
  mode. In model mode a single fallback fails the run and names the case.
- `scripts.compare` runs four configurations on the regression, ranking and
  [paraphrase](data/evaluation/paraphrase.json) sets. It records a data
  fingerprint under `.runtime/comparisons`. Its exit code does not depend on
  which strategy wins.
- `--final` runs a held-out `data/evaluation/final.json`. That file was not
  created (decision D-07 in [progress](PROGRESS.md)).
- The trials CSV is a fabricated calculation example.

Import the [Postman collection](postman/NovaBank.postman_collection.json)
using an isolated fresh demo database. Set the service, reviewer and publisher
variables in a private environment. Run in order. It writes a sample document
and vote. Pytest also replays the request definitions in a temporary database.

## Docker Compose

Use Docker Desktop with Linux containers. From the repository root:

```powershell
$env:NOVA_MODELS="0"
docker compose build api
docker compose up -d --wait --pull never
docker compose ps
```

Stop later with `docker compose down`. While running, open [UI](http://127.0.0.1:18501) and
[API](http://127.0.0.1:18000/docs). The named volume persists its own demo
state. For local model mode download files on the host and set NOVA_MODELS
to 1 before starting Compose. Compose passes only NOVA_MODELS to the
container, so the container always uses the default strategy and demo mode. The UI reads the service key from the shared
read-only state volume. Retrieve a reviewer key privately with
`(docker compose exec -T api cat /state/keys.json | ConvertFrom-Json).reviewer | Set-Clipboard`.

## Project notes

The [backlog](docs/agile/backlog.md) includes a proposed Jira import.
[Progress](PROGRESS.md) separates observed checks from assumptions and
remaining work. The [audit](docs/review/technical-audit.md) lists known
limitations. Its [issue drafts](docs/review/github-issues.md) record which
improvements were made (RV-01, RV-02, RV-06) and which were left out of scope.
The multi-agent platform is deferred until V1 is validated.
