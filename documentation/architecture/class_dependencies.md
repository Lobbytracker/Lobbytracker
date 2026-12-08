```mermaid
---
title: Lobbytracker class dependencies
---
flowchart TB
    subgraph Bootstrap["Composition root"]
        Index["index.py"]
    end

    subgraph Application["Application"]
        App
    end

    subgraph UI["Terminal interface"]
        Tui
        TuiSelections
        TuiCatalogViews
        TuiEvaluationViews
        TuiComponent
        TuiIO
        TuiIOProtocol
    end

    subgraph Managers["Data managers"]
        DocumentManager
        ConceptManager
        GoldenStandardManager
        PromptManager
        RunManager
    end

    subgraph AI["AI"]
        BatchManager
        LlmManager
        AIProvider
        ConceptResult
    end

    subgraph Evaluation["Evaluation"]
        F1Calculator
        DataEncoding
    end

    subgraph Persistence["Persistence"]
        db_calls["db.db_calls"]
        DB[("PostgreSQL")]
    end

    Aitta["Aitta / LiteLLM"]

    Index --> App
    Index --> Tui
    Index --> DocumentManager
    Index --> ConceptManager
    Index --> GoldenStandardManager
    Index --> PromptManager
    Index --> RunManager

    App --> Tui
    App --> DocumentManager
    App --> ConceptManager
    App --> GoldenStandardManager
    App --> PromptManager
    App --> RunManager
    App --> BatchManager
    App --> LlmManager
    App --> AIProvider

    Tui -->|inherits| TuiSelections
    Tui -->|inherits| TuiCatalogViews
    Tui -->|inherits| TuiEvaluationViews
    TuiSelections -->|inherits| TuiComponent
    TuiCatalogViews -->|inherits| TuiComponent
    TuiEvaluationViews -->|inherits| TuiComponent
    Tui -->|default I/O| TuiIO
    TuiComponent -.->|I/O contract| TuiIOProtocol

    DocumentManager --> db_calls
    ConceptManager --> db_calls
    GoldenStandardManager --> db_calls
    PromptManager --> db_calls
    RunManager --> db_calls
    RunManager --> F1Calculator
    F1Calculator --> DataEncoding
    DataEncoding --> db_calls

    BatchManager --> LlmManager
    LlmManager --> AIProvider
    LlmManager --> ConceptResult
    LlmManager --> db_calls
    LlmManager --> TuiIO
    BatchManager -.->|print_output callback| Tui
    AIProvider --> Aitta
    db_calls --> DB
```
