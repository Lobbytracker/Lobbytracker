import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

import openai
from pydantic import BaseModel, ValidationError

from ai.provider import AIProvider
from config import (
    DEFAULT_MODEL,
    DEFAULT_PROMPT,
    DEFAULT_PROVIDER,
    MAX_API_CALL_ATTEMPTS,
)
from db.db_calls import create_evaluation_run, save_evaluation_run, save_output
from tui.tui_io import TuiIO


class ConceptResult(BaseModel):
    """Structured result of checking a concept in a document."""

    present: bool
    passage: str | None
    agreement: bool | None


class LlmManager:  # pylint: disable=too-many-instance-attributes
    """Call the language model and store concept analysis results."""

    def __init__(
        self,
        documents,
        concepts,
        model=DEFAULT_MODEL,
        prompt=DEFAULT_PROMPT,
        io=TuiIO,
        provider=DEFAULT_PROVIDER,
    ):
        self.io = io
        self.model = model
        self.prompt = prompt
        self.documents = documents if documents else None
        self.concepts = concepts if concepts else None
        self.session_list = []
        self.failed_api_calls = []
        self.client = AIProvider(provider).client

    def build_system_prompt(self, concept=None):
        """Returns prompt body for eval run and prompt+concept for system message"""
        if concept is None:
            return self.prompt

        return (
            f"{self.prompt}\nConcept: {concept['stance_label']}: {concept['concept']}"
        )

    def api_call(self, concept, document):
        """Asks the model if the concept appears in a document and returns the result."""
        response = self.client.beta.chat.completions.parse(
            messages=[
                {"role": "system", "content": self.build_system_prompt(concept)},
                {"role": "user", "content": document},
            ],
            model=self.model,
            response_format=ConceptResult,
        )

        result = response.choices[0].message.parsed

        return result

    def create_evaluation_run(self):
        """Creates a new evaluation run in the database and returns the run ID."""
        prompt = self.build_system_prompt()
        run_id = asyncio.run(create_evaluation_run(self.model, prompt))
        return run_id

    def finish_evaluation_run(self, run_id, completed_all):
        """Save the final state of the evaluation run"""
        asyncio.run(
            save_evaluation_run(
                run_id=run_id,
                repetitions=1,
                completed_all=completed_all,
            )
        )

    def call_aitta(self, run_id, on_result=None):
        """Analyzes each concept in the selected document and returns results and failures."""
        document_id = self.documents["id"]
        for concept in self.concepts:
            result, failed = self.call_pair(
                run_id, self.documents, concept, on_result=on_result
            )
            if failed:
                self.failed_api_calls.append((document_id, concept["id"]))
                continue
            self.session_list.append(result)
        return self.session_list, self.failed_api_calls

    def call_pair(self, run_id, document_row, concept, on_result=None):
        """Runs one document/concept pair with attempts; saves and returns (result, failed)."""
        api_call_result = None
        for attempt in range(MAX_API_CALL_ATTEMPTS):
            print(
                f"[{datetime.now(ZoneInfo('Europe/Helsinki')):%H:%M}] "
                f"Processing concept {concept['id']} (attempt {attempt + 1})..."
            )
            try:
                api_call_result = self.api_call(concept, document_row["content"])
                break
            except (openai.APIError, ValidationError) as e:
                self.io.output(
                    f"Concept {concept['id']} attempt {attempt + 1} failed: {e}"
                )

        failed = api_call_result is None
        result = {
            "run_id": run_id,
            "document_id": document_row["id"],
            "concept_id": concept["id"],
            "concept": concept["concept"],
            "status": "failed" if failed else "passed",
            "present": None if failed else api_call_result.present,
            "passage": (
                None
                if failed or not api_call_result.present
                else api_call_result.passage
            ),
            "agreement": None if failed else api_call_result.agreement,
        }
        self.output_to_db(result)  # saved for both passed and failed
        if not failed and on_result is not None:
            on_result(result)
        return result, failed

    def completed_all(self):
        """Returns True if all API calls were successful, False otherwise."""
        return not self.failed_api_calls

    def output_to_db(self, result):
        """Saves LLM output to the database."""
        asyncio.run(save_output([result]))
