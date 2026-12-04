import unittest
from unittest.mock import patch

from rich.console import Console

from tui.selections import PromptSelection
from tui.theme import TUI_THEME
from tui.tui import Tui


class IoStub:
    def __init__(self):
        self.inputs = []
        self.outputs = []
        self.console = Console(theme=TUI_THEME)

    def input(self, text):
        self.inputs.append(text)

    def output(self, item, style=None, markup=False, highlight=False):
        with self.console.capture() as capture:
            self.console.print(item, style=style, markup=markup, highlight=highlight)
        self.outputs.append(capture.get())


class TestTui(unittest.TestCase):
    def setUp(self):
        self.io = IoStub()
        self.tui = Tui(io=self.io)
        self.console = Console(theme=TUI_THEME)

    def test_format_document_name(self):
        name = "testname.txt"
        formated = self.tui.format_document_name(name)
        self.assertEqual("testname", formated)

    def test_ask_run_ids_with_no_runs(self):
        ids = self.tui.ask_run_ids([])

        self.assertIsNone(ids)
        self.assertEqual([], self.io.inputs)
        self.assertIn("Ei valittavia ajoja", "".join(self.io.outputs))

    def test_ask_run_ids_retries_after_invalid_input(self):
        runs = [{"id": 67}]
        with (
            patch.object(self.tui, "print_runs"),
            patch.object(self.io, "input", side_effect=["abc", "99", "67"]),
        ):
            ids = self.tui.ask_run_ids(runs)

        self.assertEqual([67], ids)
        output = "".join(self.io.outputs)
        self.assertIn("Väärä syöte", output)
        self.assertIn("Tuntemattomat ID:t: [99]", output)

    def test_ask_document_ids_retries_after_invalid_and_unknown_ids(self):
        documents = [{"id": 1}, {"id": 2}]
        with (
            patch.object(self.tui, "print_documents"),
            patch.object(self.io, "input", side_effect=["abc", "99", "1, 2"]),
        ):
            selection = self.tui.ask_document_ids(documents)

        self.assertEqual([1, 2], selection)
        output = "".join(self.io.outputs)
        self.assertIn("Väärä syöte", output)
        self.assertIn("Tuntemattomat ID:t: [99]", output)

    def test_ask_single_document_rejects_multiple_ids(self):
        documents = [{"id": 1}, {"id": 2}]
        with (
            patch.object(self.tui, "print_documents"),
            patch.object(self.io, "input", side_effect=["1,2", "2"]),
        ):
            selection = self.tui.ask_document_ids(documents, limit=1)

        self.assertEqual([2], selection)
        self.assertIn("Anna yhden tiedoston ID", "".join(self.io.outputs))

    def test_ask_all_documents_returns_integer_ids(self):
        documents = [{"id": 1}, {"id": 2}]
        with (
            patch.object(self.tui, "print_documents"),
            patch.object(self.io, "input", return_value="all"),
        ):
            selection = self.tui.ask_document_ids(documents)

        self.assertEqual([1, 2], selection)

    def test_ask_prompt_selection_returns_named_result(self):
        prompts = [{"id": 2}]
        with (
            patch.object(self.tui, "print_prompts"),
            patch.object(self.io, "input", return_value="2D"),
        ):
            selection = self.tui.ask_prompt_selection(prompts)

        self.assertEqual(PromptSelection(prompt_id=2, make_default=True), selection)

    def test_print_failed_batch_summary(self):
        self.tui.print_failed_batch_summary([(1, 2), (3, 4)])

        self.assertEqual(1, len(self.io.outputs))
        output = " ".join(self.io.outputs[0].split())
        self.assertIn("(tiedosto ID, konsepti ID): [(1, 2), (3, 4)]", output)

    def test_print_f1_score_formats_supplied_metrics(self):  # vibecoded test
        metrics = {
            "true_positives": 2,
            "false_positives": 1,
            "true_negatives": 3,
            "false_negatives": 0,
            "f1_micro": 0.8,
            "f1_macro": 0.75,
            "precision": 2 / 3,
            "recall": 1.0,
        }

        self.tui.print_f1_score(42, metrics)

        output = "".join(self.io.outputs)
        self.assertIn("Ajon 42 F1-arvot:", output)
        self.assertIn("True Positives: 2", output)
        self.assertIn("F1 score (micro): 0.8", output)
        self.assertIn("Precision: 0.6666666666666666", output)
