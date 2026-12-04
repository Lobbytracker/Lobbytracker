import asyncio

import db.db_calls as db
from evaluations.f1_calculation import F1Calculator


class RunManager:
    """Class for managing evaluation run infromation."""

    def __init__(self, all_runs=None):
        if not all_runs:
            self.all_runs = asyncio.run(self.get_all_from_db())
        else:
            self.all_runs = all_runs

    async def get_all_from_db(self):
        """Returns all runs from the database."""
        return await db.get_runs()

    async def run_has_output(self, run_id):
        """Checks if a given run has any output."""
        output_count = await db.run_has_output(run_id)
        return output_count > 0

    def get_next_ten_runs(self, start):
        """Returns 10 runs starting from the given index, newest run first."""

        return self.all_runs[::-1][start : start + 10]

    def get_by_ids(self, selected_ids: str):
        """Returns all runs that contain the given ids."""
        ids_to_list = [int(value.strip()) for value in str(selected_ids).split(",")]
        return [run for run in self.all_runs if run["id"] in ids_to_list]

    def get_all_ids(self):
        """Returns the ids of all runs as a set."""
        return {run["id"] for run in self.all_runs}

    def get_preview_info(self):
        """Returns a list of dictionaries containing preview information for each run."""
        self.all_runs = asyncio.run(self.get_all_from_db())
        runs = []
        for run in self.all_runs:
            runs.append(
                {
                    "id": run["id"],
                    "model": run["model"],
                    "prompt": run["prompt"][:100] + "...",
                    "document_count": self.count_documents_in_run(run["id"]),
                    "concept_count": self.count_concepts_in_run(run["id"]),
                    "runtime": self.count_runtime_in_run(run["id"]),
                }
            )
        return runs

    def get_f1_info(self, run_id):
        """Returns calculated F1 metrics, or None when no successful results exist."""
        run_info = F1Calculator(run_id)
        if not run_info.llm_output:
            return None
        return self._calculate_f1_metrics(run_info)

    def count_documents_in_run(self, run_id):
        """Counts the number of documents in a given evaluation run."""
        return asyncio.run(db.count_documents_in_run(run_id))

    def count_concepts_in_run(self, run_id):
        """Counts the number of concepts in a given evaluation run."""
        return asyncio.run(db.count_concepts_in_run(run_id))

    @staticmethod
    def _calculate_f1_metrics(run_info):
        """Returns the F1 and confusion-matrix metrics for a calculator."""
        return {
            "true_positives": run_info.calculate_true_positives(),
            "false_positives": run_info.calculate_false_positives(),
            "true_negatives": run_info.calculate_true_negatives(),
            "false_negatives": run_info.calculate_false_negatives(),
            "f1_micro": run_info.calculate_f1_micro(),
            "f1_macro": run_info.calculate_f1_macro(),
            "precision": run_info.calculate_precision(),
            "recall": run_info.calculate_recall(),
        }

    def get_summary_info(self, run_ids: str):
        """Returns the summary info for the given runs."""
        runs = self.get_by_ids(run_ids)
        summary = {}
        summary["ids"] = [
            "model",
            "prompt",
            "F1 (macro)",
            "F1 (micro)",
            "precision",
            "recall",
            "tp",
            "tn",
            "fp",
            "fn",
        ]
        for run in runs:
            run_info = F1Calculator(run["id"])
            metrics = self._calculate_f1_metrics(run_info)
            new_run = [
                run["model"],
                f"{str(run["prompt"])[:20]}...",
                round(metrics["f1_macro"], 4),
                round(metrics["f1_micro"], 4),
                round(metrics["precision"], 4),
                round(metrics["recall"], 4),
                metrics["true_positives"],
                metrics["true_negatives"],
                metrics["false_positives"],
                metrics["false_negatives"],
            ]
            summary[f"{run["id"]}"] = new_run

        return summary

    def count_runtime_in_run(self, run_id):
        """Counts the runtime of a given evaluation run."""
        runtime_seconds = asyncio.run(db.count_runtime_in_run(run_id))
        return self.format_runtime(runtime_seconds)

    @staticmethod
    def format_runtime(runtime_seconds):
        """Formats the runtime to user-friendly format."""
        if runtime_seconds is None:
            return "-"

        total_seconds = max(0, int(float(runtime_seconds) + 0.5))
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours:
            return f"{hours}h {minutes}m {seconds}s"
        if minutes:
            return f"{minutes}m {seconds}s"
        return f"{seconds}s"
