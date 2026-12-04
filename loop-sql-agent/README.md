# AI Data Analyst Agent: Python Loop

**Turn natural-language questions into SQL queries, data tables, and interactive visualizations.**

An AI-powered data analysis application that connects a PostgreSQL database to a natural-language interface. Ask a question in plain English, and the agent generates a SQL query, validates it, executes it against the database, and presents the results in a table with an interactive chart.

This implementation uses a **traditional Python control loop** to manage SQL generation, validation, execution, and error handling.

The repository also includes a separate `langgraph-sql-agent` implementation, which solves the same problem using LangGraph for workflow orchestration.

## Features

- **Natural Language to SQL:** Convert business questions into SQL queries using an LLM.
- **Schema-Aware Generation:** Provide the database schema to the model to support accurate table and column selection.
- **SQL Safety Guard:** Validate generated queries before execution and reject write operations and multiple statements.
- **Read-Only Database Execution:** Execute queries inside a PostgreSQL read-only transaction.
- **Data Processing with Pandas:** Return query results as DataFrames for further processing and display.
- **Interactive Visualizations:** Generate line, bar, and pie charts with automatic chart selection based on the result structure.
- **Multiple Interfaces:** Use the agent through a terminal, HTML interface, Streamlit app, or REST API.
- **FastAPI Backend:** Submit questions through `/ask` and check service status through `/health`.

## How It Works

The agent follows a sequential execution loop:

```text
User Question
     |
     v
LLM Generates SQL
     |
     v
SQL Safety Guard
     |
     v
PostgreSQL (Read-Only)
     |
     v
Pandas DataFrame
     |
     v
Results Table + Interactive Chart
```

The Python loop coordinates the workflow:

1. **Generate SQL:** Receives the user's question and database schema, then generates an SQL query using the Groq LLM.
2. **Validate SQL:** Checks that the generated query is a single read-only statement.
3. **Execute SQL:** Runs the validated query against PostgreSQL and retrieves the results.
4. **Handle Errors:** If validation or execution fails, captures the error and provides feedback to the model to generate a corrected query.
5. **Return Results:** Processes the query results and prepares the table and visualization.

The retry mechanism is controlled by a maximum attempt limit to prevent endless execution loops.

## Application Preview

![AI Data Analyst Agent Dashboard](screenshots/dashboard.webp)

Ask questions in natural language, inspect the generated SQL, review the returned data, and explore the results through interactive charts.

## Project Structure

```text
loop-sql-agent/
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
├── screenshots/
│   └── dashboard.webp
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
| SQL Driver | Psycopg |
| Data Processing | Pandas |
| Backend API | FastAPI |
| Frontend | HTML, JavaScript, Streamlit |
| Visualization | Plotly |
| Configuration | Python dotenv |
| Workflow | Python Control Loop |

## Getting Started

### Requirements

- Python 3.11+
- PostgreSQL 14+
- A Groq API key

### 1. Clone the Repository

```powershell
git clone https://github.com/elde8idy/AI_SQL_agent
cd AI_SQL_agent/loop-sql-agent
```

### 2. Create and Activate a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```powershell
copy .env.example .env
```

Update `.env` with your configuration:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/company
GROQ_API_KEY=your_groq_api_key
MODEL=openai/gpt-oss-120b
```

If your database password contains special characters such as `@`, `:`, `/`, or `#`, URL-encode them in the connection string.

### 5. Prepare the Database

Create a PostgreSQL database named `company`, then load the sample data:

```powershell
python data/load_data.py
```

The sample dataset contains:

- 120 customers
- 40 products
- 632 orders
- 1,264 order items

The data loader prints a revenue check after loading the dataset.

## Running the Application

Choose the interface you want to use:

| Interface | Command | URL |
|---|---|---|
| Terminal | `python -m app.main` | — |
| HTML | `python -m uvicorn app.api:app --reload` | `http://127.0.0.1:8000` |
| Streamlit | `streamlit run frontend/streamlit_app.py` | `http://localhost:8501` |
| API Documentation | Start the FastAPI server | `http://127.0.0.1:8000/docs` |

## SQL Safety

Every generated SQL query passes through multiple validation layers before reaching PostgreSQL:

1. **Read-Query Validation:** Only statements beginning with `SELECT` or `WITH` are accepted.
2. **Single-Statement Enforcement:** Multiple SQL statements are rejected.
3. **Forbidden-Operation Checks:** Write and potentially unsafe operations such as `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`, `GRANT`, `COPY`, and `pg_sleep` are blocked.
4. **Database-Level Protection:** Queries execute inside a PostgreSQL read-only transaction.
5. **Result-Size Control:** Query results are capped at 500 rows.

The database schema is also provided to the LLM, helping it generate queries based on the actual tables and columns.

## Interactive Charts

The application displays the generated SQL query, the result table, and an interactive chart.

Available chart types:

- **Auto:** Selects a chart based on the result structure.
- **Line:** Suitable for date-based trends.
- **Bar:** Suitable for comparing categories and values.
- **Pie:** Suitable for showing proportions.

Automatic chart selection uses a line chart when the x-axis contains dates and a bar chart when it contains names or categories.

The chart selector can be changed without generating the SQL query again.

To keep visualizations readable, chart-specific limits are applied:

| Chart | Maximum Rows |
|---|---:|
| Bar | 40 |
| Line | 120 |
| Pie | 12 |

Pie charts with negative values are displayed as bar charts. The query result limit and chart display limits are handled separately.

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Serves the web interface |
| `/health` | GET | Checks PostgreSQL connectivity |
| `/ask` | POST | Sends a natural-language question to the agent |

Example request:

```json
{
  "question": "What are the top 5 customers by total sales?"
}
```

The API response includes:

- Original question
- Generated SQL query
- Result columns and rows
- Number of returned rows
- Number of generation attempts