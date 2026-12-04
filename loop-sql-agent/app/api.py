from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.agent.agent import answer_question
from app.database.connection import ping
from app.database.executor import QueryRejected


app = FastAPI(title="AI data analyst", version="0.1.0")

# The HTML screen, served from the same origin as the API so the page can call
# /ask without CORS and without a second server.
INDEX = Path(__file__).resolve().parents[1] / "frontend" / "index.html"


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)

class AskResponse(BaseModel):
    question: str
    sql: str
    columns: list[str]
    rows: list[dict]
    row_count: int
    attempts: int


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """The screen. The API docs stay at /docs."""
    return FileResponse(INDEX)


@app.get("/health")
def health()-> dict:
    """True when Postgres answers, so a deploy or a demo can check first."""
    return {"database": ping()}



@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Ask a question first.")

    try:
        answer = answer_question(question)
    except QueryRejected as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail=f"Could not answer that: {error}") from error

    records = (
        answer.rows.astype(object).where(pd.notna(answer.rows), None).to_dict(orient="records")
    )
    return AskResponse(
        question=answer.question,
        sql=answer.sql,
        columns=list(answer.rows.columns),
        rows=records,
        row_count=len(answer.rows),
        attempts=answer.attempts,
    )
