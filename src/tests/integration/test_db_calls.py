from unittest import IsolatedAsyncioTestCase

from config import TEST_DATABASE_URL
from db.db_calls import retrieve_document_concept_pair


class TestRunOutputs(IsolatedAsyncioTestCase):
    async def test_returns_only_successful_outputs_from_selected_run(self):
        pairs = await retrieve_document_concept_pair(2, TEST_DATABASE_URL)

        self.assertEqual([(3, 3, True)], pairs)
