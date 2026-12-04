
"""Command-line entry point for the AI SQL Agent."""

import sys

from app.agent.graph import answer_question
from app.config import ConfigError, get_settings
from app.database.connection import ping
from app.database.schema import schema_text
from app.services.visualization import build_chart


def check_readiness() -> bool:
    """Verify that the application and database are ready to run."""
    try:
        get_settings()
    except ConfigError as error:
        print(f"Configuration error: {error}")
        return False

    if not ping():
        print("PostgreSQL is unavailable. Start it with: docker start nv-pg")
        return False

    if not schema_text():
        print("No database tables found. Run: python data/load_data.py")
        return False

    return True


def display_answer(answer) -> None:
    """Print the SQL query, result table, and chart information."""
    print(f"\nSQL (attempt {answer.attempts}):\n{answer.sql}\n")

    if answer.rows.empty:
        print("No rows returned.")
        return

    print(answer.rows.to_string(index=False))

    figure = build_chart(answer.rows)

    if figure is None:
        print("\nChart: Not available for this result. Showing the table instead.")
        return

    chart_type = figure.data[0].type
    print(f"\nChart: {chart_type} ({len(answer.rows)} rows).")


def main(argv: list[str]) -> int:
    """Run the SQL agent from the command line."""
    if not check_readiness():
        return 1

    question = " ".join(argv).strip()

    if not question:
        question = input("Question: ").strip()

    if not question:
        print("No question provided.")
        return 2

    try:
        answer = answer_question(question)
    except Exception as error:
        print(f"Could not answer the question: {error}")
        return 1

    display_answer(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
