```mermaid
---
title: Lobbytracker class dependencies
---
flowchart TB

subgraph group_user_interface["User interface"]
  node_app_controller["App menu controller<br/>[app.py]"]
  node_tui_shell["TUI shell<br/>[tui.py]"]
  node_selections["Selection flows<br/>[selections.py]"]
  node_catalog_views["Catalog views<br/>[catalog_views.py]"]
  node_evaluation_views["Evaluation views"]
  node_tui_io["Console IO<br/>[tui_io.py]"]
  node_theme["Rich theme<br/>[theme.py]"]
  node_error_handling["Back-to-menu errors<br/>[error_handling.py]"]
end

subgraph group_ai_analysis["AI analysis"]
  node_ai_manager["LLM stance manager<br/>[ai.py]"]
  node_batch_manager["Batch processing<br/>[batch.py]"]
  node_provider["Provider client<br/>[provider.py]"]
end

subgraph group_data_catalog["Data catalog"]
  node_prompt_manager["Prompt manager<br/>[prompt_manager.py]"]
  node_concept_manager["Concept manager"]
  node_document_manager["Document manager"]
  node_golden_manager["Golden standards"]
end

subgraph group_evaluation["Evaluation"]
  node_run_manager["Run manager<br/>[run_manager.py]"]
  node_f1_calculator["F1 calculator<br/>[f1_calculation.py]"]
  node_encoding["Output encoding<br/>[encoding.py]"]
end

subgraph group_persistence["Persistence and config"]
  node_db_calls["Database calls<br/>[db_calls.py]"]
  node_postgres_db[("PostgreSQL store<br/>[schema.py]")]
  node_config["Configuration<br/>[config.py]"]
end

node_researcher(("Researcher"))
node_llm_service["Aitta / LiteLLM"]

node_researcher -->|"uses menu"| node_tui_shell
node_tui_shell -->|"delegates to"| node_selections
node_tui_shell -->|"delegates to"| node_catalog_views
node_tui_shell -->|"delegates to"| node_evaluation_views
node_app_controller -->|"calls"| node_tui_shell
node_app_controller -->|"creates"| node_ai_manager
node_app_controller -->|"calls"| node_batch_manager
node_app_controller -->|"queries"| node_provider
node_app_controller -->|"manages prompts"| node_prompt_manager
node_app_controller -->|"selects concepts"| node_concept_manager
node_app_controller -.->|"uses documents"| node_document_manager
node_app_controller -.->|"uses golden labels"| node_golden_manager
node_app_controller -->|"summarises runs"| node_run_manager
node_app_controller -->|"reads"| node_config
node_selections -->|"uses console"| node_tui_io
node_selections -->|"uses styling"| node_theme
node_catalog_views -->|"uses console"| node_tui_io
node_catalog_views -->|"uses styling"| node_theme
node_evaluation_views -->|"uses console"| node_tui_io
node_evaluation_views -->|"uses styling"| node_theme
node_tui_io -->|"uses theme"| node_theme
node_selections -->|"raises return"| node_error_handling
node_ai_manager -->|"uses client from"| node_provider
node_ai_manager -->|"calls model"| node_llm_service
node_ai_manager -->|"writes outputs"| node_db_calls
node_ai_manager -->|"reads defaults"| node_config
node_provider -->|"connects to"| node_llm_service
node_provider -->|"reads endpoints"| node_config
node_batch_manager -->|"calls pairs"| node_ai_manager
node_prompt_manager -->|"reads/writes"| node_db_calls
node_concept_manager -->|"reads concepts"| node_db_calls
node_document_manager -->|"reads documents"| node_db_calls
node_golden_manager -->|"reads labels"| node_db_calls
node_run_manager -->|"calculates via"| node_f1_calculator
node_run_manager -->|"reads runs"| node_db_calls
node_f1_calculator -->|"uses encoding"| node_encoding
node_encoding -->|"reads outputs"| node_db_calls
node_db_calls -->|"queries"| node_postgres_db
node_db_calls -->|"reads URL"| node_config

click node_app_controller "https://github.com/lobbytracker/lobbytracker/blob/dev/src/app.py"
click node_tui_shell "https://github.com/lobbytracker/lobbytracker/blob/dev/src/tui/tui.py"
click node_selections "https://github.com/lobbytracker/lobbytracker/blob/dev/src/tui/selections.py"
click node_catalog_views "https://github.com/lobbytracker/lobbytracker/blob/dev/src/tui/catalog_views.py"
click node_evaluation_views "https://github.com/lobbytracker/lobbytracker/blob/dev/src/tui/evaluation_views.py"
click node_tui_io "https://github.com/lobbytracker/lobbytracker/blob/dev/src/tui/tui_io.py"
click node_theme "https://github.com/lobbytracker/lobbytracker/blob/dev/src/tui/theme.py"
click node_error_handling "https://github.com/lobbytracker/lobbytracker/blob/dev/src/error_handling.py"
click node_ai_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/ai/ai.py"
click node_batch_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/ai/batch.py"
click node_provider "https://github.com/lobbytracker/lobbytracker/blob/dev/src/ai/provider.py"
click node_prompt_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/prompts/prompt_manager.py"
click node_concept_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/concepts/concept_management.py"
click node_document_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/documents/document_management.py"
click node_golden_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/goldenstandards/goldenstandard_manager.py"
click node_run_manager "https://github.com/lobbytracker/lobbytracker/blob/dev/src/evaluations/run_manager.py"
click node_f1_calculator "https://github.com/lobbytracker/lobbytracker/blob/dev/src/evaluations/f1_calculation.py"
click node_encoding "https://github.com/lobbytracker/lobbytracker/blob/dev/src/evaluations/encoding.py"
click node_db_calls "https://github.com/lobbytracker/lobbytracker/blob/dev/src/db/db_calls.py"
click node_postgres_db "https://github.com/lobbytracker/lobbytracker/blob/dev/src/db/schema.py"
click node_config "https://github.com/lobbytracker/lobbytracker/blob/dev/src/config.py"

classDef toneNeutral fill:#f8fafc,stroke:#334155,stroke-width:1.5px,color:#0f172a
classDef toneBlue fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#172554
classDef toneAmber fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#78350f
classDef toneMint fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d
classDef toneRose fill:#ffe4e6,stroke:#e11d48,stroke-width:1.5px,color:#881337
classDef toneIndigo fill:#e0e7ff,stroke:#4f46e5,stroke-width:1.5px,color:#312e81
classDef toneTeal fill:#ccfbf1,stroke:#0f766e,stroke-width:1.5px,color:#134e4a
class node_app_controller,node_tui_shell,node_selections,node_catalog_views,node_evaluation_views,node_tui_io,node_theme,node_error_handling toneBlue
class node_ai_manager,node_batch_manager,node_provider toneAmber
class node_prompt_manager,node_concept_manager,node_document_manager,node_golden_manager toneMint
class node_run_manager,node_f1_calculator,node_encoding toneRose
class node_db_calls,node_postgres_db,node_config,node_researcher,node_llm_service toneIndigo
```