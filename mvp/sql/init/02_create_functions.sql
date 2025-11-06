-- =============================================
-- SportMonks MVP Database Functions
-- Version: 1.0
-- Description: Utility functions and procedures
-- =============================================

-- Create metadata schema if not exists
CREATE SCHEMA IF NOT EXISTS metadata;

-- =============================================
-- FUNCTION: Update timestamp trigger
-- =============================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to all tables with updated_at column
CREATE TRIGGER update_leagues_updated_at BEFORE UPDATE ON staging.leagues
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_teams_updated_at BEFORE UPDATE ON staging.teams
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_players_updated_at BEFORE UPDATE ON staging.players
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_fixtures_updated_at BEFORE UPDATE ON staging.fixtures
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_standings_updated_at BEFORE UPDATE ON staging.standings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =============================================
-- FUNCTION: Calculate team performance metrics
-- =============================================

CREATE OR REPLACE FUNCTION analytics.refresh_team_performance()
RETURNS INTEGER AS $$
DECLARE
    rows_affected INTEGER;
BEGIN
    -- Delete old metrics
    DELETE FROM analytics.team_performance;

    -- Calculate metrics for home games
    WITH home_stats AS (
        SELECT
            home_team_id as team_id,
            season_id,
            COUNT(*) as matches_played,
            SUM(CASE WHEN home_score > away_score THEN 1 ELSE 0 END) as wins,
            SUM(CASE WHEN home_score = away_score THEN 1 ELSE 0 END) as draws,
            SUM(CASE WHEN home_score < away_score THEN 1 ELSE 0 END) as losses,
            SUM(COALESCE(home_score, 0)) as goals_scored,
            SUM(COALESCE(away_score, 0)) as goals_conceded,
            SUM(CASE WHEN away_score = 0 AND home_score > 0 THEN 1 ELSE 0 END) as clean_sheets
        FROM staging.fixtures
        WHERE status = 'FT' AND home_score IS NOT NULL
        GROUP BY home_team_id, season_id
    ),
    away_stats AS (
        SELECT
            away_team_id as team_id,
            season_id,
            COUNT(*) as matches_played,
            SUM(CASE WHEN away_score > home_score THEN 1 ELSE 0 END) as wins,
            SUM(CASE WHEN away_score = home_score THEN 1 ELSE 0 END) as draws,
            SUM(CASE WHEN away_score < home_score THEN 1 ELSE 0 END) as losses,
            SUM(COALESCE(away_score, 0)) as goals_scored,
            SUM(COALESCE(home_score, 0)) as goals_conceded,
            SUM(CASE WHEN home_score = 0 AND away_score > 0 THEN 1 ELSE 0 END) as clean_sheets
        FROM staging.fixtures
        WHERE status = 'FT' AND away_score IS NOT NULL
        GROUP BY away_team_id, season_id
    ),
    combined_stats AS (
        SELECT
            COALESCE(h.team_id, a.team_id) as team_id,
            COALESCE(h.season_id, a.season_id) as season_id,
            COALESCE(h.matches_played, 0) + COALESCE(a.matches_played, 0) as matches_played,
            COALESCE(h.wins, 0) + COALESCE(a.wins, 0) as wins,
            COALESCE(h.draws, 0) + COALESCE(a.draws, 0) as draws,
            COALESCE(h.losses, 0) + COALESCE(a.losses, 0) as losses,
            COALESCE(h.goals_scored, 0) + COALESCE(a.goals_scored, 0) as goals_scored,
            COALESCE(h.goals_conceded, 0) + COALESCE(a.goals_conceded, 0) as goals_conceded,
            COALESCE(h.clean_sheets, 0) + COALESCE(a.clean_sheets, 0) as clean_sheets
        FROM home_stats h
        FULL OUTER JOIN away_stats a ON h.team_id = a.team_id AND h.season_id = a.season_id
    )
    INSERT INTO analytics.team_performance (
        team_id, season_id, matches_played, wins, draws, losses,
        goals_scored, goals_conceded, clean_sheets, win_rate,
        avg_goals_scored, avg_goals_conceded
    )
    SELECT
        team_id,
        season_id,
        matches_played,
        wins,
        draws,
        losses,
        goals_scored,
        goals_conceded,
        clean_sheets,
        CASE WHEN matches_played > 0 THEN ROUND((wins::DECIMAL / matches_played * 100), 2) ELSE 0 END as win_rate,
        CASE WHEN matches_played > 0 THEN ROUND((goals_scored::DECIMAL / matches_played), 2) ELSE 0 END as avg_goals_scored,
        CASE WHEN matches_played > 0 THEN ROUND((goals_conceded::DECIMAL / matches_played), 2) ELSE 0 END as avg_goals_conceded
    FROM combined_stats;

    GET DIAGNOSTICS rows_affected = ROW_COUNT;
    RETURN rows_affected;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- FUNCTION: Calculate player performance metrics
-- =============================================

CREATE OR REPLACE FUNCTION analytics.refresh_player_performance()
RETURNS INTEGER AS $$
DECLARE
    rows_affected INTEGER;
BEGIN
    -- Delete old metrics
    DELETE FROM analytics.player_performance;

    -- Calculate metrics
    INSERT INTO analytics.player_performance (
        player_id, team_id, season_id, matches_played, minutes_played,
        goals, assists, yellow_cards, red_cards, avg_rating,
        goals_per_90, assists_per_90
    )
    SELECT
        ps.player_id,
        ps.team_id,
        f.season_id,
        COUNT(DISTINCT ps.fixture_id) as matches_played,
        SUM(COALESCE(ps.minutes_played, 0)) as minutes_played,
        SUM(COALESCE(ps.goals, 0)) as goals,
        SUM(COALESCE(ps.assists, 0)) as assists,
        SUM(COALESCE(ps.yellow_cards, 0)) as yellow_cards,
        SUM(COALESCE(ps.red_cards, 0)) as red_cards,
        ROUND(AVG(ps.rating), 2) as avg_rating,
        CASE
            WHEN SUM(ps.minutes_played) > 0
            THEN ROUND((SUM(ps.goals)::DECIMAL / SUM(ps.minutes_played) * 90), 2)
            ELSE 0
        END as goals_per_90,
        CASE
            WHEN SUM(ps.minutes_played) > 0
            THEN ROUND((SUM(ps.assists)::DECIMAL / SUM(ps.minutes_played) * 90), 2)
            ELSE 0
        END as assists_per_90
    FROM staging.player_statistics ps
    JOIN staging.fixtures f ON ps.fixture_id = f.fixture_id
    WHERE f.status = 'FT'
    GROUP BY ps.player_id, ps.team_id, f.season_id;

    GET DIAGNOSTICS rows_affected = ROW_COUNT;
    RETURN rows_affected;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- FUNCTION: Get data quality metrics
-- =============================================

CREATE OR REPLACE FUNCTION metadata.check_data_quality()
RETURNS TABLE (
    table_name VARCHAR,
    metric VARCHAR,
    value NUMERIC,
    status TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        'raw.leagues'::VARCHAR as table_name,
        'Total Records'::VARCHAR as metric,
        COUNT(*)::NUMERIC as value,
        CASE WHEN COUNT(*) > 0 THEN '✅ OK' ELSE '⚠️ Empty' END as status
    FROM raw.leagues

    UNION ALL

    SELECT
        'raw.teams'::VARCHAR,
        'Total Records'::VARCHAR,
        COUNT(*)::NUMERIC,
        CASE WHEN COUNT(*) > 0 THEN '✅ OK' ELSE '⚠️ Empty' END
    FROM raw.teams

    UNION ALL

    SELECT
        'raw.fixtures'::VARCHAR,
        'Total Records'::VARCHAR,
        COUNT(*)::NUMERIC,
        CASE WHEN COUNT(*) > 0 THEN '✅ OK' ELSE '⚠️ Empty' END
    FROM raw.fixtures

    UNION ALL

    SELECT
        'staging.fixtures'::VARCHAR,
        'Null Scores %'::VARCHAR,
        ROUND((COUNT(*) FILTER (WHERE home_score IS NULL)::DECIMAL / NULLIF(COUNT(*), 0) * 100), 2),
        CASE
            WHEN ROUND((COUNT(*) FILTER (WHERE home_score IS NULL)::DECIMAL / NULLIF(COUNT(*), 0) * 100), 2) < 20
            THEN '✅ OK'
            ELSE '⚠️ High'
        END
    FROM staging.fixtures

    UNION ALL

    SELECT
        'staging.player_statistics'::VARCHAR,
        'Total Records'::VARCHAR,
        COUNT(*)::NUMERIC,
        CASE WHEN COUNT(*) > 0 THEN '✅ OK' ELSE '⚠️ Empty' END
    FROM staging.player_statistics;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- FUNCTION: Get ingestion statistics
-- =============================================

CREATE OR REPLACE FUNCTION metadata.get_ingestion_stats()
RETURNS TABLE (
    entity VARCHAR,
    last_ingestion TIMESTAMP,
    total_records BIGINT,
    today_records BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        'leagues'::VARCHAR as entity,
        MAX(ingested_at) as last_ingestion,
        COUNT(*) as total_records,
        COUNT(*) FILTER (WHERE ingested_at::DATE = CURRENT_DATE) as today_records
    FROM raw.leagues

    UNION ALL

    SELECT
        'teams'::VARCHAR,
        MAX(ingested_at),
        COUNT(*),
        COUNT(*) FILTER (WHERE ingested_at::DATE = CURRENT_DATE)
    FROM raw.teams

    UNION ALL

    SELECT
        'players'::VARCHAR,
        MAX(ingested_at),
        COUNT(*),
        COUNT(*) FILTER (WHERE ingested_at::DATE = CURRENT_DATE)
    FROM raw.players

    UNION ALL

    SELECT
        'fixtures'::VARCHAR,
        MAX(ingested_at),
        COUNT(*),
        COUNT(*) FILTER (WHERE ingested_at::DATE = CURRENT_DATE)
    FROM raw.fixtures

    UNION ALL

    SELECT
        'standings'::VARCHAR,
        MAX(ingested_at),
        COUNT(*),
        COUNT(*) FILTER (WHERE ingested_at::DATE = CURRENT_DATE)
    FROM raw.standings

    UNION ALL

    SELECT
        'livescores'::VARCHAR,
        MAX(ingested_at),
        COUNT(*),
        COUNT(*) FILTER (WHERE ingested_at::DATE = CURRENT_DATE)
    FROM raw.livescores;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- SUCCESS MESSAGE
-- =============================================

DO $$
BEGIN
    RAISE NOTICE '✅ Functions and Procedures Created Successfully!';
    RAISE NOTICE '📊 Available functions:';
    RAISE NOTICE '   - analytics.refresh_team_performance()';
    RAISE NOTICE '   - analytics.refresh_player_performance()';
    RAISE NOTICE '   - metadata.check_data_quality()';
    RAISE NOTICE '   - metadata.get_ingestion_stats()';
END $$;
