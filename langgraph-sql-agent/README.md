# AI SQL Agent: LangGraph

An AI-powered data analyst that allows users to query PostgreSQL databases using natural language.

Instead of writing SQL manually, users can ask questions in plain English. The agent uses a Groq language model to generate SQL queries, validates them, executes them against the database, and presents the results in structured tables and visual charts.

Built with **LangGraph**, the system uses a state-driven workflow to manage SQL generation, validation, execution, and automatic error recovery.

This repository also includes a separate `loop-sql-agent` implementation, which solves the same problem using a traditional Python control loop, allowing both approaches to be compared.

## Features

- **Natural Language to SQL:** Convert plain-English questions into executable PostgreSQL queries.
- **LangGraph Workflow:** Manage the agent's execution through a structured graph of specialized nodes.
- **SQL Validation:** Validate generated queries before execution.
- **Automatic Error Recovery:** Retry failed queries using previous SQL and error feedback.
- **PostgreSQL Integration:** Retrieve live data from a PostgreSQL database.
- **Data Visualization:** Automatically generate charts based on query results.
- **FastAPI Backend:** Expose the agent through REST API endpoints.
- **Interactive Web Interface:** Submit questions and explore query results through a browser.
- **Execution Safety:** Use read-only database transactions, statement timeouts, and result limits.

## How It Works

The agent follows a graph-based workflow consisting of four main nodes:

1. **generate_sql:** Receives the user's question and database schema, then generates an SQL query using the Groq LLM.
2. **validate:** Checks that the generated query is a single read-only SQL statement.
3. **execute:** Runs the validated query against PostgreSQL and stores the returned results.
4. **repair:** Captures validation or execution errors and provides feedback to the model to generate a corrected query.

LangGraph manages the transitions between nodes using conditional edges. If a query fails, the workflow routes back for another generation attempt.

The retry mechanism is limited to `MAX_ATTEMPTS = 2` to prevent endless execution loops.

### Workflow Diagram

![LangGraph Workflow](docs/langgraph-workflow.png)

## Shared State

LangGraph passes a shared state between nodes, allowing each node to access the information it needs and return only the fields it updates.

| Field | Description |
|---|---|
| `question` | Original question provided by the user |
| `sql` | Currently generated SQL query |
| `previous_sql` | Previous SQL query that failed |
| `rows` | Query results stored as a Pandas DataFrame |
| `error` | Error returned during validation or execution |
| `feedback` | Error details provided to the model during retry |
| `attempts` | Number of SQL generation attempts |

## Project Structure

```text
langgraph-sql-agent/
├── app/
│   ├── agent/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   ├── prompts.py
│   │   └── state.py
│   ├── database/
│   │   ├── connection.py
│   │   ├── executor.py
│   │   └── schema.py
│   ├── services/
│   │   └── visualization.py
│   ├── api.py
│   ├── config.py
│   └── main.py
├── data/
│   ├── load_data.py
│   └── seed.sql
├── docs/
│   └── langgraph-workflow.png
├── frontend/
│   └── index.html
├── scripts/
│   └── draw_graph.py
├── .env.example
├── requirements.txt
└── README.md
```

## Main Components

| File | Responsibility |
|---|---|
| `graph.py` | Defines and compiles the LangGraph workflow, conditional routing, and retry mechanism |
| `nodes.py` | Implements SQL generation, validation, execution, and repair logic |
| `state.py` | Defines the shared state used throughout the workflow |
| `prompts.py` | Builds LLM prompts using the user's question, database schema, and retry feedback |
| `connection.py` | Handles PostgreSQL connections and database availability checks |
| `schema.py` | Retrieves database tables and columns and converts the schema into prompt-friendly text |
| `executor.py` | Validates read-only SQL queries, executes them with statement timeouts, and limits returned rows |
| `visualization.py` | Selects and generates charts based on query result structure |
| `api.py` | Provides FastAPI endpoints and serves the frontend |
| `main.py` | Provides a command-line interface for running the agent |

## Requirements

- Python 3.11 or higher
- PostgreSQL
- Groq API key

## Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/elde8idy/AI_SQL_agent
cd AI_SQL_agent/langgraph-sql-agent
```

### 2. Install Dependencies

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and configure the required credentials:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/company
GROQ_API_KEY=your_groq_api_key
MODEL=openai/gpt-oss-120b
```

### 4. Prepare the Database

Create a PostgreSQL database named `company`, then load the sample data:

```powershell
python data/load_data.py
```

## Running the Application

### Command-Line Interface

```powershell
python -m app.main "top 5 customers by total spending"
```

If no question is provided, the application prompts the user to enter one.

The CLI displays the generated SQL, query results, and selected chart type.

### Web Application

Start the FastAPI server:

```powershell
uvicorn app.api:app --reload
```

Open the application in your browser:

```text
http://127.0.0.1:8000
```

### API Endpoints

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

## Generate the Workflow Diagram

The workflow diagram is generated directly from the compiled LangGraph structure.

To regenerate it after modifying the graph:

```powershell
python scripts/draw_graph.py
```

The generated image is saved to:

```text
docs/langgraph-workflow.png
```

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| LLM | Groq |
| AI Framework | LangGraph |
| Database | PostgreSQL |
| Data Processing | Pandas |
| Backend | FastAPI |
| Visualization | Plotly |
| Configuration | Environment Variables |
| Version Control | Git & GitHub |