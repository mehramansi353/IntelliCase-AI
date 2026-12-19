# IntelliCase AI – System Architecture

## 1. Architecture Overview

IntelliCase AI follows a modular layered architecture
with clearly separated responsibilities for presentation,
workflow orchestration, document processing, AI services,
data validation and output generation.

## 2. Component Architecture

```mermaid
flowchart TB

    subgraph INPUT["Input Sources"]
        DATA["Sample Dataset"]
        UPLOAD["Uploaded Documents"]
        LOCAL["Local Input Directory"]
    end

    subgraph PRESENTATION["Presentation Layer"]
        UI["Streamlit Dashboard"]
        CLI["Command Line Interface"]
    end

    subgraph WORKFLOW["Workflow Orchestration Layer"]
        BATCH["Batch Processing Workflow"]
        CASE["Case Processing Workflow"]
    end

    subgraph INGESTION["Document Processing Layer"]
        ING["Document Ingestion Service"]
        LOADER["Document Loader"]
        FORMATS["TXT / PDF / DOCX"]
    end

    subgraph AI["Generative AI Service Layer"]
        EXT["Structured Extraction Service"]
        EMAIL["Customer Email Service"]
        SUMMARY["Case Summary Service"]
        PROMPTS["Dedicated Prompt Templates"]
        FACTORY["LLM Factory"]
    end

    subgraph VALIDATION["Data Validation Layer"]
        MODELS["Pydantic Models"]
        ENUMS["Standardized Enums"]
    end

    subgraph PROVIDERS["External LLM Providers"]
        OPENAI["OpenAI GPT-4.1 Mini"]
        GEMINI["Gemini 3.1 Flash-Lite"]
    end

    subgraph REPORTING["Output and Reporting Layer"]
        OUTPUT["Output Generation Service"]
        REPORT["Report Generation Service"]
        JSON["Structured JSON"]
        MAIL["Customer Email Drafts"]
        SUM["Management Summaries"]
        CSV["Consolidated CSV"]
    end

    subgraph SHARED["Cross-Cutting Components"]
        CONFIG["Application Configuration"]
        LOG["Centralized Logging"]
        ERR["Custom Exceptions"]
    end

    subgraph DELIVERY["Result Delivery"]
        FILES["Local Output Directory"]
        ANALYTICS["Business Analytics"]
        EXPLORER["Case Explorer"]
        DOWNLOAD["CSV and ZIP Downloads"]
    end

    DATA --> UI
    UPLOAD --> UI
    LOCAL --> CLI

    UI --> BATCH
    CLI --> BATCH

    BATCH --> ING
    ING --> LOADER
    LOADER --> FORMATS

    BATCH --> CASE

    CASE --> EXT
    CASE --> EMAIL
    CASE --> SUMMARY

    EXT --> PROMPTS
    EMAIL --> PROMPTS
    SUMMARY --> PROMPTS

    EXT --> MODELS
    EMAIL --> MODELS
    SUMMARY --> MODELS

    MODELS --> ENUMS

    EXT --> FACTORY
    EMAIL --> FACTORY
    SUMMARY --> FACTORY

    FACTORY --> OPENAI
    FACTORY --> GEMINI

    BATCH -->|Batch Processing Result| OUTPUT
    OUTPUT --> REPORT

    OUTPUT --> JSON
    OUTPUT --> MAIL
    OUTPUT --> SUM
    REPORT --> CSV

    OUTPUT --> FILES
    OUTPUT --> DOWNLOAD

    BATCH --> ANALYTICS
    BATCH --> EXPLORER

    CONFIG -.-> FACTORY
    CONFIG -.-> BATCH
    CONFIG -.-> OUTPUT

    LOG -.-> WORKFLOW
    LOG -.-> AI
    ERR -.-> INGESTION
    ERR -.-> AI

    classDef input fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E
    classDef presentation fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    classDef workflow fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef ingestion fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef ai fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef validation fill:#FCE7F3,stroke:#DB2777,color:#831843
    classDef provider fill:#F3E8FF,stroke:#9333EA,color:#581C87
    classDef reporting fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef shared fill:#F1F5F9,stroke:#64748B,color:#334155
    classDef delivery fill:#FFEDD5,stroke:#EA580C,color:#7C2D12

    class DATA,UPLOAD,LOCAL input
    class UI,CLI presentation
    class BATCH,CASE workflow
    class ING,LOADER,FORMATS ingestion
    class EXT,EMAIL,SUMMARY,PROMPTS,FACTORY ai
    class MODELS,ENUMS validation
    class OPENAI,GEMINI provider
    class OUTPUT,REPORT,JSON,MAIL,SUM,CSV reporting
    class CONFIG,LOG,ERR shared
    class FILES,ANALYTICS,EXPLORER,DOWNLOAD delivery
```

## 3. Architectural Responsibilities

| Layer | Responsibility |
|---|---|
| Input Sources | Supply customer documents |
| Presentation | User interaction and execution configuration |
| Workflow Orchestration | Coordinate batch and case processing |
| Document Processing | Validate files and extract document text |
| Generative AI Services | Execute independent AI capabilities |
| Data Validation | Enforce structured response schemas |
| External Providers | Perform LLM inference |
| Output and Reporting | Generate application deliverables |
| Cross-Cutting Components | Configuration, logging and error handling |
| Result Delivery | Display and distribute processing results |

## 4. Architecture Characteristics

- Modular and maintainable components.
- Separation of concerns.
- Provider-independent AI service design.
- Configuration-driven execution.
- Structured response validation.
- Independent downstream AI tasks.
- File-level and task-level failure isolation.
- Sequential and parallel execution support.
- Extensible document processing capabilities.

## 5. Architecture Scope

This diagram represents the logical component architecture
of IntelliCase AI rather than a physical deployment topology.

The application currently runs as a local Python application
with CLI and Streamlit interfaces and communicates with
external LLM providers through their APIs.

Persistent databases, distributed deployment, authentication
and enterprise infrastructure are outside the current scope.