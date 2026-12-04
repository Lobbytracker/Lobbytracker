from unittest import IsolatedAsyncioTestCase
from uuid import uuid4

import asyncpg

from config import TEST_DATABASE_URL
from db import db_calls


class TestRunOutputs(IsolatedAsyncioTestCase):
    async def test_returns_only_successful_outputs_from_selected_run(self):
        pairs = await db_calls.retrieve_document_concept_pair(2, TEST_DATABASE_URL)

        self.assertEqual([(3, 3, True)], pairs)

    async def test_successful_retry_replaces_failed_output(self):
        conn = await asyncpg.connect(TEST_DATABASE_URL)
        self.addAsyncCleanup(conn.close)
        run_id = await db_calls.create_evaluation_run(
            "test-model", "TEST PROMPT", TEST_DATABASE_URL
        )
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM evaluationRuns WHERE id = $1", run_id
        )
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM llmOutput WHERE run_id = $1", run_id
        )

        failed = {
            "run_id": run_id,
            "document_id": 1,
            "concept_id": 6,
            "status": "failed",
            "present": None,
            "passage": None,
            "agreement": None,
        }
        await db_calls.save_output([failed], TEST_DATABASE_URL)
        failures, count = await db_calls.get_failed_outputs(run_id, TEST_DATABASE_URL)
        self.assertEqual(count, 1)
        self.assertEqual([tuple(row) for row in failures], [(1, 6)])
        self.assertEqual(
            await db_calls.retrieve_document_concept_pair(run_id, TEST_DATABASE_URL), []
        )

        await db_calls.save_output(
            [{**failed, "status": "passed", "present": False}], TEST_DATABASE_URL
        )
        self.assertEqual(
            await db_calls.get_failed_outputs(run_id, TEST_DATABASE_URL), ([], 0)
        )
        self.assertEqual(
            await db_calls.retrieve_document_concept_pair(run_id, TEST_DATABASE_URL),
            [(1, 6, False)],
        )
        row_count = await conn.fetchval(
            "SELECT COUNT(*) FROM llmOutput WHERE run_id = $1", run_id
        )
        self.assertEqual(row_count, 1)


class TestEvaluationRuns(IsolatedAsyncioTestCase):
    async def test_reusing_a_prompt_does_not_consume_a_prompt_id(self):
        conn = await asyncpg.connect(TEST_DATABASE_URL)
        self.addAsyncCleanup(conn.close)
        prompt = f"sequence-test-{uuid4()}"
        next_prompt = f"sequence-test-{uuid4()}"

        prompt_id = await db_calls.add_prompt(prompt, database_url=TEST_DATABASE_URL)
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM prompts WHERE prompt = $1", prompt
        )

        run_id = await db_calls.create_evaluation_run(
            "test_model", prompt, TEST_DATABASE_URL
        )
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM evaluationRuns WHERE id = $1", run_id
        )

        next_prompt_id = await db_calls.add_prompt(
            next_prompt, database_url=TEST_DATABASE_URL
        )
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM prompts WHERE prompt = $1", next_prompt
        )

        self.assertEqual(prompt_id + 1, next_prompt_id)

    async def create_test_run(self):
        conn = await asyncpg.connect(TEST_DATABASE_URL)
        self.addAsyncCleanup(conn.close)
        run_id = await db_calls.create_evaluation_run(
            "test_model", "TEST PROMPT", TEST_DATABASE_URL
        )
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM evaluationRuns WHERE id = $1", run_id
        )
        self.addAsyncCleanup(
            conn.execute, "DELETE FROM llmOutput WHERE run_id = $1", run_id
        )
        return run_id

    async def test_finishing_a_run_saves_its_completion_status_and_repetitions(self):
        run_id = await self.create_test_run()
        started = await db_calls.get_run_by_id(run_id, TEST_DATABASE_URL)
        self.assertEqual(started["model"], "test_model")
        self.assertEqual(started["prompt"], "TEST PROMPT")
        self.assertFalse(started["completed_all"])
        self.assertIsNone(started["repetitions"])

        await db_calls.save_evaluation_run(
            run_id, repetitions=2, completed_all=True, database_url=TEST_DATABASE_URL
        )

        finished = await db_calls.get_run_by_id(run_id, TEST_DATABASE_URL)
        self.assertTrue(finished["completed_all"])
        self.assertEqual(finished["repetitions"], 2)
        self.assertEqual(finished["start_time"], started["start_time"])
        self.assertGreaterEqual(finished["end_time"], started["end_time"])

    async def test_counts_distinct_documents_and_concepts_in_selected_run(self):
        run_id = await self.create_test_run()

        self.assertEqual(
            await db_calls.count_documents_in_run(run_id, TEST_DATABASE_URL), 0
        )
        self.assertEqual(
            await db_calls.count_concepts_in_run(run_id, TEST_DATABASE_URL), 0
        )

        pairs = [(1, 2), (1, 3), (2, 3), (2, 4)]
        await db_calls.save_output(
            [
                {
                    "run_id": run_id,
                    "document_id": doc,
                    "concept_id": concept,
                    "status": "passed",
                    "present": False,
                    "passage": None,
                    "agreement": None,
                }
                for doc, concept in pairs
            ],
            TEST_DATABASE_URL,
        )

        self.assertEqual(
            await db_calls.count_documents_in_run(run_id, TEST_DATABASE_URL), 2
        )
        self.assertEqual(
            await db_calls.count_concepts_in_run(run_id, TEST_DATABASE_URL), 3
        )

    async def test_failed_output_counts_but_an_empty_run_has_none(self):
        self.assertTrue(await db_calls.run_has_output(3, TEST_DATABASE_URL))
        self.assertFalse(await db_calls.run_has_output(4, TEST_DATABASE_URL))

    async def test_runtime_is_returned_in_seconds(self):
        self.assertEqual(await db_calls.count_runtime_in_run(1, TEST_DATABASE_URL), 600)
