import re
from dataclasses import dataclass

from config import BACK_TO_MENU_COMMANDS
from error_handling import BackToMenu
from tui.theme import highlighted_text
from tui.tui_io import TuiIO


@dataclass(frozen=True)
class PromptSelection:
    """Prompt ID and whether it should become the default."""

    prompt_id: int
    make_default: bool


class TuiSelections:
    """Handle terminal input and selection flows for the TUI."""

    io: TuiIO

    def ask(self, prompt: str) -> str:
        """Prompt for user input."""
        while True:
            try:
                self.print_go_back_hint()
                value = self.io.input(prompt)
            except KeyboardInterrupt:
                self.io.output("\nCtrl+C does not work here. Type b to go back.")
                continue
            if value.strip().lower() in BACK_TO_MENU_COMMANDS:
                raise BackToMenu
            return value

    def print_cancel_hint(self):
        """Print instruction for cancellation."""
        self.io.output(
            highlighted_text(
                "To cancel, press ",
                "Ctrl+C, (on Windows, Ctrl+Break)",
                surrounding_style="muted",
            )
        )

    def print_go_back_hint(self):
        """Print instruction for going back to menu."""
        self.io.output(
            highlighted_text(
                "To get back to menu, press ",
                "b",
                surrounding_style="muted",
            )
        )

    def show_next_items(
        self, items, render_page, prompt, next_page_prompt, start=0
    ) -> tuple[str, int]:
        """Prints pages of items and returns the selection and next page index."""
        while True:
            page = items[start : start + 10]
            render_page(page, start)
            has_next_page = start + 10 < len(items)
            selection = (
                self.ask(next_page_prompt if has_next_page else f"{prompt}: ")
                .strip()
                .lower()
            )

            if selection == "x":
                if has_next_page:
                    start += 10
                else:
                    self.io.output("Ei enempää tiedostoja.")
                continue

            return selection, start

    @staticmethod
    def _parse_and_validate_ids(
        selection: str, valid_ids: set[int], single: bool = False
    ) -> tuple[list[int] | None, list[int]]:
        """Parse selected IDs and return them with any IDs not in the valid set."""
        try:
            ids = (
                [int(selection)]
                if single
                else [int(part) for part in selection.split(",")]
            )
        except ValueError:
            return None, []

        invalid_ids = [
            selected_id for selected_id in ids if selected_id not in valid_ids
        ]
        return ids, invalid_ids

    def ask_document_ids(self, documents, limit=None) -> list[int] | None:
        """Shows documents and returns the selected document IDs."""
        if not documents:
            self.io.output("Ei valittavia tiedostoja")
            return None

        valid_ids = {document["id"] for document in documents}
        single_document = limit == 1
        prompt = "\nAnna tiedoston ID" if single_document else "\nAnna tiedostojen ID:t"
        next_page_prompt = (
            "\nAnna tiedoston ID tai kirjoita x nähdäksesi seuraavat 10 tiedostoa: "
            if single_document
            else "\nAnna tiedostojen ID:t tai kirjoita x nähdäksesi seuraavat 10 tiedostoa: "
        )
        start = 0

        while True:
            selection, start = self.show_next_items(
                documents,
                self.print_documents,  # pylint: disable=no-member
                prompt,
                next_page_prompt,
                start,
            )
            if selection == "all":
                return [document["id"] for document in documents]

            ids, invalid_ids = self._parse_and_validate_ids(
                selection, valid_ids, single=single_document
            )
            if ids is None:
                message = (
                    "Väärä syöte. Anna yhden tiedoston ID tai x."
                    if single_document
                    else "Väärä syöte. Anna ID-numerot pilkulla erotettuna."
                )
                self.io.output(message)
                continue

            if invalid_ids:
                self.io.output(f"Tuntemattomat ID:t: {invalid_ids}")
                continue

            return ids

    def ask_concept_ids(self, concepts) -> list[int] | None:
        """Shows concepts and returns the concept ids."""
        if not concepts:
            self.io.output("Ei valittavia konsepteja")
            return None

        self.print_concepts(concepts)  # pylint: disable=no-member
        valid_ids = {concept["id"] for concept in concepts}

        while True:
            concept_ids = self.ask(
                "\nAnna konseptien ID numerot pilkulla erotettuna (esim. 1, 2, 3): "
            )

            ids, invalid_ids = self._parse_and_validate_ids(concept_ids, valid_ids)
            if ids is None:
                self.io.output("Väärä syöte. Anna ID-numerot pilkulla erotettuna.")
                continue

            if invalid_ids:
                self.io.output(f"Tuntemattomat ID:t: {invalid_ids}")
                continue

            return ids

    def ask_golden_standards_for_documents(self, golden_standards) -> list[int] | None:
        """Asks user which documents to search golden standards from."""
        if not golden_standards:
            self.io.output("Ei valittavia golden standardeja")
            return None

        while True:
            raw = self.ask("\nAnna tiedoston ID numerot (esim. 1, 2, 3): ")
            try:
                return [int(part) for part in raw.split(",")]
            except ValueError:
                self.io.output("Väärä syöte. Anna ID-numerot pilkulla erotettuna.")

    def ask_run_ids(self, runs) -> list[int] | None:
        """Shows runs and returns the selected run ids."""
        if not runs:
            self.io.output("Ei valittavia ajoja")
            return None

        prompt = "\nAnna ajojen ID:t"
        next_page_prompt = (
            "\nLaske ajojen F1-arvot antamalla ajon ID:t pilkulla erotettuna "
            "tai kirjoita x nähdäksesi seuraavat 10 ajoa: "
        )
        start = 0
        runs = runs[::-1]
        valid_ids = {run["id"] for run in runs}

        while True:
            selection, start = self.show_next_items(
                runs,
                self.print_runs,  # pylint: disable=no-member
                prompt,
                next_page_prompt,
                start,
            )
            ids, invalid_ids = self._parse_and_validate_ids(selection, valid_ids)
            if ids is None:
                self.io.output("Väärä syöte. Anna ID-numerot pilkulla erotettuna.")
                continue

            if invalid_ids:
                self.io.output(f"Tuntemattomat ID:t: {invalid_ids}")
                continue

            return ids

    def ask_prompt_selection(self, prompts) -> PromptSelection | None:
        """Shows prompts and returns the selected prompt, or None.

        "2" selects prompt 2; "2d" or "2D" also makes it the default.
        """
        if not prompts:
            self.io.output("Ei valittavia prompteja")
            return None

        valid_ids = {prompt["id"] for prompt in prompts}
        prompt = "\nAnna promptin ID (lisää D asettaaksesi oletukseksi, esim. 2D)"
        next_page_prompt = (
            "\nAnna promptin ID (esim. 2 tai 2D oletukseksi) "
            "tai kirjoita x nähdäksesi seuraavat 10 promptia: "
        )
        start = 0

        while True:
            selection, start = self.show_next_items(
                prompts,
                self.print_prompts,  # pylint: disable=no-member
                prompt,
                next_page_prompt,
                start,
            )
            match = re.fullmatch(r"(\d+)(d)?", selection)
            if not match:
                self.io.output("Väärä syöte. Anna ID, esim. 2 tai 2D.")
                continue

            prompt_id = int(match.group(1))
            if prompt_id not in valid_ids:
                self.io.output(f"Tuntematon ID: {prompt_id}")
                continue

            return PromptSelection(
                prompt_id=prompt_id,
                make_default=match.group(2) is not None,
            )
