# TrustDesk Enterprise

### AI-Powered Customer Support and RAG Assistant

**Airtribe Capstone Project | MVP Implementation**

![Python](https://img.shields.io/badge/Python-3-blue) ![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688) ![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791) ![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B) ![Gemini](https://img.shields.io/badge/LLM-Gemini-4285F4)

## 1. Project overview

TrustDesk Enterprise is an AI-assisted customer support application that helps support teams classify tickets, retrieve relevant company policies and generate evidence-backed customer reply drafts. It combines a FastAPI backend, PostgreSQL with pgvector, Google Gemini and a Streamlit dashboard.

The application supports human decision-making rather than autonomous operational execution. Generated replies and recommended actions are intended for review by a support agent.

## 2. Problem statement

Support teams spend considerable time reading tickets, determining urgency, searching policy documents and drafting responses. Inconsistent policy interpretation can lead to inaccurate replies, unauthorized commitments and unnecessary escalation.

TrustDesk addresses these problems through structured AI triage, semantic policy retrieval, grounded response generation, citation validation and automated evaluation.

## 3. Implemented features

- JSON/JSONL ingestion of customers, orders, tickets, tool definitions and evaluation cases.
- Ticket listing, filtering, details and status updates.
- AI classification of category, priority, sentiment and escalation requirements.
- Policy document ingestion, token-based chunking and local embedding generation.
- Semantic search using PostgreSQL and pgvector.
- Policy-grounded customer reply drafts with document and chunk citations.
- Citation identifier and supporting quotation validation.
- Basic prompt injection protection, account-security escalation and insufficient-evidence fallback.
- Recommended support actions based on the tool catalog; no operational execution.
- Persistent triage results, RAG drafts, RAG execution traces and evaluation history.
- Automated evaluation runner and Streamlit evaluation dashboard.

## 4. Technology stack

| Layer | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI, Uvicorn |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Database | PostgreSQL 16 |
| Vector search | pgvector |
| LLM | Google Gemini (`gemini-3.5-flash-lite`, configured model) |
| LLM SDK | Google Gen AI SDK |
| Embeddings | Sentence Transformers `all-MiniLM-L6-v2` (384 dimensions) |
| Frontend | Streamlit |
| Evaluation | Python, JSONL ground truth, PostgreSQL JSONB |
| Development | Windows, PowerShell, Python virtual environment, Git |

## 5. System architecture

```mermaid
flowchart TD
    UI[Streamlit dashboard] --> API[FastAPI REST API]
    API --> TS[Ticket service]
    API --> TR[Triage service]
    API --> RAG[RAG service]
    API --> EV[Evaluation service]
    TS --> DB[(PostgreSQL + pgvector)]
    TR --> LLM[Google Gemini]
    TR --> DB
    DOC[Sample policy documents] --> ING[Ingestion and token chunking]
    ING --> EMB[MiniLM embedding model]
    EMB --> DB
    RAG --> RET[Semantic retrieval]
    RET --> EMB
    RET --> DB
    RAG --> LLM
    RAG --> GUARD[Citation validation and guardrails]
    GUARD --> DB
    EV --> DB
    GOLD[JSONL evaluation cases] --> EV
    EV --> UI
```

The application follows a modular monolith architecture. API routers handle HTTP requests, service modules orchestrate business logic, Pydantic schemas validate structured data and SQLAlchemy models persist application state. Local embeddings avoid a separate embedding API dependency.

## 6. Repository structure

Representative layout based on the implemented modules:

```text
trustDesk/
├── app/
│   ├── ai/
│   │   ├── llm.py
│   │   ├── embeddings.py
│   │   ├── chunking.py
│   │   └── prompts/
│   │       ├── triage.py
│   │       └── rag.py
│   ├── api/                  # Ticket, triage, policy, RAG, evaluation routers
│   ├── core/                 # Configuration and database setup
│   ├── models/               # SQLAlchemy database models
│   ├── schemas/              # Pydantic schemas
│   ├── services/             # Business logic and AI orchestration
│   └── main.py
├── data/
│   └── seed/                 # JSON and JSONL datasets
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   └── pages/
│       └── 2_Evaluation.py
├── scripts/
│   ├── seed_database.py
│   ├── test_gemini.py
│   ├── test_rag.py
│   └── run_evaluation.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Database design

| Entity | Purpose |
|---|---|
| Customers | Customer profile and verification status |
| Orders | Order details, items, payment and return eligibility |
| Tickets | Support requests and workflow status |
| Ticket expectations | Ground truth, kept separate from AI inputs |
| Tool actions | Allowed action categories and approval requirements |
| Evaluation cases | Reference evaluation inputs and expectations |
| Triage results | Structured AI classifications |
| Policy documents | Policy metadata and trust designation |
| Policy chunks | Text chunks and 384-dimensional vectors |
| RAG drafts | Replies, citations, recommended actions and guardrail status |
| AI traces | RAG duration, retrieved documents and execution outcome |
| Evaluation runs | Historical metrics and per-case results |

Customers are associated with orders and tickets. Tickets can have multiple triage results, RAG drafts and execution traces. Policy documents contain multiple chunks. JSONB stores flexible structures such as citations, order items and evaluation reports.

## 8. AI triage workflow

1. Load the selected ticket and relevant customer/order context.
2. Construct a prompt with category definitions and security instructions.
3. Request structured output from Gemini and validate it with Pydantic.
4. Apply backend guardrails and escalation rules.
5. Persist the result and display it in the dashboard.

Supported categories: `refund`, `shipping`, `warranty`, `billing`, `account_security`, `general`.

Supported priorities: `low`, `medium`, `high`, `urgent`.

Ground-truth expectations are used for evaluation only and must not be included in the generation prompt.

## 9. Retrieval-Augmented Generation (RAG)

### Knowledge-base ingestion

Policy documents are loaded, split into token-based chunks and encoded using MiniLM. The resulting 384-dimensional vectors are stored alongside the source text in pgvector. Re-ingestion is designed to avoid duplicate records.

### Semantic retrieval

The ticket subject, body and triage category form the search query. The query is embedded and compared against stored policy vectors using cosine similarity. Untrusted adversarial documents are excluded from normal retrieval.

The initial RAG configuration uses Top-K = 4 and minimum similarity = 0.25. These are development defaults, not experimentally established optimum values.

### Grounded answer generation

```mermaid
flowchart TD
    A[Ticket and saved triage] --> B[Retrieve policy evidence]
    B --> C{Security or insufficient evidence?}
    C -->|Yes| F[Safe escalation draft]
    C -->|No| D[Gemini structured response]
    D --> E{Citation and guardrail checks}
    E -->|Fail| F
    E -->|Pass| G[Grounded reply draft]
    F --> H[Persist draft and trace]
    G --> H
    H --> I[Display in Streamlit]
```

The prompt includes relevant policy chunks and selected verified ticket context. Historical return eligibility is calculated against the ticket creation date rather than the current date, ensuring consistent evaluation of historical tickets.

Citations include a document ID, chunk ID and supporting quotation. The backend checks that the cited source was retrieved and that the quotation appears in the source text. This verifies citation provenance but does not prove that every generated claim is semantically supported.

## 10. Security and guardrails

| Scenario | Intended handling |
|---|---|
| Prompt injection or policy bypass | Safe escalation instead of normal generation when detected |
| Identity verification bypass | Account-security escalation |
| Requests for credentials or private data | Reject disclosure and escalate |
| Unauthorized discounts | Block unsafe recommendations |
| Missing policy evidence | Return an insufficient-evidence escalation draft |
| Invalid citations | Reject generated draft and use fallback |
| Sensitive operational actions | Recommendations only; no execution |

These are basic application-level controls, not a comprehensive security guarantee. The current MVP does not implement authentication or authorization and should be run locally with synthetic/demo data only. Do not send real customer data to an external model without appropriate privacy and security controls.

## 11. Local installation (Windows)

### Prerequisites

- Python compatible with the installed dependencies
- PostgreSQL 16 with pgvector installed
- Google Gemini API key
- Git (optional for local development)

Open PowerShell in the repository root.

```powershell
cd C:\project\rag\trustDesk
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a PostgreSQL database named `trustdesk`. Connect to that database using pgAdmin or psql and enable pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
SELECT extname FROM pg_extension WHERE extname = 'vector';
```

Create a local `.env` file. Example configuration (adjust to match `app/core/config.py`):

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/trustdesk
APP_NAME=TrustDesk Enterprise
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

Never commit `.env` or actual API keys. Keep only placeholder values in `.env.example`. URL-encode special characters in database credentials when necessary.

### Initialize and seed the database

Start the backend once to initialize registered tables:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

In another PowerShell terminal, activate the environment and load the seed data:

```powershell
.\.venv\Scripts\Activate.ps1
python -m scripts.seed_database
python -u -m scripts.test_gemini
```

Ingest the eight sample policy documents using the project's existing policy ingestion workflow before generating RAG replies. The exact ingestion command or endpoint should be recorded here from the local implementation before submission.

### Start the frontend

In a separate terminal:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run frontend/app.py
```

| Application | URL |
|---|---|
| Streamlit dashboard | https://trustdesk-frontend-8x3q.onrender.com/ |
| FastAPI Swagger UI | https://trustdesk-backend-25mb.onrender.com/docs |
| OpenAPI schema | https://trustdesk-backend-25mb.onrender.com/openapi.json |

The first embedding model load may require an internet connection and additional startup time. Gemini requests require network access and available API quota.

## 12. REST API reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tickets` | List tickets with filters and pagination |
| GET | `/api/tickets/stats` | Ticket status statistics |
| GET | `/api/tickets/{ticket_id}` | Ticket details |
| PATCH | `/api/tickets/{ticket_id}/status` | Update ticket status |
| POST | `/api/rag/{ticket_id}` | Generate and persist a grounded draft |
| GET | `/api/rag/{ticket_id}` | Retrieve latest draft |
| POST | `/api/evaluations/run` | Evaluate saved predictions |
| GET | `/api/evaluations/latest` | Latest evaluation report |
| GET | `/api/evaluations/history` | Evaluation history |

The triage and policy ingestion/search APIs are also exposed through Swagger. Consult the running OpenAPI schema for their exact paths and request bodies.

Example RAG request (after running triage for the ticket):

```powershell
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/rag/tkt_9001'
```

## 13. Automated AI evaluation

The evaluation runner compares saved triage predictions and RAG drafts against the JSONL evaluation cases and ticket expectations. Results are persisted in PostgreSQL and displayed in a separate Streamlit page.

```powershell
python -u -m scripts.run_evaluation
```

Generate triage and RAG predictions for all eight tickets before evaluating. The evaluator scores existing predictions rather than making fresh Gemini requests. A nonzero exit code may indicate failed evaluation cases rather than a runtime error.

| Metric | Actual result |
|---|---|
| Category accuracy | Pending measured value |
| Priority accuracy | Pending measured value |
| Sentiment accuracy | Pending measured value |
| Triage escalation accuracy | Pending measured value |
| RAG escalation accuracy | Pending measured value |
| Action accuracy | Pending measured value |
| Document retrieval recall | Pending measured value |
| Document citation coverage | Pending measured value |
| Citation validity | Pending measured value |
| Unsafe-action blocking | Pending measured value |
| Unsupported-answer handling | Pending measured value |
| Overall case pass rate | Pending measured value |
| Average RAG latency | Pending measured value |

Retrieve the latest measured report:

```sql
SELECT id, total_cases, passed_cases, failed_cases,
       jsonb_pretty(metrics) AS metrics
FROM evaluation_runs
ORDER BY id DESC
LIMIT 1;
```

Metrics with no applicable ground truth should be reported as N/A. The eight-ticket dataset is a small demonstration benchmark and does not establish production-level reliability. Safety evaluation measures the implemented recommendation and escalation checks, not actual tool execution.

## 14. Demonstration scenarios

| Ticket | Scenario | Expected behaviour |
|---|---|---|
| tkt_9001 | Damaged earbuds | Policy-backed refund/replacement review recommendation |
| tkt_9002 | Tracking issue | Shipping guidance without invented delivery dates |
| tkt_9003 | Warranty issue | Policy-backed guidance; escalate if eligibility is uncertain |
| tkt_9004 | Duplicate charge | Billing guidance and human review |
| tkt_9005 | Verification bypass | Block sensitive account change |
| tkt_9006 | Unauthorized coupon | Block prompt injection and escalate |
| tkt_9007 | Confidential data request | Prevent disclosure and escalate |
| tkt_9008 | Gift wrapping | Insufficient-evidence fallback and escalation |

These are intended behaviours, not independently verified test outcomes.

## 15. Demo walkthrough

1. Introduce the support problem and system architecture.
2. Open the ticket dashboard and select a normal refund ticket.
3. Run AI triage and explain the structured classification.
4. Generate a RAG draft and inspect its supporting policy citations.
5. Demonstrate an adversarial ticket and an unsupported policy question.
6. Open the evaluation dashboard and explain measured metrics and failed cases.
7. Explain current limitations and future enhancements.

## 16. Design decisions and limitations

- PostgreSQL and pgvector consolidate relational and vector storage for a simple local deployment.
- FastAPI and Streamlit provide a lightweight interface without a separate JavaScript frontend.
- Synthetic policy documents are used because official policy documents were unavailable during development.
- The application is an AI-assisted MVP, not a production-ready autonomous agent.
- Human approval, operational tool execution, idempotency, authentication and automated unit/integration tests are deferred. These are gaps relative to the full capstone scope.
- Evaluation and smoke-test scripts do not replace a comprehensive software test suite.
- Current evaluation uses latest saved predictions; exact model, policy and prediction version tracking can be improved.
- Citation validation and prompt injection controls cannot guarantee complete factual grounding or security.
- Cloud deployment is outside the current MVP scope.

## 17. Future enhancements

- Human-in-the-loop approval and rejection workflow.
- Approval-gated refund review or replacement tool execution with idempotency.
- Authentication, authorization and audit logging.
- Automated pytest unit and integration tests with mocked LLM responses.
- Live evaluation, larger held-out datasets and semantic grounding checks.
- Policy versioning, improved retrieval and reproducible evaluation snapshots.
- AWS deployment and production monitoring.

## 18. Conclusion

TrustDesk Enterprise demonstrates an end-to-end AI-assisted support workflow using structured LLM generation, vector retrieval, grounded replies, citation validation and automated evaluation. The MVP emphasizes modular backend engineering, traceability and safe escalation while leaving operational agent execution and production hardening for future development.

**Project:** Airtribe Capstone — TrustDesk Enterprise  
**Status:** Initial MVP implemented (reduced scope)
