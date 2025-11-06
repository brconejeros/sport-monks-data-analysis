"""
Database connector utilities for Streamlit
"""

import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool
import streamlit as st
from typing import Dict, Any, Optional


@st.cache_resource
def get_connection():
    """
    Get database connection (cached)

    Returns:
        SQLAlchemy engine
    """
    database_url = os.getenv('DATABASE_URL')

    if not database_url:
        raise ValueError("DATABASE_URL not found in environment variables")

    engine = create_engine(
        database_url,
        poolclass=NullPool,  # No connection pooling for Streamlit
        echo=False
    )

    return engine


def query_data(query: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    """
    Execute SQL query and return DataFrame

    Args:
        query: SQL query string
        params: Optional parameters dict

    Returns:
        pandas DataFrame with results
    """
    engine = get_connection()

    try:
        if params:
            df = pd.read_sql(text(query), engine, params=params)
        else:
            df = pd.read_sql(text(query), engine)
        return df
    except Exception as e:
        st.error(f"Database query error: {e}")
        return pd.DataFrame()


def execute_query(query: str, params: Optional[Dict[str, Any]] = None) -> bool:
    """
    Execute SQL query (INSERT, UPDATE, DELETE)

    Args:
        query: SQL query string
        params: Optional parameters dict

    Returns:
        True if successful
    """
    engine = get_connection()

    try:
        with engine.begin() as conn:
            if params:
                conn.execute(text(query), params)
            else:
                conn.execute(text(query))
        return True
    except Exception as e:
        st.error(f"Database execution error: {e}")
        return False


def test_connection() -> bool:
    """
    Test database connection

    Returns:
        True if connection successful
    """
    try:
        engine = get_connection()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        return False
