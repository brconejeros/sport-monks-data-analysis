"""
Reusable chart components
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional


def create_fixtures_chart(df: pd.DataFrame, title: str = "Fixtures Over Time"):
    """
    Create a bar chart of fixtures over time

    Args:
        df: DataFrame with 'date' and 'count' columns
        title: Chart title

    Returns:
        Plotly figure
    """
    if df.empty:
        return None

    fig = px.bar(
        df,
        x='date',
        y='count',
        title=title,
        labels={'date': 'Date', 'count': 'Number of Fixtures'},
        color='count',
        color_continuous_scale='Blues'
    )

    fig.update_layout(
        showlegend=False,
        height=400,
        xaxis_title="Date",
        yaxis_title="Fixtures"
    )

    return fig


def create_standings_chart(df: pd.DataFrame, title: str = "League Standings"):
    """
    Create a horizontal bar chart for standings

    Args:
        df: DataFrame with team names and points
        title: Chart title

    Returns:
        Plotly figure
    """
    if df.empty:
        return None

    fig = px.bar(
        df,
        y='team_name',
        x='points',
        orientation='h',
        title=title,
        labels={'team_name': 'Team', 'points': 'Points'},
        color='points',
        color_continuous_scale='Greens'
    )

    fig.update_layout(
        showlegend=False,
        height=600,
        yaxis={'categoryorder': 'total ascending'}
    )

    return fig


def create_pie_chart(df: pd.DataFrame, names_col: str, values_col: str, title: str):
    """
    Create a pie chart

    Args:
        df: DataFrame
        names_col: Column name for labels
        values_col: Column name for values
        title: Chart title

    Returns:
        Plotly figure
    """
    if df.empty:
        return None

    fig = px.pie(
        df,
        names=names_col,
        values=values_col,
        title=title
    )

    fig.update_layout(height=400)

    return fig


def create_line_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color_col: Optional[str] = None
):
    """
    Create a line chart

    Args:
        df: DataFrame
        x_col: Column for x-axis
        y_col: Column for y-axis
        title: Chart title
        color_col: Optional column for color grouping

    Returns:
        Plotly figure
    """
    if df.empty:
        return None

    if color_col:
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            color=color_col,
            title=title
        )
    else:
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            title=title
        )

    fig.update_layout(height=400)

    return fig


def create_scatter_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    size_col: Optional[str] = None,
    color_col: Optional[str] = None,
    hover_data: Optional[list] = None
):
    """
    Create a scatter plot

    Args:
        df: DataFrame
        x_col: Column for x-axis
        y_col: Column for y-axis
        title: Chart title
        size_col: Optional column for bubble size
        color_col: Optional column for color
        hover_data: Optional list of columns to show on hover

    Returns:
        Plotly figure
    """
    if df.empty:
        return None

    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        size=size_col,
        color=color_col,
        hover_data=hover_data,
        title=title
    )

    fig.update_layout(height=500)

    return fig


def create_heatmap(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    z_col: str,
    title: str
):
    """
    Create a heatmap

    Args:
        df: DataFrame
        x_col: Column for x-axis
        y_col: Column for y-axis
        z_col: Column for values (color)
        title: Chart title

    Returns:
        Plotly figure
    """
    if df.empty:
        return None

    # Pivot data for heatmap
    pivot_df = df.pivot(index=y_col, columns=x_col, values=z_col)

    fig = go.Figure(data=go.Heatmap(
        z=pivot_df.values,
        x=pivot_df.columns,
        y=pivot_df.index,
        colorscale='Blues'
    ))

    fig.update_layout(
        title=title,
        height=500
    )

    return fig
