# Architecture

This document describes the application structure, main technologies, and database.

## Project structure

| File or directory | Responsibility |
| --- | --- |
| `src/index.py` | Terminal-app composition root: creates `Tui` and the managers, injects them into `App`, and starts the menu loop. |
| `src/app.py` | Coordinates menu actions and the selected provider, model, and prompt. |
| `src/tui/` | `Tui` combines selection, catalog-view, and evaluation-view components; `TuiIO` handles Rich terminal input and output. |
| `src/documents/`, `src/concepts/`, `src/goldenstandards/`, `src/prompts/` | Managers for documents, concepts, reference annotations, and saved prompts. |
| `src/evaluations/run_manager.py` | Loads and summarizes runs, and coordinates F1 calculations. |
| `src/evaluations/f1_calculation.py`, `src/evaluations/encoding.py` | Load and encode run outputs and reference annotations, then calculate evaluation metrics. |
| `src/ai/ai.py` | `LlmManager` builds requests, validates structured responses, and saves run results. |
| `src/ai/provider.py` | Creates the OpenAI-compatible client and lists or checks models for Aitta or LiteLLM. |
| `src/ai/batch.py` | Runs analysis across documents and retries failed document-concept pairs. |
| `src/db/db_calls.py` | PostgreSQL reads and writes using asyncpg. |
| `src/db/initialize_db.py`, `src/db/initialize_test_db.py` | Create the application or test database schema. |
| `src/error_handling.py` | Defines the exception used to return from selection prompts to the main menu. |
| `src/main.py` | FastAPI scaffold with example routes; it is separate from the terminal app. |
| `src/tests/` | Automated tests. |

## Application flow

Run the terminal application with `uv run src/index.py` or `make app`. The entry point
injects the terminal interface and data managers into `App`. `App` coordinates user
selections and starts either a single-document analysis or a batch run.

For analysis, `LlmManager` sends structured requests through `AIProvider` and saves
the evaluation run and its outputs through `db_calls`. `BatchManager` repeats this
for selected documents and retries failed pairs, sending results to the TUI for
display. `RunManager` loads run information; for F1 metrics it uses `F1Calculator`
and `DataEncoding` to compare saved outputs with the golden standard.

The managers and evaluation components access PostgreSQL through `src/db/db_calls.py`.

## Technologies

| Technology | Role |
| --- | --- |
| Python | Application language. Requires Python 3.12 or newer. |
| Rich | Terminal interface and formatted output. |
| PostgreSQL and asyncpg | Data storage and database access. |
| Aitta, LiteLLM, and OpenAI Python SDK | Language model providers accessed through an OpenAI-compatible API. |
| Pydantic | Structured model response schema and validation. |
| pandas | Reading CSV datasets during import. |
| scikit-learn | Evaluation metrics. |
| FastAPI | Separate web-backend scaffold; the current user workflow is the terminal app. |
| Docker Compose | Runs PostgreSQL and the FastAPI backend scaffold locally. |
| uv | Python dependency management and command execution. |
| pytest and coverage | Automated testing and coverage reporting. |
| Pylint and Ruff | Code checks and formatting. |

Dependency requirements are listed in `pyproject.toml` and locked versions in `uv.lock`.

## Database

Tables are defined in `src/db/initialize_db.py`.

Docker Compose initializes the tables after the database is healthy.

| Table | Main fields |
| --- | --- |
| `concepts` | `id` (primary key), `stance_label`, `concept`. |
| `files` | `id` (primary key), `document_id` (source dataset ID), `fileName`, `author`, `content`. |
| `goldenStandard` | `id`, `document_id` (references `files.id`), `concept_id` (references `concepts.id`), `passage`, `agreement`. |
| `prompts` | `id` (primary key), unique `prompt`, `is_default`. |
| `evaluationRuns` | `id`, `model`, `prompt` (references `prompts.prompt`), `start_time`, `end_time`, `repetitions`, `completed_all`. |
| `llmOutput` | `id`, `run_id` (references `evaluationRuns.id`), `document_id` (references `files.id`), `concept_id` (references `concepts.id`), `present`, `passage`, `agreement`, `status`. A run/document/concept combination is unique. |

Initialization creates missing tables but does not migrate existing table structures.

Run `make init-test-db` to initialize the schema in the database specified by
`TEST_DATABASE_URL`. The database must already exist; initialization does not
populate it.
