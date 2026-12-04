from tui.base import TuiComponent
from tui.theme import add_id_column, create_table, format_json


class TuiEvaluationViews(TuiComponent):  # pylint: disable=abstract-method
    """Render evaluation runs, results, and batch summaries."""

    def print_runs(self, runs: list, start: int = 0):
        """Prints runs."""
        table = create_table(f"\nAikaisemmat ajot {start + 1}-{start + len(runs)}:")
        add_id_column(table, "ID")
        table.add_column("Malli")
        table.add_column("Prompti")
        table.add_column("Dokumenttien määrä", justify="right")
        table.add_column("Konseptien määrä", justify="right")
        table.add_column("Suoritusaika", justify="right")

        for run in runs:
            table.add_row(
                str(run["id"]),
                run["model"],
                str(run["prompt"]),
                str(run["document_count"]),
                str(run["concept_count"]),
                str(run["runtime"]),
            )
        self.io.output(table)

    def print_run_summary(self, summary: dict):
        """Prints the chosen run's F1 summary."""
        cols = list(summary.keys())
        rows = []

        for i in range(len(summary["ids"])):
            row = []
            for value in summary.values():
                row.append(str(value[i]))
            rows.append(row)

        table = create_table("\nTiedot valituista ajoista:")
        for col in cols:
            table.add_column(col)
        for row in rows:
            table.add_row(*row)
        self.io.output(table)

    def print_output(self, output):
        """Print output as formatted JSON."""
        self.io.output(format_json(output))

    def print_f1_score(self, run_id, metrics):
        """Prints the calculated F1 metrics for an evaluation run."""
        self.io.output("\n--- F1-arvojen laskenta ---")
        self.io.output(f"Ajon {run_id} F1-arvot:")
        self.io.output(f"True Positives: {metrics['true_positives']}")
        self.io.output(f"False Positives: {metrics['false_positives']}")
        self.io.output(f"True Negatives: {metrics['true_negatives']}")
        self.io.output(f"False Negatives: {metrics['false_negatives']}")
        self.io.output(f"F1 score (micro): {metrics['f1_micro']}")
        self.io.output(f"F1 score (macro): {metrics['f1_macro']}")
        self.io.output(f"Precision: {metrics['precision']}")
        self.io.output(f"Recall: {metrics['recall']}")

    def print_f1_unavailable(self, run_id):
        """Prints a message when a run has no successful results to score."""
        self.io.output(
            f"\nAjolla {run_id} ei ole onnistuneita tuloksia, F1-arvoja ei voi laskea."
        )

    def print_run_has_no_output(self, run_id):
        """Prints a message when a run has no output."""
        self.io.output(f"Ajolla {run_id} ei ole tuloksia.")

    def print_batch_summary(self, completed_count, failed_count):
        """Prints a summary for batch processing."""
        self.io.output(
            f"Ajo valmis: {completed_count} onnistui, {failed_count} epäonnistui. "
        )

    def print_failed_batch_summary(self, failed_pairs):
        """Prints a summary if there are failed pairs in batch processing."""
        self.io.output(
            "\nEpäonnistuneet dokumentti-konseptiparit "
            f"(tiedosto ID, konsepti ID): {failed_pairs}"
        )

    def print_rerun_notice(self, rerun, max_reruns, count):
        """Prints the rerun info."""
        self.io.output(
            f"{count} epäonnistunutta paria, automaattinen uudelleenajo {rerun}/{max_reruns}..."
        )
