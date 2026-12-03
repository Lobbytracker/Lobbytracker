# Lobbytracker: System Setup and Usage Instructions

This document explains how to set up Lobbytracker on a computer and how to use it. It covers the system setup, loading the data, running the application, daily commands, tests, resetting, and troubleshooting.

Lobbytracker is a terminal application. It runs on your own computer and talks to a PostgreSQL database that runs in a Docker container.

## Contents

- [Lobbytracker: System Setup and Usage Instructions](#lobbytracker-system-setup-and-usage-instructions)
  - [Contents](#contents)
  - [1. How the system fits together](#1-how-the-system-fits-together)
  - [2. Requirements](#2-requirements)
  - [3. Installing the tools](#3-installing-the-tools)
    - [Git and Make](#git-and-make)
    - [Docker Engine and Docker Compose v2](#docker-engine-and-docker-compose-v2)
    - [uv](#uv)
  - [4. Getting the project](#4-getting-the-project)
  - [5. Configuration (.env)](#5-configuration-env)
  - [6. Starting the database](#6-starting-the-database)
  - [7. Uploading the data](#7-uploading-the-data)
  - [8. Running the application](#8-running-the-application)
    - [Choosing the language model](#choosing-the-language-model)
  - [9. Using the application](#9-using-the-application)
  - [10. Daily commands](#10-daily-commands)
  - [11. Tests and code quality](#11-tests-and-code-quality)
  - [12. Updating, stopping and resetting](#12-updating-stopping-and-resetting)
    - [Update to the latest version](#update-to-the-latest-version)
    - [Stop](#stop)
    - [Reset the database](#reset-the-database)
  - [13. Troubleshooting](#13-troubleshooting)

---

## 1. How the system fits together

| Part | Where it runs | What it does |
|---|---|---|
| Terminal application (`src/index.py`) | Directly on your computer, started with `make app` | The menu you use. Sends documents and concepts to the language model and stores the results. |
| PostgreSQL 18 database | Docker container `db`, port 5432 | Stores documents, concepts, the golden standard, prompts, runs and model outputs. The data lives in a Docker volume and survives restarts. |
| Backend | Docker container `backend`, port 8000 | Started by Docker Compose together with the database. On start it creates the database tables. The terminal application does not need it for normal use. |
| Language model | Outside your computer | CSC Aitta by default, or any OpenAI-compatible endpoint through LiteLLM. |

The terminal application reads its database address from `DATABASE_URL`. If it is not set, it uses `postgresql://postgres:postgres@localhost:5432/lobbytracker`, which matches the Docker Compose setup.

---

## 2. Requirements

- A Linux computer (the commands below are for Ubuntu/Debian). macOS and Windows with WSL2 also work, but the install commands differ.
- Git, Make, Docker Engine with Docker Compose v2, and uv.
- An API key for CSC Aitta (`AITTA_API_KEY`), or a LiteLLM endpoint.
- The coded data set (documents, concepts and, for F1 scores, the golden standard). It is **not** part of this repository. See [Loading the data](#7-loading-the-data).

Python 3.12 or newer is required. You do not need to install it yourself: uv downloads a suitable version when you run `uv sync`.

---

## 3. Installing the tools

### Git and Make

```bash
sudo apt update
sudo apt install -y git make
```

Check:

```bash
git --version
make --version
```

### Docker Engine and Docker Compose v2

Follow the official instructions for your system:
https://docs.docker.com/engine/install/ubuntu/

Then allow your user to run Docker without `sudo`:

```bash
sudo usermod -aG docker $USER
```

**Log out and back in** so the change takes effect. Check:

```bash
docker --version
docker compose version
docker run --rm hello-world
```

If the last command prints a "Hello from Docker!" message, Docker works.

### uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal, then check:

```bash
uv --version
```

---

## 4. Getting the project

```bash
git clone https://github.com/Lobbytracker/Lobbytracker.git
cd Lobbytracker
uv sync
```

`uv sync` installs the Python dependencies exactly as pinned in `uv.lock`, in a `.venv` folder inside the project. It also installs the development tools (pytest, Ruff, Pylint, Coverage). To skip them, use `uv sync --no-dev`.

---

## 5. Configuration (.env)

Create your own configuration file from the template:

```bash
cp .env.example .env
```

Open `.env` in a text editor and fill in the values.

| Variable | Meaning | Notes |
|---|---|---|
| `POSTGRES_DB` | Database name | Keep `lobbytracker` |
| `POSTGRES_USER` | Database user | Keep `postgres` |
| `POSTGRES_PASSWORD` | Database password | Keep `postgres` for local use |
| `AITTA_API_KEY` | API key for CSC Aitta | Required when using Aitta |
| `LITELLM_BASE_URL` | LiteLLM API address used by the terminal application | Default `http://localhost:4000/v1` |
| `LITELLM_DOCKER_BASE_URL` | LiteLLM address used from inside Docker | Default `http://host.docker.internal:4000/v1` |
| `LITELLM_API_KEY` | LiteLLM key | Only if LiteLLM authentication is enabled |
| `DATA_REPO_PATH` | Folder that contains the data files | Default `../data-repo/ilmastolaki_lausunnot` |
| `METADATA_FILENAME` | Document metadata file | Default `documents.csv` |
| `DOCUMENTS_DIR` | Folder with the document texts | Default `plain` |
| `CONCEPTDATA_FILENAME` | Concept file | Default `concepts.csv` |

**Important:**

- Keep the three `POSTGRES_*` values as they are unless you know how to change the Makefile and `DATABASE_URL` too. The `make db`, `make tables` and `make reset-db` commands and the terminal application assume the user `postgres`, the password `postgres` and the database `lobbytracker`.
- Never commit `.env` to Git. It contains your API key. Make sure `.env` is listed in `.gitignore`.

---

## 6. Starting the database

```bash
make start
```

This builds the backend image and starts the `db` and `backend` containers in the background. The backend waits until the database is healthy, then creates the tables.

Check that both containers are running:

```bash
make status
```

Check that the tables exist:

```bash
make tables
```

The list should include `prompts`, `evaluationruns` and `llmoutput`, among others. If the list is empty right after the first start, wait a few seconds and run `make tables` again.

If you need to create the tables again manually, run `make init-db`.

---

## 7. Uploading the data

The data is stored outside the repository. Place it in a folder next to the project, so that the default path works:

```
<parent folder>/
├── Lobbytracker/                      (this repository)
└── data-repo/
    └── your-data-directory/
        ├── documents.csv              (document metadata)
        ├── plain/                     (the document texts)
        ├── concepts.csv               (the concepts)
        └── <golden standard file>     (human-coded labels, needed for F1 scores)
```

If your data is somewhere else or the files have other names, set `DATA_REPO_PATH`, `METADATA_FILENAME`, `DOCUMENTS_DIR` and `CONCEPTDATA_FILENAME` in `.env`.

<!-- TODO: add the exact name of the golden standard file and where the data can be obtained -->

Load everything into the database:

```bash
make data
```

This runs three import scripts in order: documents, concepts and golden standard.

**Check the result** with the database shell:

```bash
make db
```

```sql
SELECT COUNT(*) FROM files;
SELECT COUNT(*) FROM concepts;
SELECT COUNT(*) FROM goldenStandard;
\q
```

All three counts should be greater than zero.

**Do not run `make data` twice on a database that already has data** unless you know the import scripts skip existing rows. To import again from scratch, use `make reset-db` (see [Resetting](#12-updating-stopping-and-resetting)).

For more detailed instructions regarding the data directory structure and directory path variable, check more detailed instructions [here](documentation/uploading-your-data.md)

<!-- TODO: confirm whether the import scripts are safe to run repeatedly -->

---

## 8. Running the application

```bash
make app
```

The command menu appears. Each menu action asks for what it needs and shows lists of the available items.

### Choosing the language model

By default the application uses **CSC Aitta** with the model `openai/gpt-oss-120b`. Make sure `AITTA_API_KEY` is set in `.env`.

To use LiteLLM instead (for example a local model), start the LiteLLM gateway:

```bash
make litellm
```

It starts on port 4000 and waits until it is ready. Then select the provider and model from the menu.

---

## 9. Using the application

<!-- TODO: check the command numbers against the current menu in src/tui/tui.py -->
For a more detailed guide go [here](documentation/user_guide.md)

---

## 10. Daily commands

All commands are run in the project folder.

| Command | What it does |
|---|---|
| `make start` | Start the database and backend containers (builds the backend image) |
| `make stop` | Stop the containers. The data is kept. |
| `make status` | Show which containers are running |
| `make app` | Run the terminal application |
| `make db` | Open a `psql` shell in the database |
| `make tables` | List the database tables |
| `make logs` | Show the backend container's logs |
| `make data` | Import documents, concepts and the golden standard |
| `make init-db` | Create the database tables |
| `make litellm` | Start the local LiteLLM gateway on port 4000 |
| `make reset-db` | **Delete all data** and import it again (see below) |
| `make tests` | Run the tests |
| `make coverage` | Run the tests and print a coverage report |
| `make pylint` | Run Pylint on `src` |
| `make autofix` | Fix and format the code with Ruff |

---

## 11. Tests and code quality

The integration tests use their own database, `lobbytracker_test`, so they never touch your real data. Create it once:

```bash
make init-test-db
```

This fails if the database already exists. That is fine; it only needs to be created once. Then run:

```bash
make tests
make coverage
make pylint
```

To format and fix style problems automatically:

```bash
make autofix
```

`TEST_DATABASE_URL` must never point to the real database.

---

## 12. Updating, stopping and resetting

### Update to the latest version

```bash
git pull
uv sync
make start
```

`make start` rebuilds the backend image if the code changed.

### Stop

```bash
make stop
```

The data is kept in the Docker volume. Run `make start` to continue where you left off.

### Reset the database

```bash
make reset-db
```

> **Warning:** this deletes everything in the `lobbytracker` database: all runs, saved prompts and imported data. It then recreates the tables and imports the data again from the data folder. Use it only when the data is in a bad state or you want a clean start.

Running `docker compose down -v` also deletes the database volume. Use `make stop` instead if you only want to stop the containers.

---

## 13. Troubleshooting

| Problem | Cause and fix |
|---|---|
| `connection refused` to the database | The database is not running. Run `make start`, then `make status`. |
| `password authentication failed` | The database was created with other credentials than the application uses. Keep the `POSTGRES_*` defaults in `.env`, and if the volume was created with other values, run `docker compose down -v` and `make start` (this deletes the data). |
| `relation ... does not exist` | The tables are missing. Run `make init-db`. |
| Port 5432 is already in use | Another PostgreSQL is running on your computer. Stop it, or change the port mapping in `compose.yaml`. |
| Port 8000 is already in use | Another program uses that port. Stop it, or change the port mapping in `compose.yaml`. |
| `permission denied` from Docker | Your user is not in the `docker` group. Run `sudo usermod -aG docker $USER`, then log out and back in. |
| `make data` finds no files | `DATA_REPO_PATH` is wrong or the files have other names. Check the path and the `METADATA_FILENAME`, `DOCUMENTS_DIR` and `CONCEPTDATA_FILENAME` values in `.env`. |
| Model errors, 401 or 403 | `AITTA_API_KEY` is missing or wrong in `.env`. |
| A new prompt is missing from the list | Restart the application. The list is loaded when the application starts. |
| Every run uses the same prompt | Check which prompt is selected with command 3 and look at the "Prompti" column in the run list (command 8). |
| Connection to the selected model fails | The model is not available. Choose another model with command 5. |
| `make tests` fails on database errors | The test database does not exist. Run `make init-test-db` once. |
| Everything is broken after changes | `make stop`, `git pull`, `uv sync`, `make start`. If the data is wrong, `make reset-db`. |