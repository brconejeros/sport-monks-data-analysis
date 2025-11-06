"""
Live Scores Page
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))

from utils.database_connector import query_data

st.set_page_config(
    page_title="Live Scores",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Live Scores")

# Auto-refresh toggle
auto_refresh = st.checkbox("Auto-refresh every 30 seconds", value=False)

if auto_refresh:
    st.rerun()


@st.cache_data(ttl=30)  # Cache for 30 seconds only
def load_livescores():
    """Load latest livescores"""
    query = """
        SELECT * FROM analytics.latest_livescores
        ORDER BY starting_at DESC
        LIMIT 50
    """
    return query_data(query)


@st.cache_data(ttl=60)
def load_todays_fixtures():
    """Load today's fixtures"""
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
        WHERE DATE(f.starting_at) = CURRENT_DATE
        ORDER BY f.starting_at
    """
    return query_data(query)


# Last update time
st.info(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

# Live scores section
st.markdown("---")
st.subheader("🔴 LIVE Now")

livescores_df = load_livescores()

if not livescores_df.empty:
    # Filter for live matches
    live_df = livescores_df[livescores_df['status'].isin(['LIVE', 'HT', 'BREAK'])]

    if not live_df.empty:
        for _, match in live_df.iterrows():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 2, 3])

            with col1:
                st.markdown(f"**{match['home_team']}**")

            with col2:
                st.markdown(f"<div style='text-align: right; font-size: 1.2rem;'>{match['home_score']}</div>", unsafe_allow_html=True)

            with col3:
                st.markdown(f"<div style='text-align: center; font-weight: bold; color: red;'>VS</div>", unsafe_allow_html=True)

            with col4:
                st.markdown(f"<div style='text-align: left; font-size: 1.2rem;'>{match['away_score']}</div>", unsafe_allow_html=True)

            with col5:
                st.markdown(f"**{match['away_team']}**")

            st.caption(f"🔴 {match['status']} | {match.get('starting_at', 'N/A')}")
            st.markdown("---")
    else:
        st.info("No live matches at the moment")
else:
    st.info("No livescore data available")

# Today's fixtures
st.markdown("---")
st.subheader("📅 Today's Fixtures")

todays_fixtures = load_todays_fixtures()

if not todays_fixtures.empty:
    # Add status emoji
    status_emoji_map = {
        'NS': '⏰',  # Not started
        'LIVE': '🔴',  # Live
        'HT': '☕',  # Half time
        'FT': '✅',  # Full time
        'POSTP': '⏸️',  # Postponed
        'CANC': '❌',  # Cancelled
        'BREAK': '⏸️',  # Break
    }

    todays_fixtures['status_emoji'] = todays_fixtures['status'].map(status_emoji_map).fillna('❓')

    # Format scores
    todays_fixtures['score'] = todays_fixtures.apply(
        lambda row: f"{int(row['home_score'])} - {int(row['away_score'])}"
        if pd.notna(row['home_score']) else '-',
        axis=1
    )

    # Format time
    todays_fixtures['time'] = pd.to_datetime(todays_fixtures['starting_at']).dt.strftime('%H:%M')

    # Display fixtures by status
    tabs = st.tabs(["All", "Not Started", "Live/HT", "Finished"])

    with tabs[0]:
        # All fixtures
        display_df = todays_fixtures[[
            'league_name', 'home_team', 'score', 'away_team',
            'time', 'status_emoji', 'venue_name'
        ]].rename(columns={
            'league_name': 'League',
            'home_team': 'Home',
            'score': 'Score',
            'away_team': 'Away',
            'time': 'Time',
            'status_emoji': 'Status',
            'venue_name': 'Venue'
        })

        st.dataframe(display_df, use_container_width=True, hide_index=True, height=600)

    with tabs[1]:
        # Not started
        ns_df = todays_fixtures[todays_fixtures['status'].isin(['NS', 'SCHEDULED'])]

        if not ns_df.empty:
            display_df = ns_df[[
                'league_name', 'home_team', 'away_team', 'time', 'venue_name'
            ]].rename(columns={
                'league_name': 'League',
                'home_team': 'Home',
                'away_team': 'Away',
                'time': 'Kickoff',
                'venue_name': 'Venue'
            })

            st.dataframe(display_df, use_container_width=True, hide_index=True, height=600)
        else:
            st.info("No upcoming matches today")

    with tabs[2]:
        # Live/HT
        live_df = todays_fixtures[todays_fixtures['status'].isin(['LIVE', 'HT', 'BREAK'])]

        if not live_df.empty:
            display_df = live_df[[
                'league_name', 'home_team', 'score', 'away_team',
                'status_emoji', 'venue_name'
            ]].rename(columns={
                'league_name': 'League',
                'home_team': 'Home',
                'score': 'Score',
                'away_team': 'Away',
                'status_emoji': 'Status',
                'venue_name': 'Venue'
            })

            st.dataframe(display_df, use_container_width=True, hide_index=True, height=600)
        else:
            st.info("No live matches at the moment")

    with tabs[3]:
        # Finished
        ft_df = todays_fixtures[todays_fixtures['status'] == 'FT']

        if not ft_df.empty:
            display_df = ft_df[[
                'league_name', 'home_team', 'score', 'away_team', 'venue_name'
            ]].rename(columns={
                'league_name': 'League',
                'home_team': 'Home',
                'score': 'Score',
                'away_team': 'Away',
                'venue_name': 'Venue'
            })

            st.dataframe(display_df, use_container_width=True, hide_index=True, height=600)
        else:
            st.info("No finished matches yet")

    # Summary metrics
    st.markdown("---")
    st.subheader("📊 Today's Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total = len(todays_fixtures)
        st.metric("Total Matches", total)

    with col2:
        live = len(todays_fixtures[todays_fixtures['status'].isin(['LIVE', 'HT', 'BREAK'])])
        st.metric("Live Now", live)

    with col3:
        finished = len(todays_fixtures[todays_fixtures['status'] == 'FT'])
        st.metric("Finished", finished)

    with col4:
        upcoming = len(todays_fixtures[todays_fixtures['status'].isin(['NS', 'SCHEDULED'])])
        st.metric("Upcoming", upcoming)

else:
    st.info("No fixtures scheduled for today")

st.markdown("---")

if auto_refresh:
    st.success("🔄 Auto-refresh enabled | Refreshing every 30 seconds")
else:
    st.info("Enable auto-refresh above to see live updates")

st.caption("Data from SportMonks API | For the most accurate live data, enable auto-refresh")
