
import sys

from app.agent.agent import answer_question
from app.config import ConfigError, get_settings
from app.database.connection import ping
from app.database.schema import schema_text
from app.services.visualization import build_chart


def main(argv: list[str]) -> int:
    try:
        get_settings()
    except ConfigError as error:
        print(error)
        return 1

    if not ping():
        print("Postgres did not answer. Start it: docker start nv-pg")
        return 1
    if not schema_text():
        print("The database has no tables. Run: python data/load_data.py")
        return 1

    question = " ".join(argv).strip()
    if not question:
        question = input("Question: ").strip()
    if not question:
        print("No question given.")
        return 2

    try:
        answer = answer_question(question)
    except Exception as error:
        print(f"Could not answer that: {error}")
        return 1

    print(f"\nSQL (attempt {answer.attempts}):\n{answer.sql}\n")

    if answer.rows.empty:
        print("No rows.")
        return 0

    print(answer.rows.to_string(index=False))

    figure = build_chart(answer.rows)
    if figure is None:
        print("\nChart: none for this shape of result, the table is the answer.")
    else:
        print(f"\nChart: {figure.data[0].type} on {len(answer.rows)} rows.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))