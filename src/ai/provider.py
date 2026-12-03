import json
import os
from urllib.request import Request, urlopen

import openai
from dotenv import load_dotenv

from config import AITTA_URL, DEFAULT_PROVIDER, REQUEST_TIMEOUT_SECONDS


def create_client(provider):
    """Create an OpenAI client for the selected provider."""
    load_dotenv()

    if provider == DEFAULT_PROVIDER:
        base_url = f"{AITTA_URL}/openai/v1"
        api_key = os.getenv("AITTA_API_KEY")
    elif provider == "LiteLLM":
        base_url = os.getenv("LITELLM_BASE_URL", "http://localhost:4000/v1")
        api_key = os.getenv("LITELLM_API_KEY") or "no-key"
    else:
        raise ValueError(f"Unknown AI provider: {provider}")

    return openai.OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=REQUEST_TIMEOUT_SECONDS,
        max_retries=0,
    )


class AIProvider:
    """Client and model operations for an AI provider."""

    def __init__(self, provider=DEFAULT_PROVIDER):
        self.name = provider
        self._client = None

    @property
    def client(self):
        """Create the provider client only when an API operation needs it."""
        if self._client is None:
            self._client = create_client(self.name)
        return self._client

    def get_available_models(self):
        """Return models available from this provider."""
        if self.name == "LiteLLM":
            return [model.id for model in self.client.models.list().data]

        if self.name != DEFAULT_PROVIDER:
            raise ValueError(f"Unknown AI provider: {self.name}")

        load_dotenv()

        headers = {}
        key = os.getenv("AITTA_API_KEY")
        if key:
            headers["Authorization"] = f"Bearer {key}"

        request = Request(f"{AITTA_URL}/model", headers=headers)
        with urlopen(request, timeout=10) as response:
            payload = json.load(response)

        model_ids = []
        for item in payload.get("_links", {}).get("item", []):
            details_request = Request(f"{AITTA_URL}{item['href']}", headers=headers)
            try:
                with urlopen(details_request, timeout=10) as response:
                    details = json.load(response)
            except OSError:
                continue

            if "openai-chat-completion" in details.get("capabilities", []):
                model_ids.append(item["name"])

        return model_ids

    def check_connection(self, model):
        """Check whether the selected model responds to a test request."""
        connection_options = {}
        if self.name == "LiteLLM":
            connection_options = {
                "max_tokens": 8,
                "reasoning_effort": "none",
            }

        response = self.client.beta.chat.completions.parse(
            model=model,
            messages=[
                {"role": "system", "content": "when i say ping, you say pong"},
                {"role": "user", "content": "ping"},
            ],
            timeout=(60 * 2),
            **connection_options,
        )

        return bool(response.choices[0].message.content)
