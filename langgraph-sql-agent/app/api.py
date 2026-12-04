
"""FastAPI application for the AI SQL Agent."""

from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.agent.graph import answer_question
from app.database.connection import ping
from app.database.executor import QueryRejected


app = FastAPI(
    title="AI Data Analyst",
    version="0.1.0",
)

# Serve the frontend from the same origin as the API.
INDEX = Path(__file__).resolve().parents[1] / "frontend" / "index.html"


class AskRequest(BaseModel):
    """Validate the question received from the client."""

    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
    )


class AskResponse(BaseModel):
    """Define the response returned after answering a question."""

    question: str
    sql: str
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    attempts: int


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Serve the frontend application."""
    if not INDEX.is_file():
        raise HTTPException(
            status_code=404,
            detail="Frontend file not found.",
        )

    return FileResponse(INDEX)


@app.get("/health")
def health() -> dict[str, bool]:
    """Check whether PostgreSQL is reachable."""
    database_available = ping()

    return {"database": database_available}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    """Run the SQL agent and return the query results."""
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Ask a question first.",
        )

    try:
        answer = answer_question(question)

    except QueryRejected as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Could not answer that: {error}",
        ) from error

    # Convert missing Pandas values to None for valid JSON serialization.
    records = (
        answer.rows.astype(object)
        .where(pd.notna(answer.rows), None)
        .to_dict(orient="records")
    )

    return AskResponse(
        question=answer.question,
        sql=answer.sql,
        columns=list(answer.rows.columns),
        rows=records,
        row_count=len(records),
        attempts=answer.attempts,
    )
