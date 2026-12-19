# IntelliCase AI

### AI-Powered Customer Complaint & Case Processing System

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)
![LangChain](https://img.shields.io/badge/Framework-LangChain-green)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![Tests](https://img.shields.io/badge/Tests-146%20Passed-brightgreen)
![Backend Coverage](https://img.shields.io/badge/Backend%20Coverage-98.61%25-brightgreen)
![Combined Coverage](https://img.shields.io/badge/Combined%20Coverage-79.12%25-green)

> Transforming unstructured customer complaints into structured,
> actionable business intelligence using Generative AI.

**IIT Patna – Generative AI Development Program | Final Capstone Project**

---

## 🎥 Project Demonstration and Presentation

Explore the complete IntelliCase AI capstone demonstration
and supporting project presentation.

| Deliverable | Access |
|---|---|
| 🎬 Application Demonstration Video | [Watch Demo](https://drive.google.com/file/d/1geL3t1i9wJmHQtC7lzhkObYXTXvVkfuI/view?usp=sharing) |
| 📊 Capstone Presentation | [View Presentation](https://docs.google.com/presentation/d/1XLjAVVSmGLxbJvdpmVqx8dbeg-CVUIFV/edit?usp=sharing&ouid=116079780674648013423&rtpof=true&sd=true) |
| 📁 Complete Submission Package | [View Files](https://drive.google.com/drive/folders/1CwZP8YP0-NFVss-oAxmYRb6BTRmFqNUS?usp=sharing) |

---

## 🚀 Quick Start – Run IntelliCase AI

> **For Evaluators:** Follow the steps below to launch the
> interactive IntelliCase AI application locally.
> No external database or cloud deployment is required.

### Prerequisites

- Python 3.12
- Git
- A valid OpenAI or Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/mehramansi353/IntelliCase-AI.git
cd IntelliCase-AI
```

### 2. Create and Activate a Virtual Environment

```powershell
python -m venv myenv
.\myenv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
python -m venv myenv
source myenv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

```bash
python -m pip install -r requirements-lock.txt
```

### 4. Configure API Credentials

Create a local `.env` file using the provided `.env.example`.

# For OpenAI (recommended)
OPENAI_API_KEY=your_openai_api_key

# For Google Gemini (alternative)
GOOGLE_API_KEY=your_google_api_key

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Open `.env` and configure the API key for your preferred
LLM provider.

OpenAI is the default and recommended provider for evaluation.

### 5. Launch the Interactive Dashboard

```bash
streamlit run app.py
```

The application will normally open automatically in your browser at:

**http://localhost:8501**

### 6. Evaluate the Application

For the recommended demonstration:

1. Select **OpenAI** as the LLM provider.
2. Select **Parallel** as the execution mode.
3. Choose **Sample Dataset** as the document source.
4. Enable **Select all documents**.
5. Click **Process Customer Cases**.
6. Explore the processing results and business analytics.
7. Review individual cases using the Case Explorer.
8. Download the consolidated CSV report and ZIP package.

### Expected Sample Dataset Results

Based on a successful reference execution:

| Metric | Expected Result |
|---|---:|
| Input Documents | 10 |
| Completed Cases | 10 |
| Customer Complaints | 9 |
| General Inquiries | 1 |
| Structured JSON Files | 10 |
| Customer Email Drafts | 9 |
| Management Summaries | 10 |
| Consolidated CSV Reports | 1 |
| Total Generated Files | 30 |

Actual processing times and AI-generated wording may vary
depending on the selected LLM provider and API availability.

### Application Preview

![IntelliCase AI Dashboard](docs/screenshots/01-dashboard-home.png)

![IntelliCase AI Processing Results](docs/screenshots/03-processing-results.png)

### Alternative – Command Line Execution

```bash
python main.py --provider openai --mode parallel
```

Generated results will be available in the `output/` directory.

### Evaluation Without API Credentials

If API credentials are unavailable, evaluators can still review
the actual results from a previously completed execution:

- [Sample Input Documents](data/)
- [Generated Sample Outputs](docs/sample-outputs/)
- [Consolidated CSV Report](docs/sample-outputs/final_report.csv)
- [Application Screenshots](docs/screenshots/)
- [System Architecture](docs/architecture.md)
- [Workflow Design](docs/workflow.md)
- [Technical Design Decisions](docs/technical-design.md)

### Run Automated Tests

```bash
python -m pytest tests/ -v
```

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Proposed Solution](#proposed-solution)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [AI Processing Workflow](#ai-processing-workflow)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Sample Dataset](#sample-dataset)
- [Generated Outputs](#generated-outputs)
- [Application Dashboard](#application-dashboard)
- [Testing and Quality Assurance](#testing-and-quality-assurance)
- [Performance Observations](#performance-observations)
- [Technical Design Decisions](#technical-design-decisions)
- [Security Considerations](#security-considerations)
- [Known Limitations](#known-limitations)
- [Future Enhancements](#future-enhancements)
- [Author](#author)

---

## Project Overview

IntelliCase AI is a Generative AI-powered customer complaint
and case processing application designed to automate the
analysis of unstructured customer documents.

The application leverages Large Language Models (LLMs),
structured output validation, configurable workflow
orchestration and interactive business analytics to convert
customer communications into meaningful and actionable
information.

It supports multiple document formats, multiple LLM providers,
sequential and parallel AI execution, batch processing,
fault isolation and consolidated reporting.

The application provides both a Command Line Interface (CLI)
and an interactive Streamlit dashboard.

---

## Problem Statement

Organizations receive customer complaints and service
requests through various document formats.

Manually processing these documents introduces several
operational challenges:

- Time-consuming document review.
- Inconsistent extraction of customer information.
- Manual classification of complaints.
- Delays in identifying escalation requirements.
- Repetitive customer response preparation.
- Inconsistent management reporting.
- Limited visibility into complaint trends.
- Difficulty processing multiple documents efficiently.

IntelliCase AI addresses these challenges through an
automated, AI-assisted case processing workflow.

---

## Proposed Solution

IntelliCase AI processes customer documents through three
independent AI capabilities:

### 1. Structured Information Extraction

Extracts and validates customer and complaint information
using LLM-generated structured output and Pydantic schemas.

### 2. Customer Email Generation

Generates professional, context-aware customer response
drafts based on documented complaint details, actions taken
and current case status.

### 3. Management Case Summary

Generates concise internal management summaries containing
key issues, actions taken, current status and recommended
next actions.

The generated information is consolidated into downloadable
reports and visualized through an interactive dashboard.

Customer emails are generated as drafts only and are not
automatically sent.

---

## Key Features

### Document Processing

- Supports TXT, PDF and DOCX documents.
- Local directory-based batch processing.
- External document uploads through Streamlit.
- Selective document processing.
- File format validation.
- Corrupted and empty document handling.
- File-level failure isolation.

### Generative AI Capabilities

- Structured complaint information extraction.
- Pydantic-based response validation.
- Complaint and non-complaint classification.
- Professional customer response generation.
- Internal management summary generation.
- Escalation requirement identification.
- Supporting document availability identification.
- Recommended next action generation.

### Workflow Orchestration

- Sequential execution.
- Parallel execution using ThreadPoolExecutor.
- Independent AI processing services.
- Task-level execution tracking.
- Partial success handling.
- Processing time measurement.
- Batch-level reporting.

### Multi-Provider LLM Integration

- OpenAI GPT-4.1 Mini.
- Google Gemini 3.1 Flash-Lite.
- Centralized LLM Factory.
- Environment-based model configuration.
- Configurable timeout and retry settings.

### Interactive Dashboard

- Business and operational metrics.
- Complaint category distribution.
- Case status distribution.
- Escalation analytics.
- Document processing time visualization.
- Individual Case Explorer.
- Structured JSON inspection.
- Customer email and management summary preview.
- CSV and ZIP downloads.

### Engineering Quality

- Modular layered architecture.
- Centralized configuration.
- Custom exception hierarchy.
- Application logging.
- Environment-based credential management.
- Automated unit and workflow testing.
- HTML code coverage reporting.

---

## System Architecture

IntelliCase AI follows a modular layered architecture
that separates presentation, workflow orchestration,
business services, document processing, data validation
and external LLM integration.

```mermaid
flowchart TD
    A[Customer Documents] --> B[Document Ingestion Layer]

    UI[Streamlit Dashboard] --> W[Batch Processing Workflow]
    CLI[Command Line Interface] --> W

    W --> B
    B --> C[Case Processing Workflow]

    C --> D[Structured Extraction Service]
    D --> E[Pydantic Complaint Data]

    E --> F[Customer Email Service]
    E --> G[Case Summary Service]

    D --> H[LLM Factory]
    F --> H
    G --> H

    H --> I[OpenAI]
    H --> J[Google Gemini]

    E --> K[Output Generation Service]
    F --> K
    G --> K

    K --> L[JSON Outputs]
    K --> M[Customer Email Drafts]
    K --> N[Management Summaries]
    K --> O[Consolidated CSV Report]

    O --> P[Business Analytics and Downloads]
```
For the detailed layered component architecture, refer to the
[System Architecture Documentation](docs/architecture.md).

### Architectural Principles

- Separation of concerns.
- Modular and reusable services.
- Centralized LLM provider abstraction.
- Structured data validation.
- Independent AI task execution.
- Graceful failure handling.
- Configuration-driven application behavior.

---

## AI Processing Workflow

Each document is processed independently within the
batch workflow.

Structured extraction is performed first because the
downstream AI tasks depend on the extracted complaint data.

Customer email generation and management summary generation
receive both the original document content and the
structured complaint information.

For detailed execution sequence diagrams and failure-handling
mechanisms, refer to the
[Workflow Design Documentation](docs/workflow.md).

### Sequential Execution

```mermaid
flowchart TD
    A[Load Document] --> B[Structured Extraction]
    B --> C{Extraction Successful?}

    C -- No --> D[Mark Case Failed]
    C -- Yes --> E{Is Complaint?}

    E -- Yes --> F[Generate Customer Email]
    E -- No --> G[Skip Customer Email]

    F --> H[Generate Management Summary]
    G --> H

    H --> I[Consolidate Task Results]
    I --> J[Generate Outputs]
```

### Parallel Execution

```mermaid
flowchart TD
    A[Load Document] --> B[Structured Extraction]
    B --> C{Extraction Successful?}

    C -- No --> D[Mark Case Failed]
    C -- Yes --> E{Is Complaint?}

    E -- Yes --> F[Customer Email Generation]
    E -- Yes --> G[Management Summary Generation]

    E -- No --> H[Skip Customer Email]
    H --> G

    F --> I[Consolidate Task Results]
    G --> I

    I --> J[Generate Outputs]
```

In parallel mode, customer email generation and management
summary generation can execute concurrently after successful
structured extraction.

Documents within a batch are processed sequentially to
limit uncontrolled concurrency and external API load.

### Processing Status

| Status | Description |
|---|---|
| Completed | All applicable AI tasks completed successfully |
| Partial Success | Extraction succeeded, but one or more downstream tasks failed |
| Failed | Document ingestion or structured extraction failed |

A non-complaint inquiry is not considered a failed case
when customer email generation is intentionally skipped.

---

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Generative AI Framework | LangChain |
| Primary LLM | OpenAI GPT-4.1 Mini |
| Alternative LLM | Google Gemini 3.1 Flash-Lite |
| Structured Data Validation | Pydantic |
| Environment Configuration | python-dotenv |
| PDF Processing | pypdf |
| DOCX Processing | python-docx |
| Data Processing | pandas |
| User Interface | Streamlit |
| Data Visualization | Plotly |
| Sample PDF Generation | ReportLab |
| Retry Support Dependency | Tenacity |
| Concurrent Execution | ThreadPoolExecutor |
| Automated Testing | pytest |
| Code Coverage | pytest-cov |
| Logging | Python logging |
| Version Control | Git and GitHub |

---

## Project Structure

```text
IntelliCase-AI/
|
|-- .streamlit/
|-- config/
|-- dashboard/
|-- data/
|-- docs/
|-- loaders/
|-- models/
|-- prompts/
|-- scripts/
|-- services/
|-- tests/
|-- utils/
|-- workflows/
|
|-- app.py
|-- main.py
|-- check_llm_connection.py
|-- check_document_ingestion.py
|-- check_structured_extraction.py
|-- check_batch_extraction.py
|-- check_customer_email.py
|-- check_case_summary.py
|-- check_workflow.py
|-- check_gemini_models.py
|
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- requirements-lock.txt
|-- README.md
```

### Package Responsibilities

| Package | Responsibility |
|---|---|
| config | Centralized application configuration |
| dashboard | Dashboard components, analytics and downloads |
| data | Synthetic sample customer documents |
| docs | Architecture and supporting documentation |
| loaders | Multi-format document extraction |
| models | Pydantic schemas, enums and processing results |
| prompts | Dedicated AI prompt templates |
| scripts | Sample document generation utilities |
| services | Business logic, AI integration and reporting |
| tests | Automated application tests |
| utils | Logging, exceptions and common utilities |
| workflows | Case-level and batch-level orchestration |

Runtime directories such as `logs/` and `output/`
are generated locally and excluded from version control.

---

## Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Internet connectivity
- API credentials for the selected LLM provider

### Step 1: Clone the Repository

```bash
git clone https://github.com/mehramansi353/IntelliCase-AI.git
cd IntelliCase-AI
```

### Step 2: Create a Virtual Environment

```bash
python -m venv myenv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\myenv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source myenv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Alternatively, use the captured dependency versions:

```bash
python -m pip install -r requirements-lock.txt
```

The dependency lock file represents the tested Windows
Python 3.12 development environment. Compatibility with
other operating systems may require dependency adjustments.

### Step 4: Configure Environment Variables

Copy `.env.example` to `.env`.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Configure the following environment variables:

```properties
APP_NAME=IntelliCase AI
APP_VERSION=1.0.0

LLM_PROVIDER=openai

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini

GOOGLE_API_KEY=
GEMINI_MODEL=gemini-3.1-flash-lite

LLM_TEMPERATURE=0
LLM_MAX_RETRIES=3
LLM_TIMEOUT=60

ENABLE_PARALLEL_PROCESSING=true

INPUT_DIRECTORY=data
OUTPUT_DIRECTORY=output
LOG_DIRECTORY=logs
LOG_LEVEL=INFO
```

Provide a valid API key for the selected LLM provider.

Do not commit the `.env` file or expose API credentials
in screenshots, logs or source code.

### Step 5: Validate the Environment

```bash
python -m pip check
```

To validate LLM connectivity:

```bash
python check_llm_connection.py
```

The connectivity diagnostic checks the configured providers.
Valid credentials for both providers are needed to validate
both integrations successfully.

---

## Running the Application

### Option 1: Streamlit Dashboard

```bash
streamlit run app.py
```

The dashboard allows users to:

1. Select the LLM provider.
2. Select sequential or parallel execution.
3. Choose sample documents or upload external documents.
4. Select individual documents or all available documents.
5. Process customer cases.
6. Review business analytics and processing results.
7. Explore individual cases.
8. Download generated deliverables.

### Option 2: Command Line Interface

Run using the default environment configuration:

```bash
python main.py
```

Run using OpenAI in parallel mode:

```bash
python main.py --provider openai --mode parallel
```

Run using OpenAI in sequential mode:

```bash
python main.py --provider openai --mode sequential
```

Run using Google Gemini:

```bash
python main.py --provider gemini --mode parallel
```

Specify custom input and output directories:

```bash
python main.py --provider openai --mode parallel --input-dir data --output-dir output
```

View available command-line options:

```bash
python main.py --help
```

| Argument | Description |
|---|---|
| --provider | openai or gemini |
| --mode | sequential or parallel |
| --input-dir | Directory containing customer documents |
| --output-dir | Dedicated directory for generated outputs |

Use a dedicated output directory because generated files
from previous executions may be replaced.

---

## Sample Dataset

The application includes ten synthetic customer case
documents covering multiple business scenarios.

| Document | Category | Expected Case Status |
|---|---|---|
| complaint_001.txt | Connectivity | Escalated |
| complaint_002.pdf | Billing | Resolved |
| complaint_003.docx | Delivery | Open |
| complaint_004.pdf | Product Quality | Open |
| complaint_005.txt | Refund | Pending |
| complaint_006.docx | Customer Service | Escalated |
| complaint_007.pdf | Fraud | Escalated |
| complaint_008.txt | Account Access | Open |
| complaint_009.docx | General Inquiry | Closed |
| complaint_010.pdf | Software / Technical | Resolved |

The dataset includes:

- Nine customer complaints.
- One non-complaint inquiry.
- Cases with missing customer contact information.
- Resolved and unresolved complaints.
- Escalated cases.
- References to supporting documents.

All sample customer information is fictional and created
for academic demonstration.

To generate sample documents:

```bash
python -m scripts.generate_sample_documents
```

---

## Generated Outputs

For CLI-based execution, generated deliverables are
stored in the configured output directory.

```text
output/
|
|-- structured_data/
|   |-- complaint_001.json
|   |-- ...
|
|-- customer_emails/
|   |-- complaint_001.txt
|   |-- ...
|
|-- case_summaries/
|   |-- complaint_001.txt
|   |-- ...
|
|-- final_report.csv
```

### Structured Complaint Data

The extracted schema contains:

| Field | Description |
|---|---|
| customer_name | Customer name |
| email | Customer email address |
| phone_number | Customer contact number |
| product_service | Associated product or service |
| complaint_category | Standardized complaint category |
| issue_description | Description of the reported issue |
| resolution_provided | Documented resolution |
| is_complaint | Complaint classification |
| escalation_required | Escalation requirement |
| supporting_document_available | Reported supporting evidence availability |
| case_status | Current business case status |

Missing information is represented using null values
where supported by the schema rather than fabricated data.

### Customer Email

Generated customer email drafts contain:

- Professional subject.
- Customer greeting.
- Complaint acknowledgment.
- Documented actions and resolution status.
- Appropriate professional closing.

### Management Summary

Generated management summaries contain:

- Case overview.
- Key issue.
- Actions taken.
- Current case status.
- Recommended next action.

### Consolidated Report

The CSV report includes customer information, complaint
classification, business status, processing status,
task execution results, recommendations and processing
duration.

### Output Count

For a successful execution of the complete sample dataset:

| Deliverable | Count |
|---|---:|
| Structured JSON files | 10 |
| Customer email drafts | 9 |
| Management summaries | 10 |
| Consolidated CSV report | 1 |
| Total generated files | 30 |

The non-complaint inquiry does not require a complaint
response email.

Dashboard execution also provides a downloadable ZIP
archive containing the generated deliverables.

---

## Application Dashboard

The Streamlit dashboard provides an interactive interface
for document processing and business analysis.

### Dashboard Capabilities

- LLM provider selection.
- Execution mode selection.
- Sample dataset and external document uploads.
- Selective document processing.
- Batch execution metrics.
- Complaint category analytics.
- Business case status analytics.
- Escalation analytics.
- Processing duration visualization.
- Individual Case Explorer.
- CSV and ZIP downloads.

Application screenshots will be included in the
supporting project documentation.

---

## Testing and Quality Assurance

IntelliCase AI includes an automated test suite covering
data validation, document ingestion, AI service behavior,
workflow orchestration, output generation, reporting
and dashboard utilities.

### Automated Regression Test Evidence

![Regression Test Results](docs/screenshots/10-test-results.png)

### Detailed Code Coverage Report

The detailed HTML coverage report is available in the
[Coverage Report](docs/coverage-report/) directory.

Download the report and its supporting files, then open
`index.html` in a web browser.

### Final Regression Results

| Metric | Result |
|---|---:|
| Total automated tests | 146 |
| Passed | 146 |
| Failed | 0 |
| Test pass rate | 100% |
| Measured backend statement coverage | 98.61% |
| Measured combined statement coverage | 79.12% |
| Dependency conflicts | 0 |
| Final regression execution time | 17.19 seconds |

### Execute Automated Tests

```bash
python -m pytest tests/
```

### Execute Tests with Code Coverage

```bash
python -m pytest tests/ --cov=config --cov=models --cov=loaders --cov=services --cov=prompts --cov=utils --cov=workflows --cov=dashboard --cov-report=term-missing --cov-report=html
```

The HTML coverage report is generated in:

```text
htmlcov/index.html
```

### Coverage Scope

Backend coverage represents the measured configuration,
models, loaders, services, prompts, utilities and
workflow packages.

Combined coverage additionally includes the dashboard
package.

The application entry points are excluded from these
coverage figures. Streamlit rendering components are
primarily validated through manual functional testing.

AI service unit tests validate application behavior
using mocked responses. Live LLM integration is
validated separately through diagnostic scripts and
end-to-end execution.

### End-to-End Validation

| Scenario | Observed Result |
|---|---|
| OpenAI sample batch | 10/10 completed |
| Gemini sample batch | 9/10 completed |
| Gemini failed document retest | Successfully completed |
| External document upload | 3/3 completed |
| Mixed valid and invalid documents | 1 completed, 3 failed |
| All-invalid batch | 3 failures correctly recorded |
| Missing customer information | Handled successfully |
| Non-complaint inquiry | Email generation skipped |
| Partial task failure | Successful outputs preserved |

---

## Performance Observations

Sequential and parallel execution modes were evaluated
using the same ten-document sample dataset through the
Streamlit dashboard with OpenAI.

| Execution Mode | Observed Processing Time |
|---|---:|
| Sequential | 74.19 seconds |
| Parallel | 55.45 seconds |
| Time saved | 18.74 seconds |
| Observed time reduction | 25.26% |
| Observed speedup | Approximately 1.34x |

Parallel execution reduces waiting time by allowing
independent downstream AI tasks to execute concurrently.

These figures represent individual observed executions,
not a controlled performance benchmark.

Actual processing time depends on document complexity,
LLM provider response times, network conditions and
external API availability.

---

## Technical Design Decisions

| Design Decision | Rationale |
|---|---|
| Modular layered architecture | Separation of concerns and maintainability |
| LLM Factory | Centralized provider abstraction |
| Pydantic structured output | Schema enforcement and data validation |
| Dedicated AI prompts | Independent responsibilities and maintainability |
| Extraction-first workflow | Establishes validated input for downstream tasks |
| ThreadPoolExecutor | Concurrent execution of independent AI tasks |
| Sequential document batching | Limits uncontrolled API concurrency |
| Task-level failure isolation | Preserves successfully generated outputs |
| Streamlit | Rapid development of an interactive AI application |
| File-based outputs | Portable and easily inspectable deliverables |
| Temporary dashboard workspace | Isolates uploaded documents and generated files |
| Environment-based configuration | Flexible execution without hardcoded credentials |

For detailed architecture decision records, design trade-offs
and production readiness considerations, refer to the
[Technical Design Documentation](docs/technical-design.md).

### Why Not RAG?

The application processes information contained directly
within individual customer documents.

Retrieval from a separate knowledge base is not required
for the current business requirements.

Introducing a vector database and retrieval pipeline
would add unnecessary complexity to the current scope.

### Why Not LangGraph?

The workflow follows a predictable dependency structure
with three well-defined AI tasks.

A lightweight Python workflow with ThreadPoolExecutor
provides sufficient orchestration without requiring
an additional graph-based framework.

LangGraph may become beneficial if future requirements
introduce dynamic routing, human approval, persistent
workflow state or more complex agent interactions.

---

## Security Considerations

The application incorporates the following security
and data-handling practices:

- Environment-based API credential management.
- Git exclusion rules for sensitive runtime files.
- Supported document format validation.
- Uploaded filename sanitization.
- Temporary dashboard workspace isolation.
- Temporary file cleanup.
- Pydantic response validation.
- Defensive prompt instructions against untrusted content.
- Customer email generation without automatic sending.
- Fictional sample customer data.

The application sends document content to the selected
external LLM provider.

Sensitive or regulated customer information should not
be processed without appropriate organizational approval,
privacy controls and provider assessments.

Defensive prompting reduces certain prompt injection
risks but does not guarantee complete protection.

---

## Known Limitations

- External LLM availability and network connectivity
  affect processing reliability.
- Intermittent Gemini communication failures were
  observed during integration testing.
- LLM-generated content requires human review.
- Scanned image-based PDFs are not supported through OCR.
- Supporting document availability is extracted from
  source statements rather than independently verified.
- Application authentication and role-based authorization
  are not implemented.
- Persistent database storage is outside the current scope.
- Automated Streamlit rendering coverage is limited.
- Dynamic document selection and certain session-state
  edge cases require additional validation.
- Processing large documents may encounter model
  context limits or provider rate limits.

IntelliCase AI is an academic capstone prototype and
requires additional controls before production deployment.

---

## Future Enhancements

- Retrieval-Augmented Generation using organizational
  policies and historical case information.
- Human-in-the-loop approval of generated responses.
- LangGraph-based dynamic workflow orchestration.
- Database-backed case management.
- Authentication and role-based access control.
- OCR support for scanned documents.
- Advanced PII detection and redaction.
- Background processing and job queues.
- Integration with CRM and ticket management systems.
- Centralized monitoring and LLM cost tracking.
- Expanded automated UI testing.
- Containerization and cloud deployment.

---

## Author

**Mansi Mehra**

Software Engineering and Technical Leadership Professional

Developed as part of the final capstone assessment for
the **IIT Patna Generative AI Development Program**.

### Project Objective

To demonstrate the practical application of Generative AI,
structured data extraction, multi-provider LLM integration,
workflow orchestration, modular software architecture
and engineering quality practices in a real-world-inspired
customer complaint processing scenario.

---

**IntelliCase AI | Version 1.0.0**

*From unstructured customer documents to actionable
business intelligence.*