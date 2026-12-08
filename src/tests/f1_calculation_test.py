import unittest
from unittest.mock import patch

from evaluations.f1_calculation import F1Calculator
from evaluations.run_manager import RunManager


class TestF1Calculator(unittest.TestCase):
    def setUp(self):
        self.llm_output = [(1, 1, True), (1, 2, True), (2, 2, True)]
        self.golden_standard = [(1, 1), (2, 2), (3, 3)]
        self.calculator = F1Calculator(None, self.llm_output, self.golden_standard)

    def test_encode_data(self):
        encoded_llm = self.calculator.llm_output
        encoded_golden_standard = self.calculator.golden_standard
        self.assertEqual(encoded_llm, [1, 1, 1])
        self.assertEqual(encoded_golden_standard, [1, 0, 1])

    def test_calculate_f1_micro(self):
        tp = 2
        fp = 1
        fn = 1
        f1_correct = round(tp / (tp + 0.5 * (fp + fn)), 4)
        f1_micro = self.calculator.calculate_f1_micro()
        self.assertEqual(f1_correct, f1_micro)

    def test_calculate_f1_macro(self):
        f1_label_0 = 0 / (0 + 0.5 * (1 + 0))
        f1_label_1 = 2 / (2 + 0.5 * (1 + 0))

        f1_correct = round((f1_label_0 + f1_label_1) / 2, 4)
        f1_macro = self.calculator.calculate_f1_macro()
        self.assertEqual(f1_correct, f1_macro)

    def test_calculate_precision(self):
        tp = 2
        fp = 1
        precision_correct = round(tp / (tp + fp), 4)
        precision = self.calculator.calculate_precision()
        self.assertEqual(precision_correct, precision)

    def test_calculate_recall(self):
        tp = 2
        fn = 0
        recall_correct = round(tp / (tp + fn), 4)
        recall = self.calculator.calculate_recall()
        self.assertEqual(recall_correct, recall)

    @patch("evaluations.f1_calculation.DataEncoding")  # vibecoded test
    def test_run_id_is_passed_to_data_encoding(self, data_encoding):
        data_encoding.return_value.encode_data.return_value = ([], [], [])

        F1Calculator(run_id=42)

        data_encoding.assert_called_once_with(42, None, None)

    @patch("evaluations.run_manager.F1Calculator")  # vibecoded test
    def test_run_manager_returns_metrics_for_successful_output(self, calculator):
        run_info = calculator.return_value
        run_info.llm_output = [1]
        run_info.calculate_true_positives.return_value = 1
        run_info.calculate_false_positives.return_value = 0
        run_info.calculate_true_negatives.return_value = 2
        run_info.calculate_false_negatives.return_value = 0
        run_info.calculate_f1_micro.return_value = 1.0
        run_info.calculate_f1_macro.return_value = 1.0
        run_info.calculate_precision.return_value = 1.0
        run_info.calculate_recall.return_value = 1.0
        run_manager = RunManager.__new__(RunManager)

        metrics = run_manager.get_f1_info(42)

        self.assertEqual(
            {
                "true_positives": 1,
                "false_positives": 0,
                "true_negatives": 2,
                "false_negatives": 0,
                "f1_micro": 1.0,
                "f1_macro": 1.0,
                "precision": 1.0,
                "recall": 1.0,
            },
            metrics,
        )

    @patch("evaluations.run_manager.F1Calculator")  # vibecoded test
    def test_run_manager_returns_none_when_no_successful_output(self, calculator):
        calculator.return_value.llm_output = []
        run_manager = RunManager.__new__(RunManager)

        self.assertIsNone(run_manager.get_f1_info(42))
