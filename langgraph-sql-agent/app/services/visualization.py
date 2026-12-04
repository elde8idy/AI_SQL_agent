
"""Choose and build a chart for SQL query results.

Automatic selection uses the first label column as X and the first numeric
column as Y. Date-based X columns use a line chart; other columns use a bar.

Users can explicitly request a line, bar, or pie chart. The requested type
is respected whenever the result has suitable X and Y columns.

Chart limits are separate from the SQL executor's result limit. They keep
visualizations readable without restricting the underlying table.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


MAX_CHART_ROWS = {
    "bar": 40,
    "line": 120,
    "pie": 12,
}

CHART_TYPES = ("auto", "line", "bar", "pie")


@dataclass(frozen=True)
class ChartResult:
    """Represent a chart or explain why one could not be created."""

    figure: go.Figure | None = None
    reason: str | None = None


def numeric_columns(rows: pd.DataFrame) -> list[str]:
    """Return columns containing numeric data."""
    return [
        column
        for column in rows.columns
        if pd.api.types.is_numeric_dtype(rows[column])
    ]


def label_columns(rows: pd.DataFrame) -> list[str]:
    """Return columns that can be used as chart labels."""
    numeric = set(numeric_columns(rows))

    return [
        column
        for column in rows.columns
        if column not in numeric
    ]


def is_date_column(rows: pd.DataFrame, name: str) -> bool:
    """Check whether a column contains datetime or date values.

    PostgreSQL date values may arrive as Python date objects stored
    in a Pandas object column, so checking the dtype alone is insufficient.
    """
    series = rows[name]

    if pd.api.types.is_datetime64_any_dtype(series):
        return True

    sample = series.dropna().head(5)

    return bool(
        len(sample)
        and all(isinstance(value, (date, datetime)) for value in sample)
    )


def chart_columns(
    rows: pd.DataFrame,
) -> tuple[str | None, str | None]:
    """Select the first label column for X and numeric column for Y."""
    if len(rows) < 2:
        return None, None

    labels = label_columns(rows)
    numeric = numeric_columns(rows)

    if not labels or not numeric:
        return None, None

    return labels[0], numeric[0]


def resolve_chart_type(rows: pd.DataFrame, chart_type: str) -> str:
    """Resolve the requested chart type or choose one automatically."""
    if chart_type not in CHART_TYPES:
        chart_type = "auto"

    if chart_type != "auto":
        return chart_type

    x_column, _ = chart_columns(rows)

    if x_column and is_date_column(rows, x_column):
        return "line"

    return "bar"


def chart_for(
    rows: pd.DataFrame,
    chart_type: str = "auto",
) -> ChartResult:
    """Build a chart or return the reason no chart was created."""
    if len(rows) < 2:
        return ChartResult(
            reason="At least two rows are required to create a chart."
        )

    x_column, y_column = chart_columns(rows)

    if x_column is None or y_column is None:
        return ChartResult(
            reason="The result needs a label column and a numeric column."
        )

    kind = resolve_chart_type(rows, chart_type)

    # Negative values cannot be represented meaningfully in a pie chart.
    if kind == "pie" and (rows[y_column] < 0).any():
        kind = "bar"

    row_limit = MAX_CHART_ROWS[kind]

    if len(rows) > row_limit:
        return ChartResult(
            reason=(
                f"{len(rows)} rows exceed the {row_limit}-row limit "
                f"for a {kind} chart. The table is shown instead."
            )
        )

    if kind == "pie":
        figure = px.pie(
            rows,
            names=x_column,
            values=y_column,
        )

    elif kind == "line":
        frame = rows

        if is_date_column(rows, x_column):
            frame = rows.assign(
                **{x_column: pd.to_datetime(rows[x_column])}
            )

        figure = px.line(
            frame,
            x=x_column,
            y=y_column,
            markers=True,
        )

    else:
        figure = px.bar(
            rows,
            x=x_column,
            y=y_column,
            text_auto=".3s",
        )

    return ChartResult(figure=figure)


def build_chart(
    rows: pd.DataFrame,
    chart_type: str = "auto",
) -> go.Figure | None:
    """Return only the chart figure for backward compatibility."""
    return chart_for(rows, chart_type).figure
