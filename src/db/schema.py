"""SQLAlchemy metadata matching the existing PostgreSQL initializer."""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Table,
    Text,
    UniqueConstraint,
    false,
)

metadata_obj = MetaData()

concepts = Table(
    "concepts",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("stance_label", Text),
    Column("concept", Text),
)

files = Table(
    "files",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("document_id", Integer, nullable=False),
    Column("filename", Text),
    Column("author", Text),
    Column("content", Text),
)

golden_standard = Table(
    "goldenstandard",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("document_id", Integer, ForeignKey("files.id"), nullable=False),
    Column("concept_id", Integer, ForeignKey("concepts.id"), nullable=False),
    Column("passage", Text),
    Column("agreement", Text),
)

prompts = Table(
    "prompts",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("prompt", Text, nullable=False, unique=True),
    Column("is_default", Boolean, nullable=False, server_default=false()),
)

Index(
    "one_default_prompt",
    prompts.c.is_default,
    unique=True,
    postgresql_where=prompts.c.is_default,
)

evaluation_runs = Table(
    "evaluationruns",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("model", Text, nullable=False),
    Column("prompt", Text, ForeignKey("prompts.prompt"), nullable=False),
    Column("start_time", DateTime(timezone=False), nullable=False),
    Column("end_time", DateTime(timezone=False), nullable=False),
    Column("repetitions", Integer),
    Column("completed_all", Boolean, nullable=False),
)

llm_output = Table(
    "llmoutput",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("run_id", Integer, ForeignKey("evaluationruns.id"), nullable=False),
    Column("document_id", Integer, ForeignKey("files.id"), nullable=False),
    Column("concept_id", Integer, ForeignKey("concepts.id"), nullable=False),
    Column("present", Boolean),
    Column("passage", Text),
    Column("agreement", Boolean),
    Column("status", Text, nullable=False),
    CheckConstraint("present OR agreement IS NULL"),
    CheckConstraint("status IN ('failed', 'passed')"),
    UniqueConstraint("run_id", "document_id", "concept_id"),
)
