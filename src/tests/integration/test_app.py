from unittest.mock import Mock, call, patch

from app import App
from evaluations.run_manager import RunManager
from prompts.prompt_manager import PromptAlreadyExistsError
from tui.tui import Tui


def print_selected_runs(selection):
    tui = Tui()
    app = App(
        tui=tui,
        documents=None,
        concepts=None,
        golden_standards=None,
        runs=RunManager(),
        prompts=None,
    )
    with patch.object(tui.io, "input", side_effect=[selection]):
        app.print_runs()


def test_selected_runs_show_their_own_scores(capsys):
    print_selected_runs("1,2")
    output = capsys.readouterr().out
    first, second = output.split("Ajon 1 F1-arvot:")[1].split("Ajon 2 F1-arvot:")
    assert "F1 score (micro): 1.0" in first.splitlines()
    assert "F1 score (macro): 1.0" in first.splitlines()
    assert "F1 score (micro): 0.0" in second.splitlines()
    assert "F1 score (macro): 0.0" in second.splitlines()


def test_failed_and_empty_runs_do_not_prevent_scoring_the_next_run(capsys):
    print_selected_runs("3,4,1")
    output = capsys.readouterr().out
    messages, scores = output.split("Ajon 1 F1-arvot:")
    assert "Ajolla 3 ei ole onnistuneita tuloksia" in messages
    assert "Ajolla 4 ei ole tuloksia." in messages
    assert "F1 score (" not in messages
    assert "F1 score (micro): 1.0" in scores.splitlines()


def test_calculate_f1_passes_metrics_to_tui():  # vibecoded test
    tui = Mock()
    runs = Mock()
    metrics = {"f1_micro": 1.0}
    runs.get_f1_info.return_value = metrics
    app = App(
        tui=tui,
        documents=None,
        concepts=None,
        golden_standards=None,
        runs=runs,
        prompts=None,
    )

    runs.run_has_output.return_value = True
    app.calculate_f1(42)

    runs.run_has_output.assert_called_once_with(42)
    tui.print_f1_score.assert_called_once_with(42, metrics)


def test_calculate_f1_reports_run_without_output():  # vibecoded test
    tui = Mock()
    runs = Mock()
    app = App(
        tui=tui,
        documents=None,
        concepts=None,
        golden_standards=None,
        runs=runs,
        prompts=None,
    )

    runs.run_has_output.return_value = False
    app.calculate_f1(42)

    runs.run_has_output.assert_called_once_with(42)
    tui.print_run_has_no_output.assert_called_once_with(42)
    runs.get_f1_info.assert_not_called()


def test_calculate_f1_reports_no_successful_results():  # vibecoded test
    tui = Mock()
    runs = Mock()
    runs.get_f1_info.return_value = None
    app = App(
        tui=tui,
        documents=None,
        concepts=None,
        golden_standards=None,
        runs=runs,
        prompts=None,
    )

    runs.run_has_output.return_value = True
    app.calculate_f1(42)

    runs.run_has_output.assert_called_once_with(42)
    tui.print_f1_unavailable.assert_called_once_with(42)


def test_print_runs_passes_integer_ids_to_f1_calculation():
    tui = Mock()
    tui.ask_run_ids.return_value = [1, 2]
    runs = Mock()
    runs.get_preview_info.return_value = [{"id": 1}, {"id": 2}]
    app = App(
        tui=tui,
        documents=None,
        concepts=None,
        golden_standards=None,
        runs=runs,
        prompts=None,
    )
    app.calculate_f1 = Mock()

    app.print_runs()

    tui.ask_run_ids.assert_called_once_with(runs.get_preview_info.return_value)
    app.calculate_f1.assert_has_calls([call(1), call(2)])


def test_compare_runs_passes_integer_ids_to_summary():
    tui = Mock()
    tui.ask_run_ids.return_value = [1, 2]
    runs = Mock()
    runs.get_preview_info.return_value = [{"id": 1}, {"id": 2}]
    app = App(
        tui=tui,
        documents=None,
        concepts=None,
        golden_standards=None,
        runs=runs,
        prompts=None,
    )

    app.compare_runs()

    tui.ask_run_ids.assert_called_once_with(runs.get_preview_info.return_value)
    runs.get_summary_info.assert_called_once_with([1, 2])


def test_add_prompt_delegates_persistence_and_handles_duplicates():
    prompt = "Skibidi bibiibibi bop yes yes yes brainrot brrr"
    tui = Mock()
    tui.ask.side_effect = [prompt, prompt]
    prompts = Mock()
    prompts.add_prompt.side_effect = [PromptAlreadyExistsError(), 42]
    app = App(tui, None, None, None, None, prompts)

    app.add_prompt()

    assert prompts.add_prompt.call_args_list == [call(prompt), call(prompt)]
    prompts.refresh.assert_not_called()
    assert tui.io.output.call_args_list == [
        call("Tämä prompti on jo olemassa."),
        call("Prompti lisätty (id 42)."),
    ]


def test_search_from_file_does_not_return_unused_results():
    app = App(Mock(), Mock(), Mock(), None, None, Mock())
    app._get_selected_documents = Mock(return_value=[{}])
    app.tui.ask_concept_ids.return_value = [1]
    app.concepts.select_concepts.return_value = [{}]
    app.get_active_prompt = Mock(return_value="test prompt")
    app.calculate_f1 = Mock()
    manager = Mock()
    manager.create_evaluation_run.return_value = 1
    manager.completed_all.return_value = True

    with patch("app.LlmManager", return_value=manager):
        result = app.search_from_file()

    assert result is None
