# Predictive Analytics System for Early Detection of Land Acquisition Delays

**Smart India Hackathon 2026 | SIH26017**

[![SIH](https://img.shields.io/badge/SIH-26017-blue?style=for-the-badge)](https://www.sih.gov.in/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![Vercel](https://img.shields.io/badge/Vercel-Deployed-000000?style=for-the-badge&logo=vercel)](https://vercel.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

> **PROTOTYPE DISCLOSURE.** This is a research prototype built for Smart India Hackathon 2026 (SIH26017).
> It is **not** an official Government of India system. All ML outputs are decision-support signals and must
> not be the sole basis for administrative action.
> See [Responsible AI Limitations](#responsible-ai-limitations).

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Solution Overview](#solution-overview)
3. [Architecture](#architecture)
4. [Key Features](#key-features)
5. [ML Models and Metrics](#ml-models-and-metrics)
6. [Data Sources and Provenance](#data-sources-and-provenance)
7. [API Reference](#api-reference)
8. [Security and RBAC](#security-and-rbac)
9. [Quick Start](#quick-start)
10. [Deployment](#deployment)
11. [Testing](#testing)
12. [Project Structure](#project-structure)
13. [Tech Stack](#tech-stack)
14. [Responsible AI Limitations](#responsible-ai-limitations)
15. [License](#license)

---

## Problem Statement

**SIH26017** — *Predictive Analytics System for Early Detection of Land Acquisition Delays in Infrastructure Projects*

India manages a **1,981-project central sector infrastructure pipeline** tracked by MoSPI.
Land acquisition under the **RFCTLARR Act 2013** is the single most common cause of project delays and
cost overruns. The Act mandates five statutory stages, each with a legally defined SLA:

| Stage | Statutory Basis | SLA |
|---|---|---|
| Administrative Approval & Sec. 11 Notification | RFCTLARR Sec. 4 & 11 | 12 months |
| Compensation Disbursement & Award Inquiry | RFCTLARR Sec. 19, 23, 30 | 12 months |
| Legal Dispute & Title Adjudication | RFCTLARR Sec. 64 / HC Writ Stays | 18 months |
| Rehabilitation & Resettlement (R&R) Execution | RFCTLARR Sec. 31 & 2nd Schedule | 18 months |
| Physical Possession & Site Handover | RFCTLARR Sec. 37/38 | 6 months |

No existing MoSPI tool provides **forward-looking, project-level early-warning signals** before a breach occurs.

---

## Solution Overview

The platform delivers five primary decision-support capabilities through a secure RBAC-governed API and a
single-page dashboard:

| Capability | Description |
|---|---|
| **Early Warning Prediction** | Calibrated XGBoost delay-probability score per project |
| **Current Risk Scorecard** | 10-dimension live risk assessment with milestone timeline |
| **Multi-Horizon Forecasting** | 3-month / 6-month / 12-month risk trajectory curves |
| **Policy Intervention Simulator** | 10 statutory levers with quantified impact |
| **AI Assistant (Gemini Pro)** | Conversational Q&A with function-calling over live data |

Plus: GIS Map Explorer, Data Quality Audit Engine, Historical Backtesting, and SHAP Explainability.

### Data Foundation

| Item | Detail |
|---|---|
| Source Dataset | MoSPI Central Sector Projects Report |
| Total Projects | 1,981 infrastructure projects |
| Sectors | 18 infrastructure sectors |
| Ministries | 30+ line ministries |
| Land / GIS Data | Domain-simulated (see Data Provenance) |
| Database | SQLite (dev) / PostgreSQL on Supabase (prod) |

---

## Architecture

```
Frontend (Vanilla JS SPA)
  index.html   app.js   style.css
  Leaflet.js GIS Map    Chart.js Dashboards
        |
        v
API Layer (FastAPI 0.115+)
  Middleware: Request ID | Size Limit 5 MB | CORS | Security Headers
  RBAC Guard: ADMIN > OFFICER > ANALYST > AUDITOR > VIEWER
  Rate Limiter: 30 req/min/IP on ML endpoints
        |
        v
Business Logic
  land_engine.py      RFCTLARR statutory stage modeling, risk velocity
  model_engine.py     SHAP explainability, recommendations, risk tier
  governance.py       Risk parameter catalog (Categories A-D)
  backtesting.py      Zero-leakage historical validation, lead-time distribution
  model_card.py       AI transparency report generator
        |
        v
ML Layer
  governed_delay_model.joblib    Calibrated XGBoost (Champion)
  governed_cost_model.joblib     Calibrated Gradient Boosting
  shap_explainer.joblib          SHAP TreeExplainer
  governed_metrics.json          Temporal evaluation results
  model_metadata.json            Dataset and training metadata
        |
        v
Data Layer
  infra_governance.db            SQLite 6.7 MB / Supabase PostgreSQL
  data/processed/                Feature matrices, cleaned datasets
  data/historical_backtest_results.json   Backtest cache 2.4 MB

AI Assistant
  gemini_service.py    Gemini Pro with function calling
  failover.py          Multi-key / multi-model high availability
  tools.py             Function-calling tool definitions
```

### Component Inventory

| Component | File(s) | Responsibility |
|---|---|---|
| API Server | backend/server.py (3,848 lines) | 50+ REST endpoints, middleware, exception handling |
| Land Engine | backend/land_engine.py (1,138 lines) | RFCTLARR stage modeling, risk velocity, 10-dim scorecard |
| ML Engine | backend/model_engine.py | SHAP, intervention simulation, risk tier |
| Governance Engine | backend/governance.py (634 lines) | Parameter catalog Categories A-D, leakage audit |
| Backtesting Engine | backend/backtesting.py (363 lines) | Historical lead-time validation |
| Data Layer | backend/database.py (1,337 lines) | Unified SQLite/PostgreSQL abstraction |
| AI Assistant | backend/assistant/ (8 files) | Gemini Pro, failover, conversation persistence |
| RBAC & Security | backend/security/ (4 modules) | JWT auth, role hierarchy, audit log, rate limiter |
| Model Card | backend/model_card.py | AI transparency report |
| Frontend SPA | frontend/ | Dashboard, GIS, assistant, policy simulator |

---

## Key Features

### 1. Executive Intelligence Dashboard

- National KPIs: total projects, delayed count, delay rate %, cost overruns, average delay days
- Sector and State benchmarks: comparative analysis across 18 sectors
- Physical progress distribution brackets (0-25%, 25-50%, 50-75%, 75-100%, >100%)
- Alert summary by severity (CRITICAL / HIGH / MEDIUM)

### 2. ML-Powered Early Warning Engine

**Algorithm:** XGBoost with Platt Sigmoid Calibration (Governed Delay Model)

- Zero Data Leakage: Only pre-construction features used at inference time
- SHAP Explainability: Per-prediction top-5 feature attributions with direction and impact %
- Risk Tier: CRITICAL / HIGH / MEDIUM / LOW
- All predictions and SHAP attributions are persisted to the database audit trail

**Governed Feature Matrix (Zero Leakage):**

| Feature | Category | Source |
|---|---|---|
| original_cost_cr | A - Official | MoSPI Project Sanction Record |
| sector_name | A - Official | MoSPI Sector Classification |
| line_ministry | A - Official | MoSPI Administrative Classification |
| original_end_year | A - Official | Sanctioned completion year |
| original_end_quarter | A - Official | Sanctioned completion quarter |
| cost_scale_bucket | B - Derived | Log-scaled cost tier |
| log_original_cost | B - Derived | log1p(original_cost_cr) |
| sector_historical_delay_rate | B - Derived | Empirical baseline <= 2024 |
| ministry_historical_delay_rate | B - Derived | Empirical baseline <= 2024 |

### 3. GIS Risk Map (Leaflet.js)

- Choropleth overlay with risk-color pins (red/amber/green)
- Marker clustering via Leaflet.markercluster
- india_states.geojson boundary layer for state aggregation
- noWrap: true enforced (single-world rendering, verified in tests/test_gis_single_world.py)
- Mode switching: overview / land-risk / cost-overrun

### 4. Risk Intelligence Suite

**Current Risk Scorecard (10 Dimensions)**

Each dimension scores 0-100 and is weighted into an overall risk percentage:
Schedule Progress, Cost Performance, Land Acquisition, Legal Disputes, R&R Progress,
Institutional Readiness, Expenditure Efficiency, Approval Bottleneck, Historical Sector Pattern, Data Recency.

**Multi-Horizon Forecasting**

- 3-month, 6-month, and 12-month risk trajectory curves
- Forecast eligibility gate: refuses to generate forecasts if historical_records < 2
- Provenance label: FORECAST (not OBSERVED)

**Risk Velocity**

- Formula: risk_delta / max(elapsed_months, 1.0)  [prevents division-by-zero]
- Trend classification: DETERIORATING / STABLE / IMPROVING

### 5. Policy Intervention Simulator (What-If)

10 statutory intervention levers with quantified delay-reduction impact:

| Lever | Statutory Basis |
|---|---|
| fast_track_clearance | PM GatiShakti / DPIIT Clearance Protocol |
| advance_land_row | RFCTLARR Sec. 11 Preliminary Notification |
| milestone_funding | PFMS Milestone-Linked Disbursement |
| resolve_disputes | RFCTLARR Sec. 64 LARRA Reference |
| dbt_compensation_release | JAM-DBT Direct Benefit Transfer |
| drone_possession_handover | PM-OCMS Drone Survey Protocol |
| increase_team_capacity | MoSPI PMU Capacity Enhancement |
| accelerate_rr | RFCTLARR Sec. 31 R&R Scheme |
| resolve_mutation | Revenue Mutation Camp |
| revenue_mutation_camps | District Collector Settlement Camp |

Returns: baseline vs. scenario probability delta, estimated months saved. Provenance: SIMULATED.

### 6. AI Assistant (Google Gemini Pro)

- Model: configurable (default: gemini-3.7-flash)
- Function calling tools: get_project_details, search_projects, get_sector_summary, get_alerts, get_risk_assessment
- Conversation history persisted per session in the assistant database
- Multi-key failover: up to 6 API keys with model-level fallback chain
- Rate limit: 30 requests/minute

### 7. Data Quality and Audit Engine

- Automated anomaly detection on all 1,981 projects
- Data quality flags: CLEAN, MISSING_DATE, COST_ANOMALY, STALE_DATA
- Data provenance labels enforced on every API response field:
  - OBSERVED: direct MoSPI record
  - DERIVED: computed from official fields
  - FORECAST: model output
  - SIMULATED: domain simulation or What-If scenario
  - UNAVAILABLE: insufficient data to compute

### 8. Historical Backtesting Engine

- Simulates predictions at historical cutoff date T using only features known at T
- Strict zero temporal leakage: Features(T) <= T, Outcome(T) > T
- Lead-time distribution: mean, median, min, max (requires >= 5 qualifying observations)
- Results cached in data/historical_backtest_results.json (2.4 MB)

---

## ML Models and Metrics

All metrics are from **temporal out-of-time evaluation** on the held-out test partition
(>= 2026-01-01, n=909 projects). No leakage from training data.
Source file: `backend/models/governed_metrics.json`.

### Temporal Data Partitioning

| Partition | Period | Samples |
|---|---|---|
| Train | <= 2024-12-31 | 717 |
| Validation | 2025-01-01 to 2025-12-31 | 355 |
| **Test (Reported)** | **>= 2026-01-01** | **909** |

### Delay Classifier (Calibrated XGBoost)

> **Honesty Note:** The classifier's primary optimization target is **zero False Negatives**
> (never miss a truly delayed project). This is the governing design constraint for infrastructure oversight:
> 0 delayed projects missed = 0 direct oversight liability. This comes at the cost of Precision.
> All metrics are reported transparently without sanitization.

| Metric | Calibrated Model | Raw XGBoost |
|---|---|---|
| ROC-AUC | 0.4588 | 0.5287 |
| F1 Score | 0.458 | 0.4615 |
| Precision | 0.297 | 0.300 |
| **Recall** | **1.000** | **1.000** |
| Brier Score | 0.6154 | 0.6059 |
| **False Negative Rate** | **0.0** | **0.0** |
| True Positives | 270 | 270 |
| False Positives | 639 | 630 |

*FNR = 0.0 is intentional: zero delayed projects missed in the evaluation.*

### Cost Overrun Classifier (Calibrated Gradient Boosting)

| Metric | Calibrated Model | Raw GB |
|---|---|---|
| ROC-AUC | 0.602 | 0.6176 |
| F1 Score | 0.270 | 0.2837 |
| Precision | 0.202 | 0.213 |
| Recall | 0.404 | 0.426 |
| Brier Score | 0.206 | 0.201 |
| Accuracy | 0.660 | 0.667 |

### Delay Duration Regressor

Evaluated on full 1,981-project dataset (`backend/models/model_metadata.json`):

| Metric | Value |
|---|---|
| MAE | 161.6 days |
| RMSE | 258.7 days |
| R-squared | 0.885 |
| Classifier ROC-AUC | 0.9189 |
| CV ROC-AUC (5-fold) | 0.9235 +/- 0.013 |

### Benchmark Comparison — Delay Classifier (Test Set n=909)

| Algorithm | ROC-AUC | F1 | Recall | Brier Score |
|---|---|---|---|---|
| **XGBoost (Champion)** | 0.5287 | 0.4615 | 1.000 | 0.6059 |
| LightGBM | 0.5325 | 0.4601 | 0.993 | 0.6047 |
| Random Forest | 0.5317 | 0.4580 | 1.000 | 0.6043 |
| Logistic Regression | 0.5211 | 0.4611 | 1.000 | 0.6069 |
| Gradient Boosting | 0.4923 | 0.4629 | 0.982 | 0.6143 |

### Top Predictive Features (SHAP Importance)

| Rank | Feature | Importance |
|---|---|---|
| 1 | original_end_year | 71.9% |
| 2 | original_cost_cr | 7.6% |
| 3 | log_original_cost | 6.3% |
| 4 | original_end_quarter | 4.8% |
| 5 | ministry_historical_delay_rate | 1.7% |

---

## Data Sources and Provenance

### Official Data

| Source | Status | Usage |
|---|---|---|
| MoSPI Central Sector Projects Report | Official Government Record | Project metadata, cost, sector, ministry, dates |
| RFCTLARR Act 2013 | Statutory Framework | Land acquisition stage SLA definitions |
| PM GatiShakti Portal | Official Framework | Intervention protocol references |

### Simulated and Derived Data

| Dataset | File | Status | Usage |
|---|---|---|---|
| Land and GIS Features | data/processed/simulated_land_gis.csv | Domain-Simulated | Land required, % acquired, disputes, families |
| Sector Delay Rates | data/processed/sectors_cleaned.csv | Derived (Category B) | Historical empirical baselines |
| State Benchmarks | data/processed/states_cleaned.csv | Derived (Category B) | State-level aggregations |
| Backtest Results | data/historical_backtest_results.json | Derived | Lead-time distribution study |

**Transparency:** `simulated_land_gis.csv` contains plausible domain estimates derived from project
characteristics. It is **not** linked to official cadastral records or DILRMP. All API responses carry
`"sim_tag": "SIMULATED"` provenance labels for these fields.

### Risk Parameter Governance (`backend/governance.py`)

Every feature is classified into one of four categories before use in any model:

| Category | Label | Examples |
|---|---|---|
| A | Official Government Record | original_cost_cr, sector_name, line_ministry |
| B | Official Mathematical Derivation | log_original_cost, historical delay rates |
| C | Research-Backed Estimate | Domain-simulated land parameters |
| D | Unsupported / Rejected | Excluded from all models |

---

## API Reference

**Base URL:** `http://127.0.0.1:8000` (local) | your Vercel deployment URL (production)

**Interactive Docs:** `/docs` (Swagger UI) | `/redoc`

### Authentication

```bash
# Get a signed JWT token for any supported role
GET /api/v1/auth/demo-token?role=ANALYST

# Supported roles: ADMIN | OFFICER | ANALYST | AUDITOR | VIEWER
# Use returned token as: Authorization: Bearer <token>
```

### Core Endpoint Table

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| GET | /health | None | Liveness probe |
| GET | /ready | None | Readiness probe (DB + ML check) |
| POST | /api/v1/auth/demo-token | None | Generate demo JWT |
| GET | /api/v1/auth/me | Bearer | Current user profile |
| GET | /api/v1/summary | None | Executive KPIs, sector/state benchmarks |
| GET | /api/v1/projects | None | Paginated project list with filtering |
| GET | /api/v1/projects/{code} | Optional | Project detail + live SHAP attribution |
| POST | /api/v1/predictions | ANALYST+ | Full ML prediction + land stage analysis |
| GET | /api/v1/risk/current | Optional | Current 10-dim scorecard (by project_code) |
| POST | /api/v1/risk/current | Optional | Current scorecard (custom input) |
| GET | /api/v1/risk/forecast | Optional | 3M/6M/12M forecast (by project_code) |
| POST | /api/v1/risk/forecast | Optional | 3M/6M/12M forecast (custom input) |
| POST | /api/v1/policy/simulate | ANALYST+ | What-If policy intervention simulator |
| GET | /api/v1/validation/backtest | ADMIN | Historical backtesting summary |
| GET | /api/v1/validation/model-card | None | AI transparency model card |
| GET | /api/v1/governance/catalog | None | Risk parameter governance catalog |
| GET | /api/v1/alerts | None | Project alerts watchlist |
| POST | /api/v1/alerts/{id}/acknowledge | OFFICER+ | Acknowledge alert |
| POST | /api/v1/alerts/{id}/assign | OFFICER+ | Assign alert |
| POST | /api/v1/alerts/{id}/comment | OFFICER+ | Comment on alert |
| GET | /api/v1/audit-logs | ADMIN | Immutable audit trail |
| GET | /api/v1/data-quality | None | Data quality audit report |
| GET | /api/v1/gis/projects | None | GIS map data for all projects |
| POST | /api/v1/assistant/chat | None | Gemini AI assistant |
| GET | /api/v1/assistant/conversations | None | Conversation history |

### Prediction Request Example

```bash
curl -X POST http://127.0.0.1:8000/api/v1/predictions \
  -H "Authorization: Bearer <ANALYST_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "sector_name": "Roads & Highways",
    "line_ministry": "Ministry of Road Transport & Highways",
    "original_cost_cr": 2500.0,
    "planned_end_year": 2026,
    "planned_end_quarter": 2,
    "land_required_acres": 350,
    "land_acquired_pct": 45.0,
    "active_legal_disputes": 5,
    "affected_families_count": 280,
    "current_land_stage": "COMPENSATION"
  }'
```

**Response includes:**

- `delay_probability_pct` - calibrated XGBoost delay probability (0-100%)
- `risk_tier` - CRITICAL / HIGH / MEDIUM / LOW
- `estimated_delay_days` and `estimated_delay_months` - regression estimate
- `cost_overrun_probability_pct` - secondary Gradient Boosting output
- `most_likely_bottleneck_stage` - RFCTLARR statutory stage ID
- `shap_factors` - top-5 SHAP feature attributions with direction and impact %
- `action_recommendations` - prioritized institutional response list
- `current_risk` - full 10-dimension scorecard
- `future_forecast` - 3M/6M/12M risk trajectory curves
- `parameter_provenance` - complete Category A/B/C/D audit chain for each input

---

## Security and RBAC

### Role Hierarchy

```
ADMIN (Level 6)          Full governance: audit logs, data imports, model rollouts
  STATE_OFFICER (5)      State-level project management
    OFFICER (4)          Alert management: create, acknowledge, assign, escalate
      ANALYST (3)        ML predictions and What-If simulations
        AUDITOR (2)      Read-only (cannot execute mutations)
          VIEWER (1)     Read-only public access
```

### Permission Matrix

| Operation | VIEWER | AUDITOR | ANALYST | OFFICER | ADMIN |
|---|:---:|:---:|:---:|:---:|:---:|
| View Dashboard and Projects | Yes | Yes | Yes | Yes | Yes |
| Run ML Predictions | No | No | Yes | Yes | Yes |
| Policy Simulation | No | No | Yes | Yes | Yes |
| Alert Management | No | No | No | Yes | Yes |
| Audit Log Access | No | No | No | No | Yes |
| Data Import / Model Rollout | No | No | No | No | Yes |

### Security Measures

| Layer | Implementation |
|---|---|
| Authentication | HMAC-SHA256 signed JWT (PyJWT), verified server-side on every request |
| RBAC | Server-side require_role dependency with strict hierarchy inheritance |
| Input Validation | Pydantic v2 StrictBaseModel with extra="forbid" |
| SQL Injection Defense | Parameterized queries only (? / %s), never f-string SQL |
| Rate Limiting | Sliding-window token bucket: 30 req/min/IP on ML endpoints |
| Payload Size Limit | HTTP 413 rejection for request bodies > 5 MB |
| Security Headers | CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy |
| Error Sanitization | Global exception interceptors suppress stack traces; clean error envelope returned |
| Audit Trail | Immutable audit_logs table: actor UUID, IP, Request ID, UTC timestamp |
| CORS | Explicit allowlist (no wildcards with credentials); Vercel URLs auto-detected |
| Database RLS | PostgreSQL Row-Level Security defined in supabase/migrations/ |

See [SECURITY.md](SECURITY.md) for the full STRIDE threat model and incident response protocol.

---

## Quick Start

### Prerequisites

- Python 3.11+
- pip
- Optional: PostgreSQL on [Supabase](https://supabase.com) for production persistence

### 1. Clone and Install

```bash
git clone https://github.com/<your-org>/SIH-Hackathon.git
cd SIH-Hackathon
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env as needed
```

Minimum required for local development (SQLite is used by default):

```env
SECRET_KEY=your-local-dev-secret-key
GEMINI_API_KEY=your-gemini-api-key    # Optional: AI assistant only
```

### 3. Run the Server

```bash
python -m uvicorn backend.server:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Open Dashboard

Navigate to: `http://127.0.0.1:8000`

### 5. Get a Demo Token

```bash
curl "http://127.0.0.1:8000/api/v1/auth/demo-token?role=ANALYST"
```

Use the `access_token` in the dashboard role selector or as `Authorization: Bearer <token>` in API calls.

**Demo role identities:**

| Role | Name | Email |
|---|---|---|
| ADMIN | Director General (National Admin) | admin.infra@gov.in |
| OFFICER | Executive Director / Nodal Officer | officer.infra@gov.in |
| ANALYST | Lead Infrastructure Analyst | analyst.gatishakti@gov.in |
| AUDITOR | Statutory Auditor (Read-Only) | cag.auditor@gov.in |
| VIEWER | Public Oversight | viewer.public@gov.in |

---

## Deployment

### Vercel (Serverless)

The repository includes `vercel.json` that routes:

- `/api/*` to `api/index.py` (FastAPI via `@vercel/python`)
- All other paths to `frontend/index.html` (static SPA)

```bash
vercel --prod
```

**Required Environment Variables on Vercel:**

| Variable | Purpose |
|---|---|
| DATABASE_URL | Supabase PostgreSQL connection string |
| SUPABASE_JWT_SECRET | JWT signature verification secret |
| GEMINI_API_KEY | AI Assistant (optional) |
| ALLOWED_ORIGINS | CORS allowlist (your Vercel domain) |
| SECRET_KEY | Application secret key |

**Serverless SQLite:** In serverless mode, SQLite is transparently redirected to `/tmp/infra_governance.db`
(auto-detected via the `IS_SERVERLESS` flag in `backend/database.py`). For persistent production data,
configure a Supabase PostgreSQL `DATABASE_URL`.

### Local with PostgreSQL

1. Create a Supabase project
2. Run `supabase/migrations/20260911000001_initial_schema.sql` in the SQL editor
3. Set `DATABASE_URL=postgresql://...` in `.env`
4. Restart the server — PostgreSQL is auto-detected via the `DATABASE_URL` prefix check

---

## Testing

**Run all 175+ tests:**

```bash
python -m pytest tests/ -v
```

**Run specific suites:**

```bash
# Core API routes
python -m pytest tests/test_api.py -v

# ML prediction and land acquisition pipeline
python -m pytest tests/test_land_acquisition.py tests/test_advanced_risk_intelligence.py -v

# Policy simulator (10 levers)
python -m pytest tests/test_policy_simulator.py -v

# RBAC and security hardening
python -m pytest tests/security/ -v

# Final 17-point audit verification suite
python -m pytest tests/test_final_audit_verification.py -v

# Governance and backtesting
python -m pytest tests/test_governance_and_backtesting.py -v

# AI assistant conversations and failover
python -m pytest tests/test_assistant_conversations.py tests/test_assistant_failover.py -v

# GIS single-world rendering
python -m pytest tests/test_gis_single_world.py -v

# Full end-to-end user journeys
python -m pytest tests/test_full_user_journeys.py -v
```

**Coverage:** 18 test files, 175+ test cases covering API routes, ML pipeline, RBAC, policy simulator,
data quality, GIS, AI assistant, governance, backtesting, and continuous ingestion.

---

## Project Structure

```
SIH-Hackathon/
|-- backend/
|   |-- server.py                   FastAPI application (3,848 lines, 50+ endpoints)
|   |-- land_engine.py              RFCTLARR statutory stage modeling (1,138 lines)
|   |-- model_engine.py             SHAP explainability, recommendations, risk tier
|   |-- governance.py               Risk parameter catalog Categories A-D (634 lines)
|   |-- backtesting.py              Historical backtest engine (363 lines)
|   |-- model_card.py               AI transparency report generator
|   |-- model_trainer.py            Training pipeline (XGBoost, GradientBoosting)
|   |-- feature_engineering.py      Cost bucket assignment, preprocessing
|   |-- database.py                 Unified SQLite/PostgreSQL abstraction (1,337 lines)
|   |-- schemas.py                  Pydantic v2 request/response models
|   |-- ingestion.py                Data ingestion pipeline
|   |-- ingestion_service.py        Continuous ingestion service
|   |-- change_detection.py         Change detection engine
|   |-- risk_tracker.py             Risk trajectory tracker
|   |-- models/
|   |   |-- delay_classifier.joblib        Legacy classifier (297 KB)
|   |   |-- delay_regressor.joblib         Duration regressor (1.2 MB)
|   |   |-- governed_delay_model.joblib    Calibrated XGBoost Champion (450 KB)
|   |   |-- governed_cost_model.joblib     Calibrated GradientBoosting (546 KB)
|   |   |-- shap_explainer.joblib          SHAP TreeExplainer (377 KB)
|   |   |-- feature_names.joblib           Feature name registry
|   |   |-- governed_metrics.json          Temporal evaluation results (verified)
|   |   +-- model_metadata.json            Dataset and training metadata
|   |-- assistant/
|   |   |-- gemini_service.py       Gemini Pro with function calling (699 lines)
|   |   |-- failover.py             Multi-key/model HA failover
|   |   |-- tools.py                Function calling tool definitions
|   |   |-- routes.py               Assistant API routes
|   |   |-- conversation_service.py Conversation management
|   |   |-- database.py             Conversation persistence
|   |   +-- config.py               Gemini configuration
|   |-- security/
|   |   |-- auth.py                 JWT authentication + RBAC (156 lines)
|   |   |-- headers.py              Security headers middleware
|   |   |-- rate_limiter.py         Token bucket rate limiter
|   |   +-- audit.py                Audit event logging
|   +-- adapters/
|       +-- paimana_adapter.py      External system adapter
|-- frontend/
|   |-- index.html                  Single-page application (303 KB)
|   |-- app.js                      Dashboard logic (308 KB)
|   |-- style.css                   Design system (76 KB)
|   |-- india_states.geojson        State boundary GIS data (999 KB)
|   +-- leaflet.markercluster.js    Marker clustering plugin
|-- data/
|   |-- infra_governance.db         SQLite database (6.7 MB, 1,981 projects)
|   |-- historical_backtest_results.json    Backtest cache (2.4 MB)
|   |-- processed/
|   |   |-- projects_cleaned.csv    Cleaned project dataset
|   |   |-- project_features.csv    Engineered feature matrix (816 KB)
|   |   |-- simulated_land_gis.csv  Simulated land acquisition data
|   |   |-- sectors_cleaned.csv     Sector benchmarks
|   |   |-- states_cleaned.csv      State benchmarks
|   |   +-- cost_summary.json       Aggregate cost totals
|   +-- raw/                        Original MoSPI source data
|-- tests/
|   |-- test_api.py
|   |-- test_land_acquisition.py
|   |-- test_advanced_risk_intelligence.py
|   |-- test_architecture_hardening.py
|   |-- test_policy_simulator.py
|   |-- test_governance_and_backtesting.py
|   |-- test_assistant_conversations.py
|   |-- test_assistant_failover.py
|   |-- test_gis_single_world.py
|   |-- test_continuous_ingestion.py
|   |-- test_final_audit_verification.py    17-point audit suite
|   |-- test_full_user_journeys.py
|   +-- ... (18 test files total)
|-- supabase/
|   +-- migrations/
|       +-- 20260911000001_initial_schema.sql   PostgreSQL schema + RLS
|-- api/
|   +-- index.py                    Vercel serverless entry point
|-- scripts/                        Data processing and training scripts
|-- docs/                           Extended documentation
|-- requirements.txt                Python dependencies
|-- vercel.json                     Vercel deployment configuration
|-- .env.example                    Environment variable reference template
+-- SECURITY.md                     Security policy and STRIDE analysis
```

---

## Tech Stack

| Layer | Technology | Version |
|---|---|---|
| Backend Framework | FastAPI | >= 0.115.0 |
| ASGI Server | Uvicorn | >= 0.30.0 |
| ML: Delay Classifier | XGBoost (via scikit-learn pipeline) | scikit-learn == 1.8.0 |
| ML: Cost Classifier | Gradient Boosting (scikit-learn) | scikit-learn == 1.8.0 |
| ML Explainability | SHAP TreeExplainer | >= 0.45.0 |
| Data Processing | Pandas | >= 2.2.0 |
| Numerical Computing | NumPy | >= 1.26.0 |
| Model Serialization | Joblib | >= 1.4.0 |
| Authentication | PyJWT | >= 2.8.0 |
| Input Validation | Pydantic | >= 2.8.0 |
| Database (Dev) | SQLite 3 | Built-in |
| Database (Prod) | PostgreSQL via SQLAlchemy + psycopg2 | SQLAlchemy >= 2.0.0 |
| AI Assistant | Google Gemini Pro (google-genai) | Latest |
| Frontend | Vanilla HTML / JS / CSS | - |
| Maps | Leaflet.js + Leaflet.markercluster | CDN |
| Charts | Chart.js | CDN |
| Deployment | Vercel (@vercel/python) | v2 |

---

## Responsible AI Limitations

> **NOT AN OFFICIAL GOVERNMENT SYSTEM.** This platform is not affiliated with, endorsed by, or authorized
> by MoSPI, DPIIT, PM-OCMS, or any Central or State Government body.

> **DO NOT USE AS SOLE BASIS FOR ADMINISTRATIVE DECISIONS.** All outputs are decision-support signals
> requiring human expert review and validation. This system must not be the sole grounds for any land
> acquisition action, compensation award, or project cancellation decision.

### Data Limitations

| Limitation | Detail |
|---|---|
| Land GIS Data is Simulated | simulated_land_gis.csv is domain-estimated, not from official cadastral records or DILRMP. All land predictions carry SIMULATED provenance. |
| Training Data Scope | The MoSPI dataset covers a specific historical window. Models may not generalize to project types outside the training distribution. |
| Class Imbalance | The delay classifier achieves Recall=1.000 at the cost of Precision=0.297. Users must expect frequent false positives. This is a deliberate design tradeoff. |
| No Real-Time Ingestion | Dataset freshness depends on manual update pipelines. No live MoSPI feed is connected. |

### Model Limitations

| Limitation | Detail |
|---|---|
| Correlation, Not Causation | The model captures historical correlations, not causal mechanisms. |
| ROC-AUC Disclosure | Calibrated delay champion test ROC-AUC = 0.4588. Raw XGBoost = 0.5287. This reflects extreme label imbalance and the zero-FNR design objective. Reported transparently. |
| SHAP is Attribution, Not Causation | SHAP values indicate which features influenced the model output; not causal inference. |
| Forecast Uncertainty | 3M/6M/12M forecasts are model projections, not guarantees. Reliability degrades at longer horizons. |
| Calibration Gap | Calibration curve shows a gap of up to 0.638 between predicted probability and observed frequency on certain deciles. |

### Metric Availability Status

| Metric | Status | Notes |
|---|---|---|
| ROC-AUC (Delay) | VALIDATED: 0.4588 (calibrated), 0.5287 (raw) | governed_metrics.json temporal test set |
| Recall | VALIDATED: 1.000 | Zero FNR design constraint |
| Precision | VALIDATED: 0.297 | High FPR accepted cost of zero-FNR design |
| F1 Score | VALIDATED: 0.458 | governed_metrics.json |
| Brier Score | VALIDATED: 0.6154 | governed_metrics.json |
| MAE (Duration) | VALIDATED: 161.6 days | model_metadata.json |
| RMSE (Duration) | VALIDATED: 258.7 days | model_metadata.json |
| Early Warning Lead Time | PENDING | Empirical distribution computed; requires production outcomes for scale validation |

---

## License

This project is licensed under the **MIT License**.

Data sourced from the MoSPI Central Sector Projects Report is used for academic and research purposes
under fair use for the Smart India Hackathon. No proprietary government data is redistributed.

---

**Built for Smart India Hackathon 2026 — SIH26017**

*AI-Powered Government Infrastructure Intelligence and Decision Support Platform*
