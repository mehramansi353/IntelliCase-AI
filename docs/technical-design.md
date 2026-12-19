# IntelliCase AI – Technical Design Decisions

## 1. Purpose

This document captures the key architectural and technical
decisions made during the development of IntelliCase AI,
including their rationale, benefits and trade-offs.

The primary design objectives are:

- Maintainability
- Extensibility
- Reliability
- Separation of concerns
- Appropriate technology selection
- Structured AI output
- Operational visibility
- Reproducibility

---

## 2. Architecture Decision Records

### ADR-001: Modular Layered Architecture

**Decision**

Organize the application into dedicated packages for
configuration, document loading, models, prompts,
services, workflows, utilities and presentation.

**Rationale**

Separating responsibilities reduces coupling and allows
individual components to be developed, tested and
maintained independently.

**Benefits**

- Improved maintainability.
- Reusable business services.
- Independent component testing.
- Easier future enhancements.

**Trade-off**

Requires more initial project organization than a
single-script implementation.

---

### ADR-002: LangChain for LLM Integration

**Decision**

Use LangChain to integrate with OpenAI and Google Gemini.

**Rationale**

LangChain provides common abstractions for chat models,
prompt templates and structured output generation.

**Benefits**

- Consistent LLM interaction.
- Reusable prompt templates.
- Structured output integration.
- Reduced provider-specific application logic.

**Trade-off**

Introduces framework dependencies and potential
compatibility changes between library versions.

---

### ADR-003: Multi-Provider LLM Factory

**Decision**

Implement a centralized LLMFactory supporting OpenAI
and Google Gemini.

**Rationale**

Business services should not directly manage
provider-specific client creation and configuration.

**Benefits**

- Centralized model configuration.
- Provider selection at runtime.
- Reduced duplication.
- Easier addition of future LLM providers.

**Trade-off**

Different providers may exhibit different response
formats, latency and reliability characteristics.

The current implementation supports provider selection,
not automatic provider failover.

---

### ADR-004: Pydantic for Structured Output

**Decision**

Use Pydantic models to define and validate AI-generated
structured responses.

**Rationale**

Unstructured LLM responses are difficult to integrate
reliably into downstream application workflows.

**Benefits**

- Explicit data contracts.
- Type validation.
- Standardized complaint categories and statuses.
- JSON serialization.
- Improved downstream data consistency.

**Trade-off**

Responses that do not satisfy the schema may result
in validation or processing failures.

Schema validation ensures structural correctness,
not factual correctness.

---

### ADR-005: Independent AI Services

**Decision**

Implement three dedicated AI services:

1. Structured Extraction Service
2. Customer Email Service
3. Case Summary Service

**Rationale**

Each AI task has a distinct business responsibility
and output contract.

Combining all tasks into a single prompt would increase
coupling and make individual task failures harder
to isolate.

**Benefits**

- Focused prompt design.
- Independent testing.
- Task-level execution tracking.
- Partial success handling.
- Support for concurrent downstream execution.

**Trade-off**

Multiple LLM calls may increase API usage and cost.

---

### ADR-006: Extraction-First Workflow

**Decision**

Complete structured information extraction before
executing customer email and management summary tasks.

**Rationale**

Both downstream tasks depend on validated complaint
information.

The original document is also supplied to downstream
services to preserve relevant source context.

**Benefits**

- Consistent structured input.
- Reduced dependency ambiguity.
- Complaint-aware conditional processing.
- Improved traceability.

**Trade-off**

Extraction is a mandatory prerequisite and a critical
dependency within the processing workflow.

---

### ADR-007: ThreadPoolExecutor for Parallel Execution

**Decision**

Use Python ThreadPoolExecutor to execute independent
downstream AI tasks concurrently.

**Rationale**

LLM requests are primarily network I/O operations.
Customer email generation and management summary
generation do not depend on each other's results.

**Benefits**

- Reduced cumulative waiting time.
- Configurable execution mode.
- Lightweight concurrency implementation.
- No additional orchestration framework required.

**Trade-off**

Concurrent API calls may increase instantaneous
provider load and introduce rate-limit challenges.

The application limits downstream concurrency to
two worker threads per complaint.

---

### ADR-008: Sequential Document-Level Batch Processing

**Decision**

Process documents sequentially within each batch.

**Rationale**

Uncontrolled document-level concurrency could increase
external API pressure, resource consumption and
troubleshooting complexity.

**Benefits**

- Controlled concurrency.
- Predictable batch execution.
- Simplified failure tracking.
- Easier troubleshooting.

**Trade-off**

Overall batch throughput may be lower than a
fully concurrent processing architecture.

---

### ADR-009: File-Level and Task-Level Fault Isolation

**Decision**

Record document ingestion failures and individual
AI task failures without unnecessarily terminating
the complete batch.

**Rationale**

A single failed document or downstream task should
not invalidate successfully processed information.

**Benefits**

- Improved batch resilience.
- Preservation of successful outputs.
- Explicit processing status.
- Improved operational visibility.

**Trade-off**

Requires additional result models, error handling
and status aggregation logic.

Provider initialization and unexpected application-level
failures may still prevent batch execution.

---

### ADR-010: Streamlit for Presentation

**Decision**

Use Streamlit to provide an interactive application
dashboard.

**Rationale**

Streamlit enables rapid development of Python-based
AI applications without requiring a separate frontend
framework or REST API layer.

**Benefits**

- Rapid user interface development.
- Interactive document selection.
- Integrated analytics.
- Downloadable deliverables.
- Reduced frontend development complexity.

**Trade-off**

Provides less frontend architectural flexibility than
a dedicated Angular or React application.

Production-scale authentication, session management
and deployment require additional engineering.

---

### ADR-011: File-Based Output Generation

**Decision**

Generate structured JSON, customer email text files,
management summary text files and a consolidated CSV.

**Rationale**

The capstone requirements focus on portable,
inspectable processing deliverables.

**Benefits**

- Simple output inspection.
- Easy sharing and downloading.
- No database infrastructure required.
- Direct alignment with assessment requirements.

**Trade-off**

File-based storage does not provide advanced
querying, historical case management or persistent
transactional state.

---

### ADR-012: Temporary Dashboard Workspaces

**Decision**

Use temporary directories for dashboard-based document
processing and output generation.

**Rationale**

Uploaded documents and generated outputs should be
isolated from the original sample dataset and CLI
output directories.

**Benefits**

- Temporary workspace isolation.
- Reduced persistent file accumulation.
- Automatic cleanup during normal execution.
- Independent dashboard processing runs.

**Trade-off**

Dashboard results are not permanently stored and
should be downloaded before session data is lost.

---

### ADR-013: Environment-Based Configuration

**Decision**

Externalize API credentials, model names, execution
settings and directory configuration.

**Rationale**

Application configuration should remain independent
of business logic and source code.

**Benefits**

- Flexible provider selection.
- Configurable runtime behavior.
- Reduced risk of hardcoded credentials.
- Reusable environment configuration template.

**Trade-off**

Correct application execution depends on valid
environment configuration and API credentials.

---

### ADR-014: No RAG in the Current Scope

**Decision**

Do not introduce Retrieval-Augmented Generation
or a vector database in the current implementation.

**Rationale**

The required information is contained directly within
the customer documents being processed.

The application does not currently require retrieval
from an external organizational knowledge base.

**Benefits**

- Reduced architectural complexity.
- No embedding or vector database infrastructure.
- Direct document-based processing.

**Trade-off**

Generated recommendations are not grounded in a
retrieved organizational policy knowledge base.

RAG may be introduced when policy-based responses
or historical case retrieval become requirements.

---

### ADR-015: Native Python Workflow Instead of LangGraph

**Decision**

Implement workflow orchestration using native Python
and ThreadPoolExecutor.

**Rationale**

The current workflow has a predictable dependency
structure and limited conditional routing.

An additional graph-based orchestration framework
is not necessary for the current requirements.

**Benefits**

- Simpler implementation.
- Reduced framework complexity.
- Explicit control over execution.
- Easier unit testing.

**Trade-off**

More complex future workflows may require additional
custom orchestration logic.

LangGraph may be considered for dynamic routing,
persistent workflow state and human approval stages.

---

### ADR-016: Automated Testing and Manual UI Validation

**Decision**

Use pytest for automated application testing and
pytest-cov for statement coverage measurement.

Validate interactive dashboard behavior primarily
through manual functional testing.

**Rationale**

Core business logic, workflow orchestration and
failure-handling behavior should be independently
verifiable.

**Observed Results**

- 146 automated tests passed.
- 100% test pass rate.
- 98.61% measured backend statement coverage.
- 79.12% measured combined statement coverage.

Application entry points are excluded from these
coverage measurements.

**Trade-off**

Interactive Streamlit rendering and session-state
behavior have limited automated test coverage.

Live LLM behavior requires separate integration
testing because mocked tests do not validate
external provider reliability.

---

## 3. Non-Functional Characteristics

| Characteristic | Implementation |
|---|---|
| Maintainability | Modular layered architecture |
| Extensibility | Provider abstraction and independent services |
| Reliability | File-level and task-level failure handling |
| Performance | Concurrent downstream AI execution |
| Observability | Logging, processing times and task statuses |
| Data Consistency | Pydantic schemas and standardized enums |
| Portability | Python application and file-based deliverables |
| Reproducibility | Dependency files and environment template |
| Security | Environment-based credentials and defensive prompts |
| Testability | Independent components and automated tests |

---

## 4. Known Limitations

| Limitation | Impact | Potential Mitigation |
|---|---|---|
| External LLM dependency | Network or provider failures | Retry policies and provider failover |
| Gemini communication failures | Intermittent processing failures | Provider diagnostics and resilience improvements |
| Variable inference latency | Unpredictable processing duration | Monitoring and asynchronous job execution |
| LLM factual inaccuracies | Potential incorrect generated content | Human review and factual validation |
| No OCR | Scanned PDFs may not be processed | OCR integration |
| No policy knowledge base | Recommendations may lack policy context | RAG integration |
| No persistent database | No historical case repository | Database-backed storage |
| No application authentication | Unsuitable for unrestricted production access | Identity and access management |
| External document transmission | Customer data privacy concerns | PII redaction and approved provider controls |
| Limited automated UI coverage | Potential presentation-layer regressions | Automated Streamlit testing |
| Dynamic selection edge cases | Potential selection-state inconsistency | Stable document identifiers and additional testing |
| Large document processing | Context-window and cost constraints | Document size controls and chunking |

---

## 5. Production Readiness Considerations

IntelliCase AI is an academic capstone prototype.

Before production deployment, the application would
require additional engineering and governance controls,
including:

- Authentication and authorization.
- Customer data privacy assessment.
- Secrets management.
- Human approval of generated customer responses.
- Persistent case management.
- Provider failover and rate-limit management.
- LLM usage and cost monitoring.
- Centralized application monitoring.
- Prompt injection security assessment.
- Automated UI and load testing.
- Deployment automation and infrastructure controls.

---

## 6. Conclusion

The architecture of IntelliCase AI prioritizes
appropriate technology selection, maintainability,
structured AI integration and controlled workflow
execution.

The design intentionally avoids unnecessary
frameworks and infrastructure while maintaining
clear extension points for future requirements.

The project demonstrates the application of
established software engineering principles to
Generative AI application development.