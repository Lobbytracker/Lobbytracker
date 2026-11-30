import asyncio
from datetime import datetime

import asyncpg

from config import TEST_DATABASE_URL


def populate_evaluations_test_data():
    """Populates the evaluations test data."""
    llm_output = [
        (1, 1),
        (1, 2),
        (2, 1),
        (2, 2),
        (3, 1),
        (3, 2),
        (4, 1),
        (4, 2),
    ]
    golden_standard = [
        (1, 1),
        (6, 2),
        (2, 5),
        (67, 69),
        (3, 1),
        (21, 7),
        (6, 1),
        (8, 2),
        (6, 7),
        (6, 9),
    ]

    return llm_output, golden_standard


def populate_concepts_test_data():
    """Populates the concepts test data."""
    concepts = [
        {
            "id": 1,
            "stance_label": "YES",
            "concept": "Improving cat girls rights leads to a more sustainable future.",
        },
        {
            "id": 2,
            "stance_label": "NO",
            "concept": "Cat girls are a threat to the environment and should be banned.",
        },
        {
            "id": 3,
            "stance_label": "YES",
            "concept": "Cat girls are a valuable part of society and should be protected.",
        },
        {
            "id": 4,
            "stance_label": "NO",
            "concept": "Cat girls are a waste of resources and should be eliminated.",
        },
        {
            "id": 5,
            "stance_label": "NO",
            "concept": "Unaligned AI will destroy the society so there is no point in saving the environment.",
        },
        {
            "id": 6,
            "stance_label": "YES",
            "concept": "One Tung Tung Tung Sahur a day will lower emissions.",
        },
        {
            "id": 7,
            "stance_label": "YES",
            "concept": "Tralalero Tralala is a product of Climate Change and just the tip of the iceberg.",
        },
    ]
    return concepts


def populate_documents_test_data():
    """Populates the documents test data."""
    documents = [
        {
            "id": 1,
            "document_id": 11,
            "fileName": "file1.txt",
            "author": "Tung Tung Tung Sahur",
            "content": "With the rise of brainrot, it is important to consider the impact of AI on the environment. "
            "AI-generated slop is a valuable part of society and should be protected.",
        },
        {
            "id": 2,
            "document_id": 12,
            "fileName": "file2.txt",
            "author": "Tralalero Tralala",
            "content": "The rise of brainrot is a threat to the environment and should be banned. "
            "AI-generated slop is a waste of resources and should be eliminated.",
        },
        {
            "id": 3,
            "document_id": 13,
            "fileName": "file3.txt",
            "author": "Cat Girl Rights Activist",
            "content": "Cat girls are a valuable part of society and should be protected. "
            "They help to lower emissions and improve the environment.",
        },
    ]
    return documents


def populate_evaluation_runs_test_data():
    """Populates the evaluation runs test data."""
    evaluation_runs = [
        {
            "id": 1,
            "model": "test-model",
            "prompt": "TEST PROMPT",
            "start_time": "2026-01-01 00:00:00",
            "end_time": "2026-01-01 00:10:00",
            "repetitions": 1,
            "completed_all": True,
        },
        {
            "id": 2,
            "model": "test-model-2",
            "prompt": "TEST PROMPT 2",
            "start_time": "2026-01-01 00:00:00",
            "end_time": "2026-01-01 00:10:00",
            "repetitions": 2,
            "completed_all": False,
        },
    ]
    return evaluation_runs


def populate_llm_output_test_data():
    """Populates the llm output test data."""
    llm_output = [
        {
            "id": 1,
            "run_id": 1,
            "document_id": 1,
            "concept_id": 6,
            "present": True,
            "passage": "AI-generated slop is a valuable part of society and should be protected.",
            "agreement": True,
            "status": "passed",
        },
        {
            "id": 2,
            "run_id": 1,
            "document_id": 1,
            "concept_id": 2,
            "present": False,
            "passage": None,
            "agreement": None,
            "status": "passed",
        },
        {
            "id": 3,
            "run_id": 2,
            "document_id": 3,
            "concept_id": 3,
            "present": True,
            "passage": "Cat girls are a valuable part of society and should be protected.",
            "agreement": True,
            "status": "passed",
        },
        {
            "id": 4,
            "run_id": 2,
            "document_id": 3,
            "concept_id": 4,
            "present": None,
            "passage": None,
            "agreement": None,
            "status": "failed",
        },
    ]
    return llm_output

def populate_prompt_data():
    """Populates prompt test data"""
    prompts = [
        {
            "id": "1",
            "prompt": (
                "Find concepts in the document and assess whether the concept is "
                "against or for the opinion express in the document"
            ),
            "is_default": True
        },
        {
            "id": "2",
            "prompt": (
                "Identify concepts in the policy texts and assess if the text itself "
                "is against or for the concepts"
            ),
            "is_default": False
        },

    ]
    return prompts


async def add_score_test_cases(conn):
    """Add reference answers, a failed-only run (3), and an empty run (4)."""
    await conn.execute("""
        INSERT INTO goldenStandard (document_id, concept_id) VALUES (1, 6), (3, 4);
        INSERT INTO evaluationRuns (id, model, prompt, start_time, end_time, completed_all)
        VALUES (3, 'test-model', 'TEST PROMPT', now(), now(), false),
               (4, 'test-model', 'TEST PROMPT', now(), now(), false);
        INSERT INTO llmOutput (run_id, document_id, concept_id, status)
        VALUES (3, 1, 6, 'failed');
    """)


async def populate_test_database():
    """Load shared examples into a freshly initialized test database."""
    conn = await asyncpg.connect(TEST_DATABASE_URL)
    try:
        async with conn.transaction():
            for doc in populate_documents_test_data():
                await conn.execute(
                    "INSERT INTO files (id, document_id, filename, author, content) "
                    "VALUES ($1, $2, $3, $4, $5)",
                    doc["id"], doc["document_id"], doc["fileName"], doc["author"], doc["content"],
                )
            for concept in populate_concepts_test_data():
                await conn.execute(
                    "INSERT INTO concepts (id, stance_label, concept) VALUES ($1, $2, $3)",
                    concept["id"], concept["stance_label"], concept["concept"],
                )
            for run in populate_evaluation_runs_test_data():
                await conn.execute("INSERT INTO prompts (prompt) VALUES ($1)", run["prompt"])
                await conn.execute(
                    "INSERT INTO evaluationRuns "
                    "(id, model, prompt, start_time, end_time, repetitions, completed_all) "
                    "VALUES ($1, $2, $3, $4, $5, $6, $7)",
                    run["id"], run["model"], run["prompt"],
                    datetime.fromisoformat(run["start_time"]), datetime.fromisoformat(run["end_time"]),
                    run["repetitions"], run["completed_all"],
                )
            for row in populate_llm_output_test_data():
                await conn.execute(
                    "INSERT INTO llmOutput (run_id, document_id, concept_id, present, passage, agreement, status) "
                    "VALUES ($1, $2, $3, $4, $5, $6, $7)",
                    row["run_id"], row["document_id"], row["concept_id"], row["present"],
                    row["passage"], row["agreement"], row["status"],
                )
            await add_score_test_cases(conn)
            for table in ("files", "concepts", "evaluationruns"):
                await conn.execute(
                    f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), MAX(id)) FROM {table}"
                )
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(populate_test_database())
