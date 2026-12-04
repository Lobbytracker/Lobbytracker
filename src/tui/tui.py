from tui.catalog_views import TuiCatalogViews
from tui.evaluation_views import TuiEvaluationViews
from tui.selections import TuiSelections
from tui.tui_io import TuiIO


class Tui(TuiSelections, TuiCatalogViews, TuiEvaluationViews):  # pylint: disable=too-few-public-methods
    """Public TUI facade combining selection and rendering components."""

    def __init__(self, io=TuiIO):
        self.io = io
