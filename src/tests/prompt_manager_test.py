import unittest
from unittest.mock import AsyncMock, patch

import asyncpg

import populate_test_data
from prompts.prompt_manager import PromptAlreadyExistsError, PromptManager


class TestPromptManager(unittest.TestCase):
    def setUp(self):
        self.prompts = populate_test_data.populate_prompt_data()
        self.manager = PromptManager(all_prompts=self.prompts)

    def test_select_prompt(self):
        with patch(
            "prompts.prompt_manager.db.get_prompt_by_id", new_callable=AsyncMock
        ) as get_prompt:
            get_prompt.return_value = self.prompts[0]
            selected = self.manager.select_prompt(self.prompts[0]["id"])

        self.assertEqual(self.prompts[0], selected)
        get_prompt.assert_awaited_once_with(self.prompts[0]["id"])

    def test_get_all_ids(self):
        selected = self.manager.get_all_ids()
        self.assertEqual({"1", "2"}, selected)

    def test_get_default(self):
        with patch(
            "prompts.prompt_manager.db.get_default_prompt", new_callable=AsyncMock
        ) as get_default_prompt:
            get_default_prompt.return_value = self.prompts[0]
            selected = self.manager.get_default()

        self.assertEqual(self.prompts[0], selected)
        get_default_prompt.assert_awaited_once_with()

    def test_add_prompt_persists_and_refreshes(self):
        with (
            patch(
                "prompts.prompt_manager.db.add_prompt", new_callable=AsyncMock
            ) as add_prompt,
            patch.object(self.manager, "refresh") as refresh,
        ):
            add_prompt.return_value = 42
            prompt_id = self.manager.add_prompt(
                "Skibidi bibiibibi bop yes yes yes brainrot brrr"
            )

        self.assertEqual(42, prompt_id)
        add_prompt.assert_awaited_once_with(
            "Skibidi bibiibibi bop yes yes yes brainrot brrr"
        )
        refresh.assert_called_once_with()

    def test_add_prompt_translates_duplicate_error(self):
        duplicate_error = asyncpg.exceptions.UniqueViolationError("duplicate prompt")
        with (
            patch(
                "prompts.prompt_manager.db.add_prompt", new_callable=AsyncMock
            ) as add_prompt,
            patch.object(self.manager, "refresh") as refresh,
        ):
            add_prompt.side_effect = duplicate_error

            with self.assertRaises(PromptAlreadyExistsError) as raised:
                self.manager.add_prompt(
                    "Skibidi bibiibibi bop yes yes yes brainrot brrr"
                )

        self.assertIs(raised.exception.__cause__, duplicate_error)
        refresh.assert_not_called()
