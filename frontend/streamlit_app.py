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
from app.services.visualization import chart_for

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
            # The answer is kept in session state because Streamlit reruns this
            # whole file on every widget interaction: without this, changing the
            # chart type below would throw the answer away and show a blank page.
            st.session_state["answer"] = answer_question(question)
        except Exception as error:
            st.session_state.pop("answer", None)
            st.error(f"Could not answer that: {error}")
            st.stop()

answer = st.session_state.get("answer")

if answer is not None:
    st.code(answer.sql, language="sql")

    if answer.rows.empty:
        st.info("That query returned no rows.")
    else:
        st.dataframe(answer.rows, hide_index=True)

        chart_type = st.radio(
            "Chart type",
            options=["auto", "line", "bar", "pie"],
            horizontal=True,
            key="chart_type",
        )

        chart = chart_for(answer.rows, chart_type)
        if chart.figure is None:
            st.caption(chart.reason)
        else:
            st.plotly_chart(chart.figure)

        st.caption(f"{len(answer.rows)} rows, {answer.attempts} attempt(s) to get the SQL right.")
