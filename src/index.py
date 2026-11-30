from app import App
from concepts.concept_management import ConceptManager
from documents.document_management import DocumentManager
from evaluations.run_manager import RunManager
from goldenstandards.goldenstandard_manager import GoldenStandardManager
from prompts.prompt_manager import PromptManager
from tui.tui import Tui

if __name__ == "__main__":
    app = App(
        tui=Tui(),
        documents=DocumentManager(),
        concepts=ConceptManager(),
        golden_standards=GoldenStandardManager(),
        runs=RunManager(),
        prompts=PromptManager(),
    )
    app.main()
