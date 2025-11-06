"""
SportMonks Data Analysis Dashboard
Main Streamlit application
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import sys

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from utils.database_connector import get_connection, query_data
from components.metrics import display_kpi_metrics
from components.charts import create_fixtures_chart, create_standings_chart

# Page config
st.set_page_config(
    page_title="SportMonks Analytics",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = datetime.now()


@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_overview_data():
    """Load overview statistics"""
    queries = {
        'leagues': "SELECT COUNT(*) as count FROM staging.leagues WHERE active = true",
        'teams': "SELECT COUNT(*) as count FROM staging.teams",
        'fixtures': "SELECT COUNT(*) as count FROM staging.fixtures",
        'fixtures_today': """
            SELECT COUNT(*) as count FROM staging.fixtures
            WHERE DATE(starting_at) = CURRENT_DATE
        """,
        'fixtures_live': """
            SELECT COUNT(*) as count FROM staging.fixtures
            WHERE status IN ('LIVE', 'HT', 'BREAK')
        """
    }

    results = {}
    for key, query in queries.items():
        df = query_data(query)
        results[key] = df['count'].iloc[0] if not df.empty else 0

    return results


@st.cache_data(ttl=300)
def load_recent_fixtures(limit=10):
    """Load recent fixtures"""
    query = """
        SELECT
            f.fixture_id,
            l.name as league_name,
            ht.name as home_team,
            at.name as away_team,
            f.home_score,
            f.away_score,
            f.starting_at,
            f.status,
            f.venue_name
        FROM staging.fixtures f
        JOIN staging.leagues l ON f.league_id = l.league_id
        JOIN staging.teams ht ON f.home_team_id = ht.team_id
        JOIN staging.teams at ON f.away_team_id = at.team_id
        WHERE f.starting_at >= CURRENT_DATE - INTERVAL '3 days'
        ORDER BY f.starting_at DESC
        LIMIT :limit
    """
    return query_data(query, {'limit': limit})


@st.cache_data(ttl=300)
def load_upcoming_fixtures(limit=10):
    """Load upcoming fixtures"""
    query = """
        SELECT
            f.fixture_id,
            l.name as league_name,
            ht.name as home_team,
            at.name as away_team,
            f.starting_at,
            f.venue_name
        FROM staging.fixtures f
        JOIN staging.leagues l ON f.league_id = l.league_id
        JOIN staging.teams ht ON f.home_team_id = ht.team_id
        JOIN staging.teams at ON f.away_team_id = at.team_id
        WHERE f.starting_at > CURRENT_TIMESTAMP
        AND f.status IN ('NS', 'SCHEDULED')
        ORDER BY f.starting_at ASC
        LIMIT :limit
    """
    return query_data(query, {'limit': limit})


@st.cache_data(ttl=300)
def load_fixtures_by_date():
    """Load fixtures count by date for chart"""
    query = """
        SELECT
            DATE(starting_at) as date,
            COUNT(*) as count
        FROM staging.fixtures
        WHERE starting_at >= CURRENT_DATE - INTERVAL '30 days'
        AND starting_at <= CURRENT_DATE + INTERVAL '7 days'
        GROUP BY DATE(starting_at)
        ORDER BY date
    """
    return query_data(query)


@st.cache_data(ttl=300)
def load_top_leagues():
    """Load leagues with most fixtures"""
    query = """
        SELECT
            l.name as league_name,
            l.country_name,
            COUNT(f.fixture_id) as fixture_count
        FROM staging.leagues l
        LEFT JOIN staging.fixtures f ON l.league_id = f.league_id
        WHERE l.active = true
        GROUP BY l.league_id, l.name, l.country_name
        HAVING COUNT(f.fixture_id) > 0
        ORDER BY fixture_count DESC
        LIMIT 10
    """
    return query_data(query)


def main():
    """Main application"""

    # Header
    st.markdown('<div class="main-header">⚽ SportMonks Analytics Dashboard</div>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/200x100/1f77b4/ffffff?text=SportMonks", use_column_width=True)
        st.title("Navigation")

        # Refresh button
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.session_state.last_refresh = datetime.now()
            st.rerun()

        st.info(f"Last refresh: {st.session_state.last_refresh.strftime('%H:%M:%S')}")

        st.markdown("---")

        # Filters
        st.subheader("Filters")
        date_range = st.date_input(
            "Date Range",
            value=(datetime.now() - timedelta(days=7), datetime.now() + timedelta(days=7)),
            key="date_range"
        )

        show_live_only = st.checkbox("Show Live Matches Only", value=False)

        st.markdown("---")

        # Quick Stats
        st.subheader("Quick Stats")
        try:
            stats = load_overview_data()
            st.metric("Active Leagues", f"{stats['leagues']:,}")
            st.metric("Teams", f"{stats['teams']:,}")
            st.metric("Total Fixtures", f"{stats['fixtures']:,}")
        except Exception as e:
            st.error(f"Error loading stats: {e}")

    # Main content
    try:
        # Load data
        stats = load_overview_data()

        # KPI Metrics
        st.markdown('<div class="sub-header">📊 Overview</div>', unsafe_allow_html=True)

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric(
                label="Active Leagues",
                value=f"{stats['leagues']:,}",
                delta=None
            )

        with col2:
            st.metric(
                label="Teams",
                value=f"{stats['teams']:,}",
                delta=None
            )

        with col3:
            st.metric(
                label="Total Fixtures",
                value=f"{stats['fixtures']:,}",
                delta=None
            )

        with col4:
            st.metric(
                label="Today's Matches",
                value=f"{stats['fixtures_today']:,}",
                delta=None
            )

        with col5:
            st.metric(
                label="Live Now",
                value=f"{stats['fixtures_live']:,}",
                delta=None,
                delta_color="off"
            )

        st.markdown("---")

        # Charts section
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="sub-header">📅 Fixtures Timeline</div>', unsafe_allow_html=True)
            fixtures_by_date = load_fixtures_by_date()

            if not fixtures_by_date.empty:
                fig = px.bar(
                    fixtures_by_date,
                    x='date',
                    y='count',
                    title='Fixtures by Date',
                    labels={'date': 'Date', 'count': 'Number of Fixtures'},
                    color='count',
                    color_continuous_scale='Blues'
                )
                fig.update_layout(
                    showlegend=False,
                    height=350
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No fixture data available")

        with col2:
            st.markdown('<div class="sub-header">🏆 Top Leagues</div>', unsafe_allow_html=True)
            top_leagues = load_top_leagues()

            if not top_leagues.empty:
                fig = px.bar(
                    top_leagues,
                    y='league_name',
                    x='fixture_count',
                    orientation='h',
                    title='Leagues by Number of Fixtures',
                    labels={'league_name': 'League', 'fixture_count': 'Fixtures'},
                    color='fixture_count',
                    color_continuous_scale='Viridis'
                )
                fig.update_layout(
                    showlegend=False,
                    height=350,
                    yaxis={'categoryorder': 'total ascending'}
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No league data available")

        st.markdown("---")

        # Recent Fixtures
        st.markdown('<div class="sub-header">🏟️  Recent Matches</div>', unsafe_allow_html=True)

        recent_fixtures = load_recent_fixtures(20)

        if not recent_fixtures.empty:
            # Format the dataframe
            recent_fixtures['match'] = (
                recent_fixtures['home_team'] + ' vs ' + recent_fixtures['away_team']
            )
            recent_fixtures['score'] = recent_fixtures.apply(
                lambda row: f"{row['home_score']} - {row['away_score']}"
                if pd.notna(row['home_score']) else '-',
                axis=1
            )
            recent_fixtures['date'] = pd.to_datetime(recent_fixtures['starting_at']).dt.strftime('%Y-%m-%d %H:%M')

            # Display table
            display_df = recent_fixtures[[
                'league_name', 'match', 'score', 'date', 'status', 'venue_name'
            ]].rename(columns={
                'league_name': 'League',
                'match': 'Match',
                'score': 'Score',
                'date': 'Date/Time',
                'status': 'Status',
                'venue_name': 'Venue'
            })

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=400
            )
        else:
            st.info("No recent fixtures available")

        st.markdown("---")

        # Upcoming Fixtures
        st.markdown('<div class="sub-header">📅 Upcoming Matches</div>', unsafe_allow_html=True)

        upcoming_fixtures = load_upcoming_fixtures(20)

        if not upcoming_fixtures.empty:
            # Format the dataframe
            upcoming_fixtures['match'] = (
                upcoming_fixtures['home_team'] + ' vs ' + upcoming_fixtures['away_team']
            )
            upcoming_fixtures['date'] = pd.to_datetime(upcoming_fixtures['starting_at']).dt.strftime('%Y-%m-%d %H:%M')

            # Display table
            display_df = upcoming_fixtures[[
                'league_name', 'match', 'date', 'venue_name'
            ]].rename(columns={
                'league_name': 'League',
                'match': 'Match',
                'date': 'Date/Time',
                'venue_name': 'Venue'
            })

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=400
            )
        else:
            st.info("No upcoming fixtures available")

    except Exception as e:
        st.error(f"Error loading dashboard: {e}")
        st.exception(e)

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; padding: 1rem;">
            <p>SportMonks Data Analysis Platform | Data from SportMonks API v3</p>
            <p>🔄 Auto-refresh every 5 minutes | Made with Streamlit</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
