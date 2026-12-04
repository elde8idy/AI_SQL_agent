from dataclasses import dataclass

import pandas as pd
from groq import Groq
from app.agent.prompts import SYSTEM_PROMPT, build_user_prompt
from app.config import get_settings
from app.database.executor import clean_sql,run_query
from app.database.schema import schema_text

_client: Groq | None = None


@dataclass
class Answer:
    """What one question produced: the SQL, the rows, and how many tries."""
    question: str
    sql: str
    rows: pd.DataFrame
    attempts: int


def _groq()-> Groq:
    """One client for the whole process, created on first use."""
    global _client
    if _client is None:
        _client = Groq(api_key=get_settings().groq_api_key)
    return _client

def question_to_sql(question:str, error :str | None =None)->str:
    """Ask the model for one query. Returns cleaned SQL text, not checked yet."""
    settings = get_settings()
    completion = _groq().chat.completions.create(
        model  = settings.model,
        temperature= 0,
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content" : build_user_prompt(question,schema_text(),error),

            },
        ])
    return clean_sql(completion.choices[0].message.content or "")


def answer_question(question: str) -> Answer:
    """The one function the UI and the API both call."""
    sql = question_to_sql(question)

    try:
        return Answer(question=question, sql=sql, rows=run_query(sql), attempts=1)
    except Exception as error:
        # One retry, with the database's own message as the hint.
        sql = question_to_sql(question, error=str(error))
        return Answer(question=question, sql=sql, rows=run_query(sql), attempts=2)
