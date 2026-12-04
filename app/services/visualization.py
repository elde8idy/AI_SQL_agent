"""Choose a chart for a result table, and build it.

The chart rule is deliberately dumb and predictable: the first non-numeric
column is the x axis, the first numeric column is the y axis, a date x axis
gets a line, anything else gets a bar. If the shape does not fit, no chart is
drawn and the table is the answer. A wrong chart is worse than no chart.
"""

from __future__ import annotations

from datetime import date, datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Above this many rows a bar chart is a wall of ink, so the table wins.
MAX_CHART_ROWS = 40


def numeric_columns(rows: pd.DataFrame) -> list[str]:
    return [name for name in rows.columns if pd.api.types.is_numeric_dtype(rows[name])]


def label_columns(rows: pd.DataFrame) -> list[str]:
    numbers = numeric_columns(rows)
    return [name for name in rows.columns if name not in numbers]


def is_date_column(rows: pd.DataFrame, name: str) -> bool:
    """True for a real datetime column, or one psycopg filled with date objects.

    psycopg returns Postgres dates as datetime.date, which pandas keeps as
    object dtype, so the dtype check alone would miss every date column.
    """
    series = rows[name]
    if pd.api.types.is_datetime64_any_dtype(series):
        return True
    sample = series.dropna().head(5)
    return len(sample) > 0 and all(isinstance(value, (date, datetime)) for value in sample)


def chart_columns(rows: pd.DataFrame) -> tuple[str | None, str | None]:
    """The (x, y) columns to chart, or (None, None) when no chart fits."""
    if len(rows) < 2 or len(rows) > MAX_CHART_ROWS:
        return None, None
    numbers = numeric_columns(rows)
    labels = label_columns(rows)
    if not numbers or not labels:
        return None, None
    return labels[0], numbers[0]


def build_chart(rows: pd.DataFrame) -> go.Figure | None:
    """A bar or line figure for this table, or None when it does not fit."""
    x, y = chart_columns(rows)
    if x is None or y is None:
        return None

    if is_date_column(rows, x):
        dated = rows.assign(**{x: pd.to_datetime(rows[x])})
        return px.line(dated, x=x, y=y, markers=True)

    return px.bar(rows, x=x, y=y, text_auto=".3s")