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
  - [7. Uploading your data](#7-uploading-your-data)
    - [Overview](#overview)
    - [Folder structure](#folder-structure)
    - [File formats](#file-formats)
      - [documents.csv](#documentscsv)
      - [concepts.csv](#conceptscsv)
      - [Golden standard (coded/)](#golden-standard-coded)
    - [Settings](#settings)
    - [Importing](#importing)
    - [Checking the result](#checking-the-result)
    - [Importing again and resetting](#importing-again-and-resetting)
    - [Troubleshooting the import](#troubleshooting-the-import)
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
- The coded data set (documents, concepts and, for F1 scores, the golden standard). It is **not** part of this repository. See [Uploading your data](#7-uploading-your-data).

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
| `DATA_REPO_PATH` | Folder that contains the data files | Optional. Default `data-repo/ilmastolaki_lausunnot` inside the project. See [Settings](#settings) |
| `METADATA_FILENAME` | Document metadata file | Optional. Default `documents.csv` |
| `DOCUMENTS_DIR` | Folder with the document texts | Optional. Default `plain` |
| `CONCEPTDATA_FILENAME` | Concept file | Optional. Default `concepts.csv` |

**Important:**

- Keep the three `POSTGRES_*` values as they are unless you know how to change the Makefile and `DATABASE_URL` too. The `make db`, `make tables` and `make reset-db` commands and the terminal application assume the user `postgres`, the password `postgres` and the database `lobbytracker`.
- Never commit `.env` to Git. It contains your API key. Make sure `.env` is listed in `.gitignore`.

**LiteLLM setup:**

For more detailed instructions for LiteLLM setup, go [here](documentation/local_llm_setup.md).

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

## 7. Uploading your data

This section describes the data files Lobbytracker needs and how to load them into the database.

### Overview

Lobbytracker has no upload button. The data is kept in the `data-repo` folder inside the project, and import scripts read it from there into the database. The folder is mounted read-only, so the application never modifies your files.

The example dataset was coded by human coders with the Discourse Network Analyzer (DNA), and the `coded/` folder is an export of that coding. If you are building your own golden standard, you can code your documents in DNA and export them in the same format, or write the tags by hand (see [File formats](#file-formats)).

Three kinds of data are needed:

| Data | Default location | Used for |
|---|---|---|
| Documents | `documents.csv` + `plain/` folder | The texts the model reads |
| Concepts | `concepts.csv` | The claims the model looks for in each document |
| Golden standard | `coded/` folder | Human-coded labels, needed for F1 scores |

### Folder structure

Place your data in a folder named `ilmastolaki_lausunnot` inside `data-repo`, so that the default path works:

```
Lobbytracker/
└── data-repo/
    └── ilmastolaki_lausunnot/
        ├── documents.csv        required: document metadata
        ├── plain/               required: document texts
        ├── concepts.csv         required: concepts
        ├── coded/               required: golden standard (texts with the human codes inline)
        ├── CODEBOOK.md          reference only: the coding rules
        └── README.md            reference only
```

Only the files marked "required" are imported. The other items are for reading and are ignored by `make data`.

If you use your own dataset, create a folder for it inside `data-repo/` with the same structure and set `DATA_REPO_PATH` (see [Settings](#settings)).

### File formats

All files must be saved as UTF-8, otherwise Finnish characters (ä, ö, å) are garbled.

#### documents.csv

One row per document. Required columns:

| Column | Description |
|---|---|
| `id` | Document number as a whole number |
| `author` | The organisation that wrote the statement |
| `filename` | Name of the text file in the `plain/` folder |

Other columns are ignored. Example:

```
id,author,filename
1,AKAVA,001-AKAVA.txt
2,Allianssi,002-Allianssi.txt
```

Every `filename` must match a file in the `plain/` folder exactly, including spaces, special characters and the `.txt` ending. The `plain/` folder holds one plain text file per document. Use `plain/` for the document texts, not `coded/`: the coded files contain tags that would end up in the text the model reads.

Document numbers do not have to be consecutive. The example data skips 013 and 043.

#### concepts.csv

One row per concept. Required column: `concept`. Other columns are ignored, so a file with extra columns can be used as it is. The example data has these columns:

```
concept_id,concept,statement_count,document_count
6,NO: climate law could weaken economic growth and national competitivness,26,23
7,YES: ETS should be included in the climate law,17,17
8,"NO: law is unnecessary, EU legislation and strategies suffice",19,19
```

Every concept must start with `YES:` or `NO:`. The prefix tells whether the concept supports (`YES`) or opposes (`NO`) the climate law. The importer stores it as the stance label and removes it from the concept text. Concepts that contain a comma must be in quotation marks, as in the third row above.

Notes:

- In the example data, `concept_id`, `statement_count` and `document_count` come from DNA. They are not needed for the import.
- The database gives every concept a new number in file order. The `concept_id` column of the file is not used, so the numbers you see in the application differ from the DNA concept numbers.
- The golden standard refers to concepts by their text. Keep the concept texts identical in `concepts.csv` and in `coded/`. The original texts contain typos (for example "competitivness" and "emissio"), and they are kept in both places. Correcting a typo in only one of them breaks the link between the two.
- The same text can appear with both prefixes ("YES: current calculations are incorrect" and "NO: current calculations are incorrect"). These are different concepts, so keep the prefix.
- A concept can have zero statements (for example "NO: climate panel should not have legal status"). That is allowed.

#### Golden standard (coded/)

The golden standard is the `coded/` folder, found inside the data folder. It was produced by human coders with the Discourse Network Analyzer (DNA) and exported as text. The folder contains one file per document, with the same filename as in `plain/`. In each file, the passages that express a concept are wrapped in a tag:

```
⟦S60 | type=DNA Statement | concept=YES: law should guide societal decision making even more | person=Name Lastname | organization=VTT | agreement=true⟧
Kokonaisvaltainen, eri sektorit ylittävä lähestymistapa on tärkeä...
⟦/S60⟧
```

| Part of the tag | Meaning |
|---|---|
| `S60` | Statement ID from DNA, closed by `⟦/S60⟧` |
| `type=DNA Statement` | The statement type in DNA. All tags in the example data have this type |
| `concept=` | The concept the passage expresses, with its `YES:` or `NO:` prefix |
| `person=` | The person who made the statement. Can be empty |
| `organization=` | The organisation that wrote the document |
| `agreement=` | `true` if the author endorses the concept, `false` if the author rejects it |
| text between the tags | The passage |

The import reads these tags and stores, for every statement, the document, the concept, the passage and the agreement value.

Requirements:

- Each file in `coded/` must have the same name as its file in `plain/`.
- The concept in each tag must be the same as a concept in `concepts.csv`, including the `YES:` or `NO:` prefix.
- Do not edit the tag characters `⟦` and `⟧` or the closing tags.

The golden standard refers to documents and concepts, so they must be imported first. `make data` does this in the right order.

To evaluate another dataset, prepare the same three things: the document texts in `plain/`, the concepts in `concepts.csv`, and the human codings in `coded/` in the tag format above.

### Settings

If your data is somewhere else or the files have other names, set these in `.env`. If a variable is not set, the default is used.

| Variable | Default | Meaning |
|---|---|---|
| `DATA_REPO_PATH` | `data-repo/ilmastolaki_lausunnot` | Path to the data folder |
| `METADATA_FILENAME` | `documents.csv` | Document metadata file |
| `DOCUMENTS_DIR` | `plain` | Folder of document texts, inside the data folder |
| `CONCEPTDATA_FILENAME` | `concepts.csv` | Concepts file |

Use an absolute path for `DATA_REPO_PATH` if you are unsure. The golden standard is read from the folder named `coded` inside the data folder.

### Importing

```bash
make data
```

This runs three import scripts in order: documents, concepts and golden standard. Each prints how many rows it imported. If a file is missing or has errors, the import stops with an error message (see [Troubleshooting the import](#troubleshooting-the-import)).

### Checking the result

Open the database shell:

```bash
make db
```

and run:

```sql
SELECT COUNT(*) FROM files;
SELECT COUNT(*) FROM concepts;
SELECT COUNT(*) FROM goldenStandard;
\q
```

The counts should match your data: one row in `files` per document, one row in `concepts` per concept, and one row in `goldenStandard` per coded statement. If any is zero, the import did not work.

### Importing again and resetting

The import scripts add rows and do not check whether they already exist, so **do not run `make data` twice** on a database that already has data. It may create duplicates.

To change your data or start over, reset the database and import again:

```bash
make reset-db
make data
```

Resetting deletes everything in the database, including evaluation runs. Export any results you need first. See [Updating, stopping and resetting](#12-updating-stopping-and-resetting).

### Troubleshooting the import

| Problem | Cause and fix |
|---|---|
| `Metadata CSV not found` | `DATA_REPO_PATH` or `METADATA_FILENAME` is wrong |
| `Documents directory not found` | `DATA_REPO_PATH` or `DOCUMENTS_DIR` is wrong |
| `Concept data CSV not found` | `DATA_REPO_PATH` or `CONCEPTDATA_FILENAME` is wrong |
| `Missing required columns` | The message lists the columns found. Check the header row of the CSV |
| `Missing filename on CSV row N` | A document row has an empty `filename`. Row numbers count the header as row 1 |
| `Document file not found` | The file named in `filename` is not in the documents folder. Check spelling, spaces and special characters |
| `Concept must start with 'YES:' or 'NO:'` | Add the prefix to the concept on the row shown |
| A document has no codings, or the golden standard import fails | Check that the file in `coded/` has the same name as in `plain/`, and that the `concept=` text in its tags is identical to `concepts.csv`, including the prefix and typos |
| Garbled Finnish characters | Save the files as UTF-8 |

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

For a more detailed guide, go [here](documentation/user_guide.md).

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
| `make data` finds no files | `DATA_REPO_PATH` is wrong or the files have other names. See [Troubleshooting the import](#troubleshooting-the-import). |
| Model errors, 401 or 403 | `AITTA_API_KEY` is missing or wrong in `.env`. |
| A new prompt is missing from the list | Restart the application. The list is loaded when the application starts. |
| Every run uses the same prompt | Check which prompt is selected with command 3 and look at the "Prompti" column in the run list (command 8). |
| Connection to the selected model fails | The model is not available. Choose another model with command 4. |
| `make tests` fails on database errors | The test database does not exist. Run `make init-test-db` once. |
| Everything is broken after changes | `make stop`, `git pull`, `uv sync`, `make start`. If the data is wrong, `make reset-db`. |