# RevCycleIQ – AI-Powered Healthcare Revenue Cycle Intelligence Platform

An end-to-end healthcare analytics platform that combines data engineering, machine learning, and Generative AI to analyze healthcare claims, identify denial risks, monitor revenue cycle performance, and provide AI-powered insights.

## Overview

RevCycleIQ is a portfolio project designed to demonstrate how data analytics and AI can support healthcare Revenue Cycle Management (RCM).

The platform works with synthetic healthcare claims data to provide insights into claim statuses, denial patterns, payer performance, outstanding accounts receivable, and potential claim denial risks.

It also includes an AI-powered healthcare billing assistant and a natural-language data analytics assistant.

**Note:** All datasets and policy documents used in this project are synthetic and intended for educational and demonstration purposes only.

## Key Features

### 1. Healthcare Claims Analytics
- Analyze 50,000 synthetic healthcare claims.
- Track total billed amounts, payments, and claim statuses.
- Filter claims by payer, facility, and claim status.
- Export filtered claim data as CSV.

### 2. Denial Management Analytics
- Analyze denial codes and denial reasons.
- Monitor appeal statuses and outcomes.
- Calculate denial and appeal overturn rates.
- Compare denial trends across payers and facilities.

### 3. Machine Learning – Claim Denial Prediction
- Train Logistic Regression and Random Forest classification models.
- Predict the probability of claim denial.
- Categorize claims into Low, Medium, and High risk levels.
- Evaluate models using Precision, Recall, F1-score, ROC-AUC, and PR-AUC.
- Experiment with classification thresholds to prioritize denial-risk recall.

### 4. AI Healthcare Billing Assistant
- Retrieval-Augmented Generation (RAG) architecture.
- Retrieve relevant information from synthetic billing and denial documents.
- Generate context-grounded answers using an LLM.
- Display retrieved source references with responses.

### 5. AI-Powered Data Analytics
- Ask questions about claims and revenue cycle data in natural language.
- Retrieve insights using predefined SQL analytics functions.
- Analyze payer denial rates, pending claims, denial reasons, and facility-level outstanding balances.

### 6. ETL Pipeline Monitoring
- Extract data from PostgreSQL.
- Transform and clean datasets using Pandas.
- Load processed datasets into CSV files.
- Validate record counts, primary keys, null values, and duplicates.
- Track pipeline execution status, processing duration, and validation results.

### 7. REST API
Built using FastAPI.

Available endpoints:
- `GET /` – Project information.
- `GET /health` – API health check.
- `POST /predict-denial` – Predict claim denial risk.

Interactive API documentation is available through `/docs`.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database | PostgreSQL, SQL |
| Machine Learning | Scikit-learn |
| Generative AI | LangChain, OpenRouter |
| RAG & Vector Database | ChromaDB, Sentence Transformers |
| API Development | FastAPI |
| Dashboard | Streamlit, Plotly |
| Data Visualization | Plotly |
| Version Control | Git, GitHub |

## Project Architecture

```text
                 Synthetic Healthcare Data
                           |
                           v
                  Python Data Pipeline
                   (Pandas / NumPy)
                           |
                           v
                      PostgreSQL
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
        SQL Analytics   ML Pipeline   ETL Monitoring
             |             |             |
             v             v             |
       AI Data Assistant  Denial Risk    |
             |            Prediction     |
             |             |             |
             +-------------+-------------+
                           |
                           v
                     FastAPI Backend
                           |
                           v
                    Streamlit Dashboard

        Synthetic Billing Documents
                    |
                    v
              Document Ingestion
                    |
                    v
             ChromaDB Vector Store
                    |
                    v
               RAG Assistant
```

## Project Structure

```text
RevCycleIQ/
│
├── app/
│   ├── main.py
│   ├── dashboard.py
│   └── pages/
│
├── data/
│   └── Generated locally (not included in Git)
│
├── docs/
│   ├── denial_policy_guide.txt
│   └── billing_workflow.txt
│
├── models/
│   ├── prepare_ml_data.py
│   ├── train_model.py
│   ├── evaluate_model.py
│   ├── threshold_analysis.py
│   └── predict_denial.py
│
├── scripts/
│   ├── generate_data.py
│   ├── etl_pipeline.py
│   ├── validate_etl.py
│   ├── analytics_queries.py
│   ├── data_assistant.py
│   ├── ai_assistant.py
│   ├── ingest_documents.py
│   └── retrieve_documents.py
│
├── sql/
│   └── revenue_cycle_analysis.sql
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Machine Learning Results

Two classification models were evaluated using a held-out test dataset.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 64.34% | 64.91% |
| Precision | 31.75% | 31.92% |
| Recall | 74.04% | 72.53% |
| F1-score | 44.44% | 44.33% |
| ROC-AUC | 72.46% | 72.73% |
| PR-AUC | 40.32% | 38.11% |

Logistic Regression was selected as the initial prediction model based on its recall, F1-score, and PR-AUC.

An experimental classification threshold of 0.35 was selected to prioritize identifying potentially denied claims.

These results are from synthetic data and do not represent validated real-world healthcare prediction performance.

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL
- Git
- OpenRouter API key for AI-powered features

### 1. Clone the repository

```bash
git clone https://github.com/vinayp2219/RevCycleIQ.git
cd RevCycleIQ
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/revcycleiq
OPENROUTER_API_KEY=YOUR_OPENROUTER_API_KEY
```

Never commit your `.env` file or expose API keys.

### 5. Generate synthetic data

```bash
python scripts/generate_data.py
```

### 6. Configure PostgreSQL

Create a PostgreSQL database named `revcycleiq` and create the required tables using the SQL schema documented in the project.

### 7. Run the ETL pipeline

```bash
python scripts/etl_pipeline.py
```

### 8. Prepare and train the ML models

```bash
python models/prepare_ml_data.py
python models/train_model.py
python models/evaluate_model.py
```

### 9. Run the FastAPI application

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

`http://127.0.0.1:8000/docs`

### 10. Launch the Streamlit dashboard

Open another terminal with the virtual environment activated:

```bash
streamlit run app/dashboard.py
```

## Future Enhancements

- Deploy the application using Docker.
- Automate ETL workflows using Apache Airflow.
- Integrate Power BI dashboards.
- Add more advanced ML models and model monitoring.
- Improve AI analytics with broader natural-language query support.
- Deploy the application to a cloud platform.

## Disclaimer

RevCycleIQ is an independent educational portfolio project. It uses synthetic data and simulated billing documents. It is not affiliated with any healthcare provider, payer, or employer. Its predictions and AI-generated responses are demonstrations, not operational, financial, clinical, or payer-policy advice.

## Author

**Vinay Pabbu**

GitHub: [@vinayp2219](https://github.com/vinayp2219)

