# Local Ollama models through LiteLLM

This setup runs Ollama and its models on your machine, LiteLLM and its
database in Docker, and the Lobbytracker terminal app locally in your terminal.
Inference uses your local hardware and does not require a paid provider API.

## Requirements

- Linux with Docker Engine and Docker Compose v2
- Ollama
- Lobbytracker's usual prerequisites, including `make` and `uv`
- About 6 GB of free disk space for `qwen3:8b`; larger models need more

## 1. Download a model

Install Ollama using the [official Linux instructions](https://ollama.com/download/linux),
then run:

```bash
ollama pull qwen3:8b
ollama list
```

Keep Ollama running while using Lobbytracker. It listens on port `11434`.

## 2. Configure and start the LiteLLM gateway

The repository includes LiteLLM's quickstart Compose file in
`litellm-gateway`. From the repository root, generate a separate gateway
`.env`. These secrets are for LiteLLM; do not copy them into the Lobbytracker
`.env`.

```bash
make litellm-keys
```

Linux containers need an explicit host-gateway mapping to reach Ollama and
LiteLLM. Before starting either stack, add this under the `litellm` service in
`litellm-gateway/docker-compose.quickstart.yml` and under the `backend` service
in the repository-root `compose.yaml`:

```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
```

Start LiteLLM and wait for its database readiness:

```bash
cd ..
make litellm
```

Readiness should report `"db":"connected"`. Keep the gateway `.env` and its
`LITELLM_SALT_KEY`; changing the salt can make stored provider credentials
unreadable. Both repository and gateway `.env` files are ignored by Git.

## 3. Add Ollama's model to LiteLLM

Open [http://localhost:4000/ui](http://localhost:4000/ui) and sign in as
`admin` using `LITELLM_MASTER_KEY` from `litellm-gateway/.env`.

This UI is only needed to register the model and create the virtual key. Close
it after setup; it does not need to be open while using Lobbytracker.

Under **Models + Endpoints**, add a model with:

- **Model name** exposed to clients: `qwen3:8b`
- **LiteLLM model**: `ollama_chat/qwen3:8b`
- **API base**: `http://host.docker.internal:11434`
- **Provider API key**: not required for local Ollama

Test the connection and save the model. Then open **Virtual Keys** and create a
key restricted to `qwen3:8b`. Copy that key for the next step; do not use the
gateway master key as the Lobbytracker key.

## 4. Configure Lobbytracker

In the repository-root `.env`, set the LiteLLM values:

```dotenv
LITELLM_BASE_URL=http://localhost:4000/v1
LITELLM_DOCKER_BASE_URL=http://host.docker.internal:4000/v1
LITELLM_API_KEY=<the virtual key created above>
```

Keep the real virtual key only in `.env`, not in `.env.example` or source
control. `LITELLM_BASE_URL` is used when the app runs directly on the host;
Docker uses `LITELLM_DOCKER_BASE_URL`.

## 5. Run Lobbytracker in your local terminal

Start the LiteLLM gateway and database (including after a reboot):

```bash
make litellm
```

In the menu, select **9** to change the provider, then **2** for LiteLLM and
choose `qwen3:8b` or any other model you have downloaded and configured. The app uses `LITELLM_BASE_URL` from `.env`.

## Stop the services

Unload the model from Ollama when you are done:

```bash
ollama stop qwen3:8b
```

Stop the Lobbytracker database/backend containers:

```bash
make stop
```

Stop the LiteLLM gateway containers while preserving their database volume and
keys:

```bash
docker compose -f ./litellm-gateway/docker-compose.quickstart.yml down
```
