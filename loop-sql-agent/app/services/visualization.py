"""Choose a chart for a result table, and build it.

The chart rule is deliberately dumb and predictable: the first non-numeric
column is the x axis, the first numeric column is the y axis, a date x axis
gets a line, anything else gets a bar. If the shape does not fit, no chart is
drawn and the table is the answer. A wrong chart is worse than no chart.

The user can also pick a type: "line", "bar" or "pie". Their pick is honoured
as long as the table has an x and a y column, because a chart they asked for
is never a surprise. "auto" is the rule above.

Two different limits live here and they are not the same thing: the executor
caps a result at 500 rows so a query cannot flood the screen, while the limits
below cap a *chart* so it stays readable. Bars need room per column, a time
line does not, and a pie stops making sense past a dozen slices.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# The most rows each kind of chart can show and still be readable.
MAX_CHART_ROWS = {"bar": 40, "line": 120, "pie": 12}

# The only values chart_for() accepts for chart_type.
CHART_TYPES = ("auto", "line", "bar", "pie")


@dataclass(frozen=True)
class ChartResult:
    """A figure, or the reason there is none. Never both."""

    figure: go.Figure | None = None
    reason: str | None = None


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
    """The (x, y) columns to chart, or (None, None) when the shape does not fit."""
    if len(rows) < 2:
        return None, None
    numbers = numeric_columns(rows)
    labels = label_columns(rows)
    if not numbers or not labels:
        return None, None
    return labels[0], numbers[0]


def resolve_chart_type(rows: pd.DataFrame, chart_type: str) -> str:
    """The type to actually draw: "auto" becomes "line" or "bar"."""
    if chart_type not in CHART_TYPES:
        return "bar"
    if chart_type != "auto":
        return chart_type
    x, _ = chart_columns(rows)
    if x is not None and is_date_column(rows, x):
        return "line"
    return "bar"


def chart_for(rows: pd.DataFrame, chart_type: str = "auto") -> ChartResult:
    """A figure for this table, or the reason it gets none.

    chart_type is the user's pick: "auto", "line", "bar" or "pie". Anything
    else is treated as "auto", so a bad value from a widget (or later from the
    model) can never crash the screen.
    """
    if len(rows) < 2:
        return ChartResult(reason="One row is a number, not a chart. The table is the answer.")

    x, y = chart_columns(rows)
    if x is None or y is None:
        return ChartResult(
            reason="This result has no label column and number column to chart. "
            "The table is the answer."
        )

    kind = resolve_chart_type(rows, chart_type)

    # A pie of negative numbers is not a pie, so it becomes a bar instead.
    if kind == "pie" and (rows[y] < 0).any():
        kind = "bar"

    limit = MAX_CHART_ROWS[kind]
    if len(rows) > limit:
        return ChartResult(
            reason=f"{len(rows)} rows is more than the {limit} a {kind} chart can show "
            f"and stay readable. The table is the answer."
        )

    if kind == "pie":
        return ChartResult(figure=px.pie(rows, names=x, values=y))

    if kind == "line":
        frame = rows
        if is_date_column(rows, x):
            frame = rows.assign(**{x: pd.to_datetime(rows[x])})
        return ChartResult(figure=px.line(frame, x=x, y=y, markers=True))

    return ChartResult(figure=px.bar(rows, x=x, y=y, text_auto=".3s"))


def build_chart(rows: pd.DataFrame, chart_type: str = "auto") -> go.Figure | None:
    """The old one-call form: the figure, or None. Kept so nothing breaks."""
    return chart_for(rows, chart_type).figure
