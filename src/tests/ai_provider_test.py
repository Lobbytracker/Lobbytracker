from unittest.mock import Mock, patch

from ai.provider import AIProvider, create_client
from app import App
from config import DEFAULT_PROVIDER
from tui.tui import Tui


def test_aitta_is_default_provider():
    app = App(Mock(), None, None, None, None, None)

    assert DEFAULT_PROVIDER == "Aitta"
    assert app.selected_provider == DEFAULT_PROVIDER


def test_main_menu_displays_model_without_provider():
    io = Mock()

    Tui(io).print_instructions("local-model")

    status = io.output.call_args_list[0].args[0]
    assert "local-model" in status
    assert "Aitta" not in status
    assert "LiteLLM" not in status


def test_litellm_client_uses_configured_endpoint_and_key():
    with (
        patch("ai.provider.load_dotenv"),
        patch.dict(
            "os.environ",
            {
                "LITELLM_BASE_URL": "http://litellm.example/v1",
                "LITELLM_API_KEY": "test-key",
            },
            clear=True,
        ),
        patch("ai.provider.openai.OpenAI") as openai_client,
    ):
        create_client("LiteLLM")

    assert openai_client.call_args.kwargs["base_url"] == "http://litellm.example/v1"
    assert openai_client.call_args.kwargs["api_key"] == "test-key"


def test_litellm_models_are_read_from_openai_compatible_api():
    client = Mock()
    client.models.list.return_value.data = [
        Mock(id="local-model"),
        Mock(id="hosted-model"),
    ]

    with patch("ai.provider.create_client", return_value=client):
        models = AIProvider("LiteLLM").get_available_models()

    assert models == ["local-model", "hosted-model"]
    client.models.list.assert_called_once_with()


def test_litellm_connection_check_disables_reasoning_and_limits_tokens():
    client = Mock()
    client.beta.chat.completions.parse.return_value = Mock(
        choices=[Mock(message=Mock(content="pong"))]
    )

    with patch("ai.provider.create_client", return_value=client):
        ai_provider = AIProvider("LiteLLM")
        assert ai_provider.check_connection("local-model")
    call = client.beta.chat.completions.parse.call_args
    assert call.kwargs["max_tokens"] == 8
    assert call.kwargs["reasoning_effort"] == "none"


def test_changing_provider_selects_and_tests_its_model():
    tui = Mock()
    tui.ask.side_effect = ["2", "1"]
    app = App(tui, None, None, None, None, None)

    with (patch("app.AIProvider") as ai_provider,):
        ai_provider.return_value.get_available_models.return_value = ["litellm-model"]
        ai_provider.return_value.check_connection.return_value = True
        app.change_provider()

    assert app.selected_provider == "LiteLLM"
    assert app.selected_model == "litellm-model"
    ai_provider.assert_called_once_with("LiteLLM")
    ai_provider.return_value.check_connection.assert_called_once_with("litellm-model")
