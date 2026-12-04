import asyncio

import asyncpg

import db.db_calls as db


class PromptAlreadyExistsError(Exception):
    """Raised when a prompt with the same text already exists."""


class PromptManager:
    """Class for managing prompt information."""

    def __init__(self, all_prompts=None):
        if all_prompts is None:
            self.all_prompts = self.get_all_from_db()
        else:
            self.all_prompts = all_prompts

    def get_all_from_db(self):
        """Returns all prompts from the database."""
        return [dict(row) for row in asyncio.run(db.get_prompts())]

    def refresh(self):
        """Reloads the prompts from the database."""
        self.all_prompts = self.get_all_from_db()

    def select_prompt(self, prompt_id: int):
        """Returns the prompt with the given id, or None."""
        prompt = asyncio.run(db.get_prompt_by_id(prompt_id))
        return dict(prompt) if prompt is not None else None

    def get_default(self):
        """Returns the default prompt, or None if none is set."""
        prompt = asyncio.run(db.get_default_prompt())
        return dict(prompt) if prompt is not None else None

    def set_default(self, prompt_id: int):
        """Sets the default in the database and refreshes the list."""
        asyncio.run(db.set_default_prompt(prompt_id))
        self.refresh()

    def add_prompt(self, prompt: str) -> int:
        """Adds a prompt and refreshes the cached prompt list."""
        try:
            prompt_id = asyncio.run(db.add_prompt(prompt))
        except asyncpg.exceptions.UniqueViolationError as error:
            raise PromptAlreadyExistsError from error

        self.refresh()
        return prompt_id

    def get_all_ids(self):
        """Get all prompt IDs."""
        return {p["id"] for p in self.all_prompts}
