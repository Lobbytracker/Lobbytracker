# Lobbytracker installation

### Prerequisites:
Python 3.12 or newer
```
sudo apt install -y python3.12 python3.12-venv
```

uv: Installs and runs the Python dependencies.
```

```

Make: Command line tool for automating tasks and creating short and easy to remember aliases for long and technical commands.
```

```

Docker Engine and Docker Compose v2: Required for the PostgreSQL database and backend.
```

```

Git: To clone and update the repository.
```

```

Document data: Documents and concepts must be available in the data directory. Additionally, if a user wants to calculate F1 scores, golden standard must be also added to the data directory. Data directory named "data-repo". 

### Required infrastructure
For the normal setup:
- PostgreSQL 18 runs through compose.yaml.
- PostgreSQL is exposed on port 5432.
- The backend runs in a Docker container and exposes port 8000.
- Persistent PostgreSQL data is stored in a Docker volume.
- The terminal application runs locally with ```uv run src/index.py``` or ```make app```

### LLM provider prerequisite
One LLM provider must be configured:
- Aitta: set ```AITTA_API_KEY```
- LiteLLMM: configure ```LITELLM_BASE_URL``` and, when authentication is enabled, ```LITELLM_API_KEY```

The LiteLLM option can use another hosted OpenAI-compatible endpoint or the included local setup. The default Aitta model is ```openai/gtp-oss-129b```.

### Development prerequisites
For running tests and code-quality tools:
Development dependencies can be installed by ```uv sync``` in project's root.

- pytest
- Ruff
- Pylint
- Coverage
- A test PostgreSQL database for integration tests.

These are included in the ```dev``` dependency group in pyproject.toml.