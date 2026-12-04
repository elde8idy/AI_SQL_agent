# AI Data Analyst Agent

**Turn natural-language questions into SQL queries, data tables, and interactive visualizations.**

An AI-powered data analysis application that connects a PostgreSQL database to a natural-language interface. Ask a question in plain English, and the agent generates a SQL query, validates it, executes it against the database, and presents the results in a table with an interactive chart.

## Key Features

- **Natural-language to SQL:** Convert business questions into SQL queries using an LLM.
- **Schema-aware generation:** Provide the database schema to the model to support accurate table and column selection.
- **SQL safety guard:** Validate generated queries before execution and reject write operations and multiple statements.
- **Read-only database execution:** Execute queries inside a PostgreSQL read-only transaction.
- **Data analysis with Pandas:** Return query results as DataFrames for further processing and display.
- **Interactive visualizations:** Generate line, bar, and pie charts, with automatic chart selection based on the result structure.
- **Multiple interfaces:** Use the agent through a terminal, HTML interface, Streamlit app, or REST API.
- **FastAPI endpoints:** Submit questions through `/ask` and check service status through `/health`.

## How It Works

```text
User Question
     |
     v
LLM generates SQL
     |
     v
SQL Safety Guard
     |
     v
PostgreSQL (Read-only)
     |
     v
Pandas DataFrame
     |
     v
Results Table + Interactive Chart
```

## Application Preview

![AI Data Analyst Agent dashboard](screenshots/dashboard.webp)

Ask a question in natural language, inspect the generated SQL, review the returned data, and explore it through an interactive chart.

## Project Structure

```text
ai_sql_agent/
├── app/
│   ├── agent/
│   │   ├── agent.py           # Question-to-SQL workflow
│   │   └── prompts.py         # System prompt, schema context, and model rules
│   ├── database/
│   │   ├── connection.py      # PostgreSQL connection and read-only transaction
│   │   ├── executor.py        # SQL validation, execution, and DataFrame results
│   │   └── schema.py          # Database schema extraction
│   ├── services/
│   │   └── visualization.py   # Chart selection and visualization data
│   ├── api.py                 # FastAPI endpoints and HTML interface
│   ├── config.py              # Environment-based configuration
│   └── main.py                # Terminal entry point
├── data/
│   ├── seed.sql               # Database schema and sample data
│   └── load_data.py           # Sample data loader
├── frontend/
│   ├── index.html             # HTML interface
│   └── streamlit_app.py       # Streamlit interface
├── .env.example
├── requirements.txt
└── README.md
```

## Tech Stack

| Area | Technologies |
|---|---|
| Language | Python |
| LLM | Groq |
| Database | PostgreSQL |
| SQL driver | Psycopg |
| Data processing | Pandas |
| Backend API | FastAPI |
| Frontend | HTML, JavaScript, Streamlit |
| Visualization | Plotly |
| Configuration | Python dotenv |

## Getting Started

### Requirements

- Python 3.11+
- PostgreSQL 14+
- A Groq API key

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd ai_sql_agent
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file:

```powershell
copy .env.example .env
```

Update `.env` with your configuration:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/company
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

If your database password contains special characters such as `@`, `:`, `/`, or `#`, URL-encode them in the connection string.

### 5. Load the sample database

```bash
python data/load_data.py
```

The sample dataset contains:

- 120 customers
- 40 products
- 632 orders
- 1,264 order items

The data loader prints a revenue check after loading the dataset. The expected Q3 2026 total revenue is **5,899,423.60 EGP**.

## Run the Application

Choose the interface you want to use:

| Interface | Command | URL |
|---|---|---|
| Terminal | `python -m app.main` | — |
| HTML | `python -m uvicorn app.api:app --reload` | `http://127.0.0.1:8000` |
| Streamlit | `streamlit run frontend/streamlit_app.py` | `http://localhost:8501` |
| API documentation | Start the FastAPI server | `http://127.0.0.1:8000/docs` |

## SQL Safety

Every generated SQL query passes through multiple validation layers before reaching PostgreSQL:

1. **Read-query validation:** Only statements beginning with `SELECT` or `WITH` are accepted.
2. **Single-statement enforcement:** Multiple SQL statements are rejected.
3. **Forbidden-operation checks:** Write and potentially unsafe operations such as `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`, `GRANT`, `COPY`, and `pg_sleep` are blocked.
4. **Database-level protection:** Queries execute inside a PostgreSQL read-only transaction.
5. **Result-size control:** Query results are capped at 500 rows.

The database schema is also provided to the LLM, helping it generate queries based on the actual tables and columns.

## Interactive Charts

The application displays the generated SQL query, the result table, and a chart.

Available chart types:

- **Auto:** Selects a chart based on the result structure.
- **Line:** Suitable for date-based trends.
- **Bar:** Suitable for comparing categories and values.
- **Pie:** Suitable for showing proportions.

Automatic chart selection uses a line chart when the x-axis contains dates and a bar chart when it contains names or categories. The chart selector can be changed without generating the SQL query again.

To keep visualizations readable, chart-specific limits are applied:

| Chart | Maximum rows |
|---|---:|
| Bar | 40 |
| Line | 120 |
| Pie | 12 |

Pie charts with negative values are displayed as bar charts. The query result limit and chart display limits are handled separately.

## Validation

The project has been tested across its main components:

- Python compilation across project files.
- Module imports and dependency coverage.
- Sample database loading on PostgreSQL 16.
- SQL execution for revenue trends, top products, empty results, and result-size limits.
- SQL guard rejection of write operations, multiple statements, unsafe functions, and prohibited operations inside CTEs.
- PostgreSQL read-only transaction enforcement.
- Automatic chart selection using real query results.
- Chart type selection and chart row limits.
- HTML chart rules across 12 test cases, aligned with the Python implementation.
- FastAPI `/ask` and `/health` response handling, including empty-question validation.

## Repository Description

AI Data Analyst Agent — Ask questions in natural language and get SQL queries, structured results, and interactive charts powered by Groq and PostgreSQL.

**Topics:** `python` `postgresql` `llm` `groq` `sql-agent` `streamlit` `fastapi` `pandas` `plotly`
