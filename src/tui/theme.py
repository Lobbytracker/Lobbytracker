from rich import box
from rich.json import JSON
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

TUI_THEME = Theme(
    {
        "highlight": "bold green",
        "muted": "dim",
        "table.header": "bold magenta",
        "table.document_id": "bold cyan",
        "table.selected": "bold green",
    }
)


def create_table(title, simple_box=True):
    """Create a table with the TUI's shared defaults."""
    options = {
        "title": title,
        "show_header": True,
        "header_style": "table.header",
    }
    if simple_box:
        options["box"] = box.SIMPLE
    return Table(**options)


def add_id_column(table, title):
    """Add the standard right-aligned, muted ID column to a table."""
    table.add_column(title, style="muted", justify="right")


def styled_text(value, style):
    """Create text using a named style from the TUI theme."""
    return Text(value, style=style)


def highlighted_text(prefix, value, suffix="", surrounding_style=None):
    """Create text with one highlighted section and optional surrounding style."""
    text = Text(prefix, style=surrounding_style)
    text.append(value, style="highlight")
    text.append(suffix, style=surrounding_style)
    return text


def format_json(value):
    """Format data as highlighted JSON using the TUI's standard settings."""
    return JSON.from_data(value, indent=2, ensure_ascii=False, highlight=True)
