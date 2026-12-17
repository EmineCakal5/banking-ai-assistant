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
Check the API with `Invoke-RestMethod http://127.0.0.1:8000/health`.
Expect status ok. The local launcher automatically uses both downloaded
models when present. Set `$env:NOVA_MODELS="0"` to force lexical mode.
The health response also shows whether each model is ready, missing or
failing. Set `$env:NOVA_STRICT="1"` to get a 503 instead of a silent lexical
fallback when a model fails, see [model failures](docs/api/contracts.md#model-failures-and-readiness).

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
- Votes and structured interaction data persist. Questions remain in the
  current chat session, outside the analytics tables. Input filters catch
  common patterns and cannot guarantee removal of all personal data.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:NOVA_MODELS="0"
.\.venv\Scripts\python.exe -m scripts.evaluate
$env:NOVA_MODELS="1"
.\.venv\Scripts\python.exe -m scripts.evaluate
.\.venv\Scripts\python.exe scripts/trials.py data/evaluation/rehearsal.csv
```

To compare retrieval strategies on the same frozen sets run
`.\.venv\Scripts\python.exe -m scripts.compare`. It writes a dated report
under .runtime/comparisons. `$env:NOVA_RETRIEVAL` chooses `lexical` (default),
`semantic` or `hybrid` for the API. The new strategies need the E5 files and
fall back to lexical results without them.

Run model mode after downloading the model files. Check the mode counts,
case outcomes and citations in .runtime/evaluation-models.json. Each run also
reports rank measures for the [ranking cases](data/evaluation/ranking.json)
and keeps a dated copy under .runtime/evaluations. Cited answers must also
contain the frozen [facts](data/evaluation/facts.json). Add `--final` to run the
held-out set once it exists. The CSV
is a fabricated calculation example. No employee pilot or UAT has occurred.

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
to 1 before starting Compose. The UI reads the service key from the shared
read-only state volume. Retrieve a reviewer key privately with
`(docker compose exec -T api cat /state/keys.json | ConvertFrom-Json).reviewer | Set-Clipboard`.

## Project notes

The [backlog](docs/agile/backlog.md) includes a proposed Jira import.
[Progress](PROGRESS.md) separates observed checks from assumptions and
remaining work. The multi-agent platform is deferred until V1 is validated.
