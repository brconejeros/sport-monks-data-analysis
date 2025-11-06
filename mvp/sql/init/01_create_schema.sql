-- =============================================
-- SportMonks MVP Database Schema
-- Version: 1.0
-- Description: Initial schema for SportMonks data
-- =============================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create schema for raw data
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- =============================================
-- RAW LAYER: Store API responses as-is
-- =============================================

-- Raw leagues data
CREATE TABLE IF NOT EXISTS raw.leagues (
    id SERIAL PRIMARY KEY,
    api_id INTEGER UNIQUE NOT NULL,
    data JSONB NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Raw teams data
CREATE TABLE IF NOT EXISTS raw.teams (
    id SERIAL PRIMARY KEY,
    api_id INTEGER UNIQUE NOT NULL,
    data JSONB NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Raw players data
CREATE TABLE IF NOT EXISTS raw.players (
    id SERIAL PRIMARY KEY,
    api_id INTEGER UNIQUE NOT NULL,
    data JSONB NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Raw fixtures data
CREATE TABLE IF NOT EXISTS raw.fixtures (
    id SERIAL PRIMARY KEY,
    api_id INTEGER UNIQUE NOT NULL,
    data JSONB NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Raw standings data
CREATE TABLE IF NOT EXISTS raw.standings (
    id SERIAL PRIMARY KEY,
    api_id INTEGER UNIQUE NOT NULL,
    data JSONB NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Raw livescores data (no unique constraint as it changes frequently)
CREATE TABLE IF NOT EXISTS raw.livescores (
    id SERIAL PRIMARY KEY,
    api_id INTEGER NOT NULL,
    data JSONB NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- STAGING LAYER: Cleaned and normalized data
-- =============================================

-- Staging leagues
CREATE TABLE IF NOT EXISTS staging.leagues (
    league_id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    short_code VARCHAR(10),
    country_name VARCHAR(100),
    country_id INTEGER,
    logo_path TEXT,
    type VARCHAR(50),
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Staging seasons
CREATE TABLE IF NOT EXISTS staging.seasons (
    season_id INTEGER PRIMARY KEY,
    league_id INTEGER REFERENCES staging.leagues(league_id),
    name VARCHAR(50) NOT NULL,
    is_current BOOLEAN DEFAULT FALSE,
    starting_at DATE,
    ending_at DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Staging teams
CREATE TABLE IF NOT EXISTS staging.teams (
    team_id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    short_code VARCHAR(10),
    country_name VARCHAR(100),
    country_id INTEGER,
    national_team BOOLEAN DEFAULT FALSE,
    founded INTEGER,
    logo_path TEXT,
    venue_name VARCHAR(255),
    venue_city VARCHAR(100),
    venue_capacity INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Staging players
CREATE TABLE IF NOT EXISTS staging.players (
    player_id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    firstname VARCHAR(100),
    lastname VARCHAR(100),
    date_of_birth DATE,
    nationality VARCHAR(100),
    country_id INTEGER,
    position_name VARCHAR(50),
    height INTEGER,
    weight INTEGER,
    image_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Staging fixtures
CREATE TABLE IF NOT EXISTS staging.fixtures (
    fixture_id INTEGER PRIMARY KEY,
    league_id INTEGER REFERENCES staging.leagues(league_id),
    season_id INTEGER REFERENCES staging.seasons(season_id),
    round_id INTEGER,
    round_name VARCHAR(100),
    stage_id INTEGER,
    stage_name VARCHAR(100),
    venue_id INTEGER,
    venue_name VARCHAR(255),
    home_team_id INTEGER REFERENCES staging.teams(team_id),
    away_team_id INTEGER REFERENCES staging.teams(team_id),
    home_score INTEGER,
    away_score INTEGER,
    starting_at TIMESTAMP,
    result_info VARCHAR(50),
    status VARCHAR(50),
    attendance INTEGER,
    referee_id INTEGER,
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Staging standings
CREATE TABLE IF NOT EXISTS staging.standings (
    id SERIAL PRIMARY KEY,
    season_id INTEGER REFERENCES staging.seasons(season_id),
    team_id INTEGER REFERENCES staging.teams(team_id),
    position INTEGER,
    result VARCHAR(50),
    points INTEGER,
    played INTEGER,
    wins INTEGER,
    draws INTEGER,
    losses INTEGER,
    goals_for INTEGER,
    goals_against INTEGER,
    goal_difference INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(season_id, team_id, result)
);

-- Staging player statistics
CREATE TABLE IF NOT EXISTS staging.player_statistics (
    id SERIAL PRIMARY KEY,
    fixture_id INTEGER REFERENCES staging.fixtures(fixture_id),
    player_id INTEGER REFERENCES staging.players(player_id),
    team_id INTEGER REFERENCES staging.teams(team_id),
    position_name VARCHAR(50),
    jersey_number INTEGER,
    minutes_played INTEGER,
    rating DECIMAL(3,2),
    goals INTEGER DEFAULT 0,
    assists INTEGER DEFAULT 0,
    shots_total INTEGER DEFAULT 0,
    shots_on_target INTEGER DEFAULT 0,
    passes_total INTEGER DEFAULT 0,
    passes_accurate INTEGER DEFAULT 0,
    pass_accuracy DECIMAL(5,2),
    yellow_cards INTEGER DEFAULT 0,
    red_cards INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(fixture_id, player_id)
);

-- =============================================
-- ANALYTICS LAYER: Aggregated and enriched data
-- =============================================

-- Team performance metrics
CREATE TABLE IF NOT EXISTS analytics.team_performance (
    id SERIAL PRIMARY KEY,
    team_id INTEGER REFERENCES staging.teams(team_id),
    season_id INTEGER REFERENCES staging.seasons(season_id),
    matches_played INTEGER DEFAULT 0,
    wins INTEGER DEFAULT 0,
    draws INTEGER DEFAULT 0,
    losses INTEGER DEFAULT 0,
    goals_scored INTEGER DEFAULT 0,
    goals_conceded INTEGER DEFAULT 0,
    clean_sheets INTEGER DEFAULT 0,
    win_rate DECIMAL(5,2),
    avg_goals_scored DECIMAL(4,2),
    avg_goals_conceded DECIMAL(4,2),
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(team_id, season_id)
);

-- Player performance metrics
CREATE TABLE IF NOT EXISTS analytics.player_performance (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES staging.players(player_id),
    team_id INTEGER REFERENCES staging.teams(team_id),
    season_id INTEGER REFERENCES staging.seasons(season_id),
    matches_played INTEGER DEFAULT 0,
    minutes_played INTEGER DEFAULT 0,
    goals INTEGER DEFAULT 0,
    assists INTEGER DEFAULT 0,
    yellow_cards INTEGER DEFAULT 0,
    red_cards INTEGER DEFAULT 0,
    avg_rating DECIMAL(4,2),
    goals_per_90 DECIMAL(4,2),
    assists_per_90 DECIMAL(4,2),
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(player_id, team_id, season_id)
);

-- =============================================
-- METADATA TABLES
-- =============================================

-- Ingestion log
CREATE TABLE IF NOT EXISTS metadata.ingestion_log (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_count INTEGER,
    status VARCHAR(20) NOT NULL,
    error_message TEXT,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    duration_seconds INTEGER
);

-- Data quality metrics
CREATE TABLE IF NOT EXISTS metadata.data_quality (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(10,2),
    threshold DECIMAL(10,2),
    passed BOOLEAN,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- INDEXES for Performance
-- =============================================

-- Raw layer indexes
CREATE INDEX IF NOT EXISTS idx_raw_leagues_api_id ON raw.leagues(api_id);
CREATE INDEX IF NOT EXISTS idx_raw_teams_api_id ON raw.teams(api_id);
CREATE INDEX IF NOT EXISTS idx_raw_players_api_id ON raw.players(api_id);
CREATE INDEX IF NOT EXISTS idx_raw_fixtures_api_id ON raw.fixtures(api_id);
CREATE INDEX IF NOT EXISTS idx_raw_livescores_api_id ON raw.livescores(api_id);
CREATE INDEX IF NOT EXISTS idx_raw_livescores_ingested ON raw.livescores(ingested_at);

-- Staging layer indexes
CREATE INDEX IF NOT EXISTS idx_staging_fixtures_league ON staging.fixtures(league_id);
CREATE INDEX IF NOT EXISTS idx_staging_fixtures_season ON staging.fixtures(season_id);
CREATE INDEX IF NOT EXISTS idx_staging_fixtures_teams ON staging.fixtures(home_team_id, away_team_id);
CREATE INDEX IF NOT EXISTS idx_staging_fixtures_date ON staging.fixtures(starting_at);
CREATE INDEX IF NOT EXISTS idx_staging_fixtures_status ON staging.fixtures(status);

CREATE INDEX IF NOT EXISTS idx_staging_standings_season ON staging.standings(season_id);
CREATE INDEX IF NOT EXISTS idx_staging_standings_team ON staging.standings(team_id);

CREATE INDEX IF NOT EXISTS idx_staging_player_stats_fixture ON staging.player_statistics(fixture_id);
CREATE INDEX IF NOT EXISTS idx_staging_player_stats_player ON staging.player_statistics(player_id);
CREATE INDEX IF NOT EXISTS idx_staging_player_stats_team ON staging.player_statistics(team_id);

-- Analytics layer indexes
CREATE INDEX IF NOT EXISTS idx_analytics_team_perf_team ON analytics.team_performance(team_id);
CREATE INDEX IF NOT EXISTS idx_analytics_team_perf_season ON analytics.team_performance(season_id);
CREATE INDEX IF NOT EXISTS idx_analytics_player_perf_player ON analytics.player_performance(player_id);
CREATE INDEX IF NOT EXISTS idx_analytics_player_perf_season ON analytics.player_performance(season_id);

-- =============================================
-- VIEWS for Easy Querying
-- =============================================

-- Latest livescores view
CREATE OR REPLACE VIEW analytics.latest_livescores AS
SELECT DISTINCT ON (api_id)
    api_id,
    data->>'starting_at' as starting_at,
    data->'participants'->0->>'name' as home_team,
    data->'participants'->1->>'name' as away_team,
    (data->'scores'->0->>'goals')::INTEGER as home_score,
    (data->'scores'->1->>'goals')::INTEGER as away_score,
    data->>'state' as status,
    ingested_at
FROM raw.livescores
ORDER BY api_id, ingested_at DESC;

-- Upcoming fixtures view
CREATE OR REPLACE VIEW analytics.upcoming_fixtures AS
SELECT
    f.fixture_id,
    l.name as league_name,
    ht.name as home_team,
    at.name as away_team,
    f.starting_at,
    f.venue_name,
    f.status
FROM staging.fixtures f
JOIN staging.leagues l ON f.league_id = l.league_id
JOIN staging.teams ht ON f.home_team_id = ht.team_id
JOIN staging.teams at ON f.away_team_id = at.team_id
WHERE f.starting_at > CURRENT_TIMESTAMP
AND f.status IN ('NS', 'SCHEDULED')
ORDER BY f.starting_at;

-- Top scorers view
CREATE OR REPLACE VIEW analytics.top_scorers AS
SELECT
    p.player_id,
    p.name,
    p.position_name,
    t.name as team_name,
    s.name as season_name,
    pp.goals,
    pp.assists,
    pp.matches_played,
    pp.goals_per_90,
    pp.avg_rating
FROM analytics.player_performance pp
JOIN staging.players p ON pp.player_id = p.player_id
JOIN staging.teams t ON pp.team_id = t.team_id
JOIN staging.seasons s ON pp.season_id = s.season_id
WHERE pp.matches_played >= 5
ORDER BY pp.goals DESC;

-- League standings view
CREATE OR REPLACE VIEW analytics.league_standings AS
SELECT
    l.name as league_name,
    s.name as season_name,
    t.name as team_name,
    st.position,
    st.points,
    st.played,
    st.wins,
    st.draws,
    st.losses,
    st.goals_for,
    st.goals_against,
    st.goal_difference
FROM staging.standings st
JOIN staging.teams t ON st.team_id = t.team_id
JOIN staging.seasons s ON st.season_id = s.season_id
JOIN staging.leagues l ON s.league_id = l.league_id
WHERE st.result = 'overall'
ORDER BY l.name, st.position;

-- =============================================
-- COMMENTS for Documentation
-- =============================================

COMMENT ON SCHEMA raw IS 'Raw data directly from SportMonks API (JSONB)';
COMMENT ON SCHEMA staging IS 'Cleaned and normalized data with proper types';
COMMENT ON SCHEMA analytics IS 'Aggregated metrics and business logic';

COMMENT ON TABLE raw.leagues IS 'Raw API responses for leagues';
COMMENT ON TABLE raw.teams IS 'Raw API responses for teams';
COMMENT ON TABLE raw.players IS 'Raw API responses for players';
COMMENT ON TABLE raw.fixtures IS 'Raw API responses for fixtures';
COMMENT ON TABLE raw.standings IS 'Raw API responses for standings';
COMMENT ON TABLE raw.livescores IS 'Raw API responses for live scores (not deduplicated)';

COMMENT ON TABLE staging.fixtures IS 'Normalized fixture data with foreign keys';
COMMENT ON TABLE staging.player_statistics IS 'Player statistics per fixture';

COMMENT ON TABLE analytics.team_performance IS 'Aggregated team metrics per season';
COMMENT ON TABLE analytics.player_performance IS 'Aggregated player metrics per season';

-- =============================================
-- GRANT PERMISSIONS
-- =============================================

GRANT USAGE ON SCHEMA raw TO sportmonks;
GRANT USAGE ON SCHEMA staging TO sportmonks;
GRANT USAGE ON SCHEMA analytics TO sportmonks;
GRANT USAGE ON SCHEMA metadata TO sportmonks;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA raw TO sportmonks;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA staging TO sportmonks;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA analytics TO sportmonks;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA metadata TO sportmonks;

GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA raw TO sportmonks;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA staging TO sportmonks;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA analytics TO sportmonks;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA metadata TO sportmonks;

-- =============================================
-- SUCCESS MESSAGE
-- =============================================

DO $$
BEGIN
    RAISE NOTICE '✅ SportMonks MVP Database Schema Created Successfully!';
    RAISE NOTICE '📊 Schemas: raw, staging, analytics, metadata';
    RAISE NOTICE '📋 Tables: 17 tables created';
    RAISE NOTICE '🔍 Views: 4 analytical views created';
    RAISE NOTICE '⚡ Indexes: Performance indexes created';
END $$;
