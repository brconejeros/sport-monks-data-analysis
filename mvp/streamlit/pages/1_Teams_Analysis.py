"""
Teams Analysis Page
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))

from utils.database_connector import query_data

st.set_page_config(
    page_title="Teams Analysis",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Teams Analysis")

# Load teams data
@st.cache_data(ttl=300)
def load_teams():
    """Load all teams"""
    query = """
        SELECT
            team_id,
            name,
            country_name,
            founded,
            venue_name,
            venue_capacity
        FROM staging.teams
        ORDER BY name
    """
    return query_data(query)


@st.cache_data(ttl=300)
def load_team_performance():
    """Load team performance metrics"""
    query = """
        SELECT
            t.name as team_name,
            t.country_name,
            tp.matches_played,
            tp.wins,
            tp.draws,
            tp.losses,
            tp.goals_scored,
            tp.goals_conceded,
            tp.win_rate,
            tp.avg_goals_scored,
            tp.avg_goals_conceded
        FROM analytics.team_performance tp
        JOIN staging.teams t ON tp.team_id = t.team_id
        WHERE tp.matches_played >= 5
        ORDER BY tp.win_rate DESC
        LIMIT 50
    """
    return query_data(query)


@st.cache_data(ttl=300)
def load_team_fixtures(team_id: int):
    """Load fixtures for a specific team"""
    query = """
        SELECT
            l.name as league_name,
            CASE
                WHEN f.home_team_id = :team_id THEN 'Home'
                ELSE 'Away'
            END as location,
            CASE
                WHEN f.home_team_id = :team_id THEN at.name
                ELSE ht.name
            END as opponent,
            CASE
                WHEN f.home_team_id = :team_id THEN f.home_score
                ELSE f.away_score
            END as goals_for,
            CASE
                WHEN f.home_team_id = :team_id THEN f.away_score
                ELSE f.home_score
            END as goals_against,
            CASE
                WHEN (f.home_team_id = :team_id AND f.home_score > f.away_score) OR
                     (f.away_team_id = :team_id AND f.away_score > f.home_score) THEN 'Win'
                WHEN f.home_score = f.away_score THEN 'Draw'
                ELSE 'Loss'
            END as result,
            f.starting_at,
            f.status
        FROM staging.fixtures f
        JOIN staging.leagues l ON f.league_id = l.league_id
        JOIN staging.teams ht ON f.home_team_id = ht.team_id
        JOIN staging.teams at ON f.away_team_id = at.team_id
        WHERE (f.home_team_id = :team_id OR f.away_team_id = :team_id)
        AND f.status = 'FT'
        AND f.home_score IS NOT NULL
        ORDER BY f.starting_at DESC
        LIMIT 20
    """
    return query_data(query, {'team_id': team_id})


# Main content
teams_df = load_teams()

if teams_df.empty:
    st.warning("No teams data available. Please run the ingestion script first.")
    st.stop()

# Team selector
selected_team = st.selectbox(
    "Select a Team",
    options=teams_df['name'].tolist(),
    index=0
)

if selected_team:
    team_info = teams_df[teams_df['name'] == selected_team].iloc[0]
    team_id = team_info['team_id']

    # Team information
    st.markdown("---")
    st.subheader(f"📋 {selected_team} - Team Information")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Country", team_info['country_name'] or 'N/A')

    with col2:
        st.metric("Founded", int(team_info['founded']) if pd.notna(team_info['founded']) else 'N/A')

    with col3:
        st.metric("Venue", team_info['venue_name'] or 'N/A')

    with col4:
        capacity = int(team_info['venue_capacity']) if pd.notna(team_info['venue_capacity']) else 'N/A'
        st.metric("Capacity", f"{capacity:,}" if capacity != 'N/A' else 'N/A')

    # Team fixtures
    st.markdown("---")
    st.subheader("📊 Recent Matches")

    fixtures_df = load_team_fixtures(team_id)

    if not fixtures_df.empty:
        # Add result emoji
        fixtures_df['result_emoji'] = fixtures_df['result'].map({
            'Win': '✅',
            'Draw': '🟨',
            'Loss': '❌'
        })

        # Format dataframe
        display_df = fixtures_df[[
            'league_name', 'opponent', 'goals_for', 'goals_against',
            'result_emoji', 'location', 'starting_at'
        ]].copy()

        display_df['starting_at'] = pd.to_datetime(display_df['starting_at']).dt.strftime('%Y-%m-%d')

        display_df = display_df.rename(columns={
            'league_name': 'League',
            'opponent': 'Opponent',
            'goals_for': 'GF',
            'goals_against': 'GA',
            'result_emoji': 'Result',
            'location': 'Location',
            'starting_at': 'Date'
        })

        st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Results summary
        col1, col2, col3 = st.columns(3)

        with col1:
            wins = len(fixtures_df[fixtures_df['result'] == 'Win'])
            st.metric("Wins", wins)

        with col2:
            draws = len(fixtures_df[fixtures_df['result'] == 'Draw'])
            st.metric("Draws", draws)

        with col3:
            losses = len(fixtures_df[fixtures_df['result'] == 'Loss'])
            st.metric("Losses", losses)

        # Form visualization
        st.markdown("---")
        st.subheader("📈 Recent Form")

        # Create form chart
        fixtures_df['match_number'] = range(len(fixtures_df), 0, -1)

        fig = px.bar(
            fixtures_df,
            x='match_number',
            y='goals_for',
            color='result',
            title='Goals Scored by Result',
            labels={'match_number': 'Match', 'goals_for': 'Goals'},
            color_discrete_map={'Win': 'green', 'Draw': 'orange', 'Loss': 'red'}
        )

        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info(f"No fixture data available for {selected_team}")

# Top performing teams
st.markdown("---")
st.subheader("🏆 Top Performing Teams")

performance_df = load_team_performance()

if not performance_df.empty:
    # Display top 20
    display_df = performance_df.head(20)[[
        'team_name', 'country_name', 'matches_played', 'wins',
        'draws', 'losses', 'win_rate', 'avg_goals_scored'
    ]].copy()

    display_df = display_df.rename(columns={
        'team_name': 'Team',
        'country_name': 'Country',
        'matches_played': 'Played',
        'wins': 'W',
        'draws': 'D',
        'losses': 'L',
        'win_rate': 'Win %',
        'avg_goals_scored': 'Avg Goals'
    })

    display_df['Win %'] = display_df['Win %'].round(1)
    display_df['Avg Goals'] = display_df['Avg Goals'].round(2)

    st.dataframe(display_df, use_container_width=True, hide_index=True, height=600)

    # Win rate distribution
    st.markdown("---")
    st.subheader("📊 Win Rate Distribution")

    fig = px.histogram(
        performance_df,
        x='win_rate',
        nbins=20,
        title='Distribution of Team Win Rates',
        labels={'win_rate': 'Win Rate (%)', 'count': 'Number of Teams'},
        color_discrete_sequence=['#1f77b4']
    )

    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No performance data available. Analytics need to be refreshed.")

st.markdown("---")
st.caption("Data from SportMonks API | Updated every 5 minutes")
