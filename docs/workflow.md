# IntelliCase AI – Workflow Design

## 1. Workflow Overview

IntelliCase AI implements a deterministic, multi-stage
Generative AI workflow for customer complaint processing.

The workflow consists of three independent AI capabilities:

1. Structured Information Extraction
2. Customer Email Generation
3. Management Case Summary Generation

Structured extraction is a prerequisite for both downstream
AI tasks. Customer email generation and management summary
generation are independent of each other.

The application supports sequential and parallel execution.

---

## 2. End-to-End Processing Workflow

```mermaid
flowchart TD

    START([Start]) --> CONFIG["Select Provider and Execution Mode"]
    CONFIG --> INPUT["Select Input Documents"]
    INPUT --> INGEST["Document Ingestion"]

    INGEST --> VALID{"Valid Document?"}

    VALID -- No --> FAILURE["Record Ingestion Failure"]
    VALID -- Yes --> EXTRACT["Structured Information Extraction"]

    EXTRACT --> CHECK{"Extraction Successful?"}

    CHECK -- No --> FAILED["Mark Case Failed"]
    CHECK -- Yes --> MODE{"Execution Mode"}

    MODE -- Sequential --> SEQ["Sequential AI Execution"]
    MODE -- Parallel --> PAR["Parallel AI Execution"]

    SEQ --> CONSOLIDATE["Consolidate Case Results"]
    PAR --> CONSOLIDATE

    CONSOLIDATE --> STATUS["Determine Processing Status"]

    STATUS --> BATCH["Aggregate Batch Results"]
    FAILED --> BATCH
    FAILURE --> BATCH

    BATCH --> MORE{"More Documents?"}

    MORE -- Yes --> VALID
    MORE -- No --> OUTPUT["Generate Available Outputs and CSV Report"]

    OUTPUT --> DELIVERY["CLI Results or Dashboard Downloads"]
    DELIVERY --> END([End])

    classDef startend fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef process fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef failure fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D
    classDef result fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95

    class START,END startend
    class CONFIG,INPUT,INGEST,EXTRACT,SEQ,PAR process
    class VALID,CHECK,MODE,MORE decision
    class FAILURE,FAILED failure
    class CONSOLIDATE,STATUS,BATCH,OUTPUT,DELIVERY result
```

The ingestion service loads and validates the input files
before the case processing workflow executes. The diagram
represents the logical lifecycle of each document rather
than the exact internal call sequence.

---

## 3. Sequential Execution

In sequential mode, applicable AI tasks execute one after
another.

```mermaid
sequenceDiagram
    autonumber

    participant W as Case Workflow
    participant E as Extraction Service
    participant C as Email Service
    participant S as Summary Service
    participant L as Selected LLM

    W->>E: Extract structured information
    E->>L: Extraction prompt and document
    L-->>E: Structured response
    E-->>W: Validated ComplaintData

    alt Customer complaint
        W->>C: Document and ComplaintData
        C->>L: Customer email prompt
        L-->>C: Generated email
        C-->>W: Email result
    else Non-complaint inquiry
        Note over W,C: Email generation skipped
    end

    W->>S: Document and ComplaintData
    S->>L: Management summary prompt
    L-->>S: Generated summary
    S-->>W: Summary result

    Note over W: Consolidate task results
```

### Characteristics

- Predictable execution order.
- Simplified troubleshooting.
- Independent task-level execution tracking.
- Suitable for environments requiring controlled API usage.
- Higher cumulative waiting time for independent AI tasks.

---

## 4. Parallel Execution

In parallel mode, customer email generation and management
summary generation execute concurrently after successful
structured extraction.

```mermaid
sequenceDiagram
    autonumber

    participant W as Case Workflow
    participant E as Extraction Service
    participant T as ThreadPoolExecutor
    participant C as Email Service
    participant S as Summary Service
    participant L as Selected LLM

    W->>E: Extract structured information
    E->>L: Extraction prompt and document
    L-->>E: Structured response
    E-->>W: Validated ComplaintData

    alt Customer complaint

        W->>T: Submit independent downstream tasks

        par Customer Email Generation
            T->>C: Document and ComplaintData
            C->>L: Customer email prompt
            L-->>C: Generated email
            C-->>T: Email result

        and Management Summary Generation
            T->>S: Document and ComplaintData
            S->>L: Management summary prompt
            L-->>S: Generated summary
            S-->>T: Summary result
        end

        T-->>W: Collect both task results

    else Non-complaint inquiry

        Note over W,C: Email generation skipped
        W->>S: Generate management summary
        S->>L: Management summary prompt
        L-->>S: Generated summary
        S-->>W: Summary result

    end

    Note over W: Consolidate task results
```

### Characteristics

- Uses Python ThreadPoolExecutor.
- Maximum of two downstream worker threads per complaint.
- Reduces cumulative waiting time for independent AI calls.
- Preserves the extraction-first dependency.
- Processes documents sequentially at the batch level.

---

## 5. Failure Handling and Fault Isolation

IntelliCase AI isolates failures at both document and
individual AI task levels.

```mermaid
flowchart TD

    A["Document Processing"] --> B{"Ingestion Successful?"}

    B -- No --> F1["Failed: Ingestion Error"]
    B -- Yes --> C{"Extraction Successful?"}

    C -- No --> F2["Failed: Extraction Error"]
    F2 --> SKIP["Skip Both Downstream Tasks"]

    C -- Yes --> D["Execute Applicable Downstream Tasks"]

    D --> E{"Any Downstream Task Failed?"}

    E -- No --> SUCCESS["Completed"]
    E -- Yes --> PARTIAL["Partial Success"]

    PARTIAL --> PRESERVE["Preserve Successful Outputs"]

    F1 --> NEXT["Continue Processing Remaining Documents"]
    SKIP --> NEXT
    SUCCESS --> NEXT
    PRESERVE --> NEXT

    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef failure fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D
    classDef warning fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef process fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A

    class SUCCESS success
    class F1,F2 failure
    class PARTIAL,PRESERVE warning
    class A,B,C,D,E,SKIP,NEXT process
```

### Failure Handling Scenarios

| Scenario | Processing Status | Application Behavior |
|---|---|---|
| Invalid document | Failed | Record ingestion failure |
| Empty document | Failed | Record empty document error |
| Corrupted document | Failed | Record document read error |
| Extraction failure | Failed | Skip downstream AI tasks |
| Email generation failure | Partial Success | Preserve extraction and successful summary |
| Summary generation failure | Partial Success | Preserve extraction and successful email |
| Both downstream tasks fail | Partial Success | Preserve structured extraction |
| Non-complaint inquiry | Completed if applicable tasks succeed | Intentionally skip email generation |
| All applicable tasks succeed | Completed | Generate all applicable outputs |

---

## 6. Task Execution Status

Each AI task records its individual execution status.

| Status | Description |
|---|---|
| Success | Task completed successfully |
| Failed | Task encountered an execution error |
| Skipped | Task intentionally not executed |

Task execution results also capture processing duration
and error information where applicable.

Business case status and application processing status
are maintained separately.

For example, an escalated customer complaint can have
a Completed application processing status.

---

## 7. Workflow Design Rationale

The workflow is implemented using native Python
orchestration rather than an additional agent framework.

This decision is based on:

- Predictable task dependencies.
- Clearly defined processing stages.
- Limited conditional routing.
- Independent downstream AI operations.
- Maintainability and reduced framework complexity.

ThreadPoolExecutor provides concurrency for the independent
downstream tasks.

LangGraph may be considered in future versions if the
application requires complex routing, human approval,
persistent workflow state or agent-based interactions.

---

## 8. Performance Observations

The complete ten-document sample dataset was processed
using both execution modes with OpenAI.

| Execution Mode | Observed Duration |
|---|---:|
| Sequential | 74.19 seconds |
| Parallel | 55.45 seconds |
| Time Saved | 18.74 seconds |
| Observed Time Reduction | 25.26% |

These results represent individual observed executions
rather than a controlled performance benchmark.

Actual execution time depends on document complexity,
network conditions and external LLM response times.

---

## 9. Workflow Validation

The workflow has been validated through automated tests
and live LLM integration testing.

Validation includes:

- Sequential execution.
- Parallel execution.
- Concurrent downstream task execution.
- Non-complaint inquiry handling.
- Structured extraction failure.
- Individual downstream task failure.
- Multiple downstream task failures.
- Preservation of successful outputs.
- Batch-level failure aggregation.

The final application regression suite completed with
146 passing automated tests.

Intermittent Gemini communication failures remain a
known external integration limitation.