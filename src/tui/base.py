from typing import Protocol

# Declare shared TUI component members so Pylint can analyze the mixins


class TuiIOProtocol(Protocol):
    """Input/output methods required by TUI components."""

    def input(self, message: str):
        """Read and return a line of user input."""
        ...

    def output(self, message, style=None, markup=False, highlight=False):
        """Display a message with optional Rich formatting."""
        ...


class TuiComponent:
    """Shared contract for components combined by the TUI facade."""

    io: TuiIOProtocol

    def print_documents(self, documents, start=0):
        """Render documents; implemented by the catalog view component."""
        raise NotImplementedError

    def print_concepts(self, concepts):
        """Render concepts; implemented by the catalog view component."""
        raise NotImplementedError

    def print_prompts(self, prompts, start=0):
        """Render prompts; implemented by the catalog view component."""
        raise NotImplementedError

    def print_runs(self, runs, start=0):
        """Render runs; implemented by the evaluation view component."""
        raise NotImplementedError
