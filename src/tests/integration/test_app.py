from unittest.mock import patch

from app import App
from evaluations.run_manager import RunManager
from tui.tui import Tui


def print_selected_runs(selection):
    tui = Tui()
    app = App(tui=tui, documents=None, concepts=None, golden_standards=None, runs=RunManager(), prompts=None)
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
