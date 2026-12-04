"""The four nodes that power the SQL agent.

Each node has one responsibility: read the current state, perform one task,
and return only the fields it needs to update.

Nodes do not call each other or control the workflow. The graph defines
execution order and routing through its edges in graph.py.
"""

from groq import Groq

from app.agent.prompts import SYSTEM_PROMPT, build_user_prompt
from app.agent.state import AgentState
from app.config import get_settings
from app.database.executor import QueryRejected, clean_sql, run_query, validate
from app.database.schema import schema_text


_client: Groq | None = None


def _groq() -> Groq:
    """Return a shared Groq client, creating it on first use."""
    global _client

    if _client is None:
        _client = Groq(api_key=get_settings().groq_api_key)

    return _client


def generate_sql(state: AgentState) -> dict:
    """Generate a SQL query or correct the previous failed query.

    The first attempt uses the database schema and user question.
    On retries, the previous SQL and its error are included in the prompt
    to help the model identify and fix the problem.

    After generating a new query, previous error information is cleared.
    """
    completion = _groq().chat.completions.create(
        model=get_settings().model,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": build_user_prompt(
                    question=state["question"],
                    schema=schema_text(),
                    previous_sql=state.get("previous_sql"),
                    error=state.get("feedback"),
                ),
            },
        ],
    )

    content = completion.choices[0].message.content

    if not content or not content.strip():
        raise ValueError("The model returned an empty SQL query.")

    return {
        "sql": clean_sql(content),
        "attempts": state.get("attempts", 0) + 1,
        "error": None,
        "feedback": None,
    }


def validate_sql(state: AgentState) -> dict:
    """Validate the generated SQL before allowing database execution.

    If validation fails, store the error in the state so the graph
    can route the query to the repair node.
    """
    try:
        return {
            "sql": validate(state["sql"]),
        }

    except QueryRejected as error:
        return {
            "error": error,
        }


def execute_sql(state: AgentState) -> dict:
    """Execute the validated SQL query and return its results.

    If execution fails, store the exception in the state so the graph
    can route the query to the repair node.
    """
    try:
        return {
            "rows": run_query(state["sql"]),
        }

    except Exception as error:
        return {
            "error": error,
        }


def repair(state: AgentState) -> dict:
    """Prepare the state for another SQL generation attempt.

    Save the failed SQL and its error message so generate_sql
    can use them as context when asking the model for a correction.
    """
    error = state.get("error")

    if error is None:
        raise ValueError("Repair was called without an error.")

    return {
        "previous_sql": state.get("sql"),
        "sql": "",
        "feedback": str(error),
    }