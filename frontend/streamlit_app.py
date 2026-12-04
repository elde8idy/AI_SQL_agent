"""The screen: ask a question, see the SQL, the table and a chart.

Run it from the project root:

    streamlit run frontend/streamlit_app.py

Nothing in this file talks to Postgres or to the model directly. It calls
answer_question() and draws what comes back, which is why the API can show the
same answers without a second copy of the logic.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Lets "streamlit run frontend/streamlit_app.py" import the app package even
# when the process starts outside the project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agent.agent import answer_question
from app.config import ConfigError, get_settings
from app.database.connection import ping
from app.database.schema import schema_text, table_names
from app.services.visualization import build_chart

st.set_page_config(page_title="Ask the company data", page_icon="📊", layout="wide")


def startup_problems() -> list[str]:
    """Everything wrong before the first question, in plain sentences."""
    try:
        get_settings()
    except ConfigError as error:
        return [str(error)]

    if not ping():
        return [
            "Postgres did not answer. Is the container running? "
            "Try: docker start nv-pg"
        ]

    if not schema_text():
        return ["The database is empty. Run: python data/load_data.py"]

    return []


st.title("Ask the company data")
st.caption("A question in, a SQL query, a table and a chart out.")

problems = startup_problems()
if problems:
    for problem in problems:
        st.error(problem)
    st.stop()

with st.sidebar:
    st.write("Tables in this database")
    for name in table_names():
        st.write(f"- {name}")
    st.caption("The model is told these tables and their columns on every question.")

question = st.text_input(
    "Your question",
    placeholder="Which 5 products made the most money last quarter?",
)

if st.button("Run", type="primary") and question.strip():
    with st.spinner("Writing the query..."):
        try:
            answer = answer_question(question)
        except Exception as error:
            st.error(f"Could not answer that: {error}")
            st.stop()

    st.code(answer.sql, language="sql")

    if answer.rows.empty:
        st.info("That query returned no rows.")
        st.stop()

    st.dataframe(answer.rows, hide_index=True)

    figure = build_chart(answer.rows)
    if figure is None:
        st.caption("No chart for this shape of result. The table is the answer.")
    else:
        st.plotly_chart(figure)

    st.caption(f"{len(answer.rows)} rows, {answer.attempts} attempt(s) to get the SQL right.")
