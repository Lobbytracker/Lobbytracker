# Local Ollama models through LiteLLM

This setup runs Ollama, LiteLLM, and PostgreSQL in Docker Compose, and runs
Lobbytracker on your computer. It works with rootless or rootful Docker and
does not require Ollama installed on the host.

Ollama stores its model in a Docker volume, separate from any model already
downloaded on the host. Allow several gigabytes of free disk space. CPU is used
by default; GPU setup depends on your hardware and Docker configuration.

## 1. Start the services and download a model

From the repository root, run:

```bash
make litellm-keys
make litellm
docker compose -f ./litellm-gateway/docker-compose.quickstart.yml exec ollama ollama pull qwen3:8b
```

Run `make litellm-keys` only if `litellm-gateway/.env` does not already exist;
keep that file and its keys when restarting or reconfiguring the services.

The model download may take a while. The Compose volume keeps the model when
you stop and restart the services.

## 2. Add the model in LiteLLM

Open `http://localhost:4000/ui` and sign in with `LITELLM_MASTER_KEY` from
`litellm-gateway/.env`. Go to **Model Management > Add Model** and configure:

- Provider: **Ollama Chat**
- Public model name: `qwen3:8b`
- LiteLLM model: `ollama_chat/qwen3:8b`
- API Base: `http://ollama:11434`
- API key: leave blank

Save and test the connection. Then create a LiteLLM virtual key that allows the
`qwen3:8b` model.

## 3. Configure and run Lobbytracker

Set these values in the repository's `.env` file, using the virtual key you
created:

```dotenv
LITELLM_BASE_URL=http://localhost:4000/v1
LITELLM_API_KEY=your-virtual-key
```

Start Lobbytracker:

```bash
make app
```

In the app, select **Change provider** (menu option 9), then **LiteLLM**
(option 2), and choose `qwen3:8b`.

## Stop the services

From the repository root:

```bash
docker compose -f ./litellm-gateway/docker-compose.quickstart.yml down
```

This stops the services but preserves the model and database. Do not add
`-v` if you want to keep their data.
