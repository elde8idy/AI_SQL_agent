# AI SQL Agent — LangGraph

Ask questions in plain English and get answers from a PostgreSQL sales database. The agent uses a language model to generate SQL, validates the query before execution, and returns the results as a table and chart.

This project implements the agent using **LangGraph**. A separate version in the same repository uses a hand-written loop. Both versions share the same core components: the SQL guard, database executor, schema loader, and user interface. The main difference is how the workflow is orchestrated.

In this version, LangGraph manages each question through a state graph with four nodes, conditional routing, and a bounded retry mechanism.

## How It Works

```text
START
  |
  v
generate_sql
  |
  v
validate_sql
  |
  +---- Invalid ----> repair
  |                    |
  v                    v
execute_sql        generate_sql
  |                 (retry)
  +---- Error ------> repair
  |
  v
 END
```

### Workflow Nodes

- **generate_sql:** Sends the user's question and database schema to the language model to generate a PostgreSQL query. On retries, it also includes the previous SQL query and its error message.
- **validate_sql:** Checks the generated SQL before it reaches the database. Rejected queries are routed to the repair node.
- **execute_sql:** Executes the validated query and returns the results as a Pandas DataFrame. Database errors are passed to the repair node.
- **repair:** Saves the failed SQL query and its error message as feedback for the next generation attempt.

The retry mechanism is bounded by `MAX_ATTEMPTS = 2`, meaning the agent can generate at most two SQL queries per question. If both attempts fail, the workflow ends and the caller receives the final error.

### Shared State

All nodes communicate through a shared `AgentState` object containing seven fields:

- `question`: The original user question.
- `sql`: The current generated SQL query.
- `previous_sql`: The previously failed SQL query.
- `rows`: The query results as a Pandas DataFrame.
- `error`: The latest validation or execution exception.
- `feedback`: The error message provided to the model during a retry.
- `attempts`: The number of SQL generation attempts.

Each node returns only the state fields it needs to update. LangGraph merges those updates into the shared state.

## Project Structure

| Path | Description |
|---|---|
| `app/config.py` | Loads application settings from `.env`, including the database URL, Groq API key, and model name. |
| `app/agent/state.py` | Defines the `AgentState` TypedDict shared between graph nodes. |
| `app/agent/prompts.py` | Contains the system instructions and user prompt builder. |
| `app/agent/nodes.py` | Implements the four workflow nodes: SQL generation, validation, execution, and repair. |
| `app/agent/graph.py` | Defines the LangGraph workflow, conditional routing, retry limit, and `answer_question()` entry point. |
| `app/database/schema.py` | Reads PostgreSQL table and column metadata and formats it for the model. |
| `app/database/connection.py` | Manages PostgreSQL connections and database health checks. |
| `app/database/executor.py` | Validates and executes SQL queries using read-only transactions, statement timeouts, and a row limit. |
| `app/api.py` | Provides the FastAPI application and `/ask` endpoint. |
| `app/main.py` | Provides the command-line interface. |
| `frontend/index.html` | Web interface for submitting questions and displaying SQL, results, and charts. |
| `data/seed.sql` | Creates the sample database tables and inserts sample data. |
| `data/load_data.py` | Loads the sample data into PostgreSQL. |
| `requirements.txt` | Lists the Python dependencies. |
| `.env.example` | Provides the required environment variable names and example values. |

## Requirements

- Python 3.11 or newer
- PostgreSQL
- A database named `company`
- A Groq API key

## Setup

Clone the repository and navigate to the project directory.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file based on `.env.example` and configure your environment variables:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/company
GROQ_API_KEY=your_groq_api_key
MODEL=openai/gpt-oss-120b
```

Make sure PostgreSQL is running and the `company` database exists.

Load the sample data:

```powershell
python data/load_data.py
```

Run the data-loading script against a development database: it creates and populates the sample tables.

## Running the Agent

### Command-Line Interface

Ask a question directly from the terminal:

```powershell
python -m app.main "top 5 customers by total spending"
```

### Web Interface and API

Start the FastAPI server:

```powershell
uvicorn app.api:app --reload
```

Open the application:

- Web interface: http://localhost:8000
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## SQL Validation and Execution

The model's generated SQL is treated as untrusted input.

Before execution, the validation layer checks that the query:

- Starts with `SELECT` or `WITH`.
- Contains only one SQL statement.
- Does not contain recognized data-modification or restricted operations, such as `INSERT`, `UPDATE`, `DELETE`, `DROP`, `COPY`, `pg_read_file`, or `pg_sleep`.

The executor validates the query again before sending it to PostgreSQL. It also:

- Runs queries inside a read-only transaction.
- Applies a statement timeout.
- Wraps the query in an outer `SELECT` with a configured row limit.
- Returns the results as a Pandas DataFrame.

These checks provide multiple safeguards, but the SQL validation logic is not a complete security boundary. Database permissions should also be restricted to a read-only role.

## Testing Status

The graph has been executed from the command line against a PostgreSQL database using a valid Groq API key. A question was submitted, SQL was generated and executed, and the result was returned.

The following areas still need verification:

- The complete web interface workflow.
- The retry path after a validation or database error.
- Rejection of write queries by the SQL guard.
- Automated test coverage.

## Known Limitations

The model does not currently receive explicit business definitions for order statuses or relative date expressions.

For example, a question such as *"What was the revenue last quarter?"* may produce a plausible but incorrect result if the model interprets the date range or order-status conditions differently from the intended business rules.

For important financial results, review the generated SQL, especially its date and status filters, before relying on the returned number.