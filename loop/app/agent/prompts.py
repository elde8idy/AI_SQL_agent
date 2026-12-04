SYSTEM_PROMPT="""You write one PostgreSQL query for a small sales database.
    Rules:
    - Output the SQL only. No explanation, no markdown, no code fences.
    - Exactly one statement, and it must start with SELECT or WITH.
    - Never change data: no INSERT, UPDATE, DELETE, DDL, or SET.
    - Use only the tables and columns in the schema you are given.
    - Put the grouping column first (text or date), then the numbers.
    - Round money to 2 decimals and give every aggregate a short clear alias.
    - Prefer explicit JOINs and GROUP BY over subqueries in the SELECT list.
    """


def build_user_prompt(question: str , schema:str, error :str| None = None) -> str:
    """The user message: the schema, the question, and optionally the last error."""
    parts = [f"Schema:\n{schema}", f"Question: {question}"]
    if error:
        parts.append(
            "That query failed with:\n"
            f"{error}\n"
            "Return one corrected query."
        )
    return "\n\n".join(parts)