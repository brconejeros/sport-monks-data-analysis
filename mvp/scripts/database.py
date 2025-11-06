"""
Database module for storing SportMonks data
Handles both raw (JSONB) and staging (normalized) layers
"""

import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from sqlalchemy import create_engine, text, MetaData
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
from contextlib import contextmanager
from loguru import logger


class DatabaseManager:
    """Manages database connections and data persistence"""

    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize database manager

        Args:
            database_url: PostgreSQL connection string
        """
        self.database_url = database_url or os.getenv('DATABASE_URL')

        if not self.database_url:
            raise ValueError("DATABASE_URL not found in environment variables")

        # Create engine with connection pooling
        self.engine = create_engine(
            self.database_url,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
            echo=False
        )

        # Create session maker
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

        logger.info("Database connection established")

    @contextmanager
    def get_session(self) -> Session:
        """
        Context manager for database sessions

        Yields:
            SQLAlchemy session
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            session.close()

    def test_connection(self) -> bool:
        """
        Test database connection

        Returns:
            True if connection successful
        """
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("✅ Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            return False

    # =============================================
    # RAW LAYER - JSONB Storage
    # =============================================

    def save_raw_leagues(self, leagues: List[Dict]) -> int:
        """Save raw league data"""
        return self._save_raw_data('leagues', leagues, 'id')

    def save_raw_teams(self, teams: List[Dict]) -> int:
        """Save raw team data"""
        return self._save_raw_data('teams', teams, 'id')

    def save_raw_players(self, players: List[Dict]) -> int:
        """Save raw player data"""
        return self._save_raw_data('players', players, 'id')

    def save_raw_fixtures(self, fixtures: List[Dict]) -> int:
        """Save raw fixture data"""
        return self._save_raw_data('fixtures', fixtures, 'id')

    def save_raw_standings(self, standings: List[Dict]) -> int:
        """Save raw standing data"""
        return self._save_raw_data('standings', standings, 'id')

    def save_raw_livescores(self, livescores: List[Dict]) -> int:
        """Save raw livescore data (no deduplication)"""
        if not livescores:
            return 0

        sql = text("""
            INSERT INTO raw.livescores (api_id, data, ingested_at)
            VALUES (:api_id, :data::jsonb, :ingested_at)
        """)

        count = 0
        with self.get_session() as session:
            for item in livescores:
                try:
                    session.execute(sql, {
                        'api_id': item.get('id'),
                        'data': json.dumps(item),
                        'ingested_at': datetime.now()
                    })
                    count += 1
                except Exception as e:
                    logger.error(f"Error saving livescore {item.get('id')}: {e}")

        logger.info(f"✅ Saved {count} raw livescores")
        return count

    def _save_raw_data(
        self,
        entity: str,
        data: List[Dict],
        id_field: str = 'id'
    ) -> int:
        """
        Generic method to save raw data with upsert logic

        Args:
            entity: Entity name (leagues, teams, etc.)
            data: List of data dictionaries
            id_field: Field name for API ID

        Returns:
            Number of records saved
        """
        if not data:
            return 0

        sql = text(f"""
            INSERT INTO raw.{entity} (api_id, data, ingested_at, updated_at)
            VALUES (:api_id, :data::jsonb, :ingested_at, :updated_at)
            ON CONFLICT (api_id)
            DO UPDATE SET
                data = EXCLUDED.data,
                updated_at = EXCLUDED.updated_at
        """)

        count = 0
        with self.get_session() as session:
            for item in data:
                try:
                    session.execute(sql, {
                        'api_id': item.get(id_field),
                        'data': json.dumps(item),
                        'ingested_at': datetime.now(),
                        'updated_at': datetime.now()
                    })
                    count += 1
                except Exception as e:
                    logger.error(f"Error saving {entity} {item.get(id_field)}: {e}")

        logger.info(f"✅ Saved {count} raw {entity}")
        return count

    # =============================================
    # STAGING LAYER - Normalized Tables
    # =============================================

    def transform_raw_to_staging_leagues(self) -> int:
        """Transform raw leagues to staging"""
        sql = text("""
            INSERT INTO staging.leagues (
                league_id, name, short_code, country_name, country_id,
                logo_path, type, active, created_at, updated_at
            )
            SELECT
                api_id,
                data->>'name' as name,
                data->>'short_code' as short_code,
                data->'country'->>'name' as country_name,
                (data->'country'->>'id')::INTEGER as country_id,
                data->>'image_path' as logo_path,
                data->>'type' as type,
                COALESCE((data->>'active')::BOOLEAN, true) as active,
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP
            FROM raw.leagues
            ON CONFLICT (league_id)
            DO UPDATE SET
                name = EXCLUDED.name,
                short_code = EXCLUDED.short_code,
                country_name = EXCLUDED.country_name,
                country_id = EXCLUDED.country_id,
                logo_path = EXCLUDED.logo_path,
                type = EXCLUDED.type,
                active = EXCLUDED.active,
                updated_at = CURRENT_TIMESTAMP
        """)

        with self.get_session() as session:
            result = session.execute(sql)
            count = result.rowcount

        logger.info(f"✅ Transformed {count} leagues to staging")
        return count

    def transform_raw_to_staging_teams(self) -> int:
        """Transform raw teams to staging"""
        sql = text("""
            INSERT INTO staging.teams (
                team_id, name, short_code, country_name, country_id,
                national_team, founded, logo_path, venue_name,
                venue_city, venue_capacity, created_at, updated_at
            )
            SELECT
                api_id,
                data->>'name' as name,
                data->>'short_code' as short_code,
                data->'country'->>'name' as country_name,
                (data->'country'->>'id')::INTEGER as country_id,
                COALESCE((data->>'national_team')::BOOLEAN, false) as national_team,
                (data->>'founded')::INTEGER as founded,
                data->>'image_path' as logo_path,
                data->'venue'->>'name' as venue_name,
                data->'venue'->'city'->>'name' as venue_city,
                (data->'venue'->>'capacity')::INTEGER as venue_capacity,
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP
            FROM raw.teams
            ON CONFLICT (team_id)
            DO UPDATE SET
                name = EXCLUDED.name,
                short_code = EXCLUDED.short_code,
                country_name = EXCLUDED.country_name,
                country_id = EXCLUDED.country_id,
                national_team = EXCLUDED.national_team,
                founded = EXCLUDED.founded,
                logo_path = EXCLUDED.logo_path,
                venue_name = EXCLUDED.venue_name,
                venue_city = EXCLUDED.venue_city,
                venue_capacity = EXCLUDED.venue_capacity,
                updated_at = CURRENT_TIMESTAMP
        """)

        with self.get_session() as session:
            result = session.execute(sql)
            count = result.rowcount

        logger.info(f"✅ Transformed {count} teams to staging")
        return count

    def transform_raw_to_staging_fixtures(self) -> int:
        """Transform raw fixtures to staging"""
        sql = text("""
            INSERT INTO staging.fixtures (
                fixture_id, league_id, season_id, round_id, round_name,
                stage_id, stage_name, venue_id, venue_name,
                home_team_id, away_team_id, home_score, away_score,
                starting_at, result_info, status, attendance,
                referee_id, note, created_at, updated_at
            )
            SELECT
                api_id,
                (data->>'league_id')::INTEGER,
                (data->>'season_id')::INTEGER,
                (data->>'round_id')::INTEGER,
                data->>'round_name',
                (data->>'stage_id')::INTEGER,
                data->>'stage_name',
                (data->>'venue_id')::INTEGER,
                data->'venue'->>'name',
                (data->'participants'->0->>'id')::INTEGER,
                (data->'participants'->1->>'id')::INTEGER,
                (data->'scores'->0->>'goals')::INTEGER,
                (data->'scores'->1->>'goals')::INTEGER,
                (data->>'starting_at')::TIMESTAMP,
                data->>'result_info',
                data->>'state',
                (data->>'attendance')::INTEGER,
                (data->'referee'->>'id')::INTEGER,
                data->>'note',
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP
            FROM raw.fixtures
            WHERE data->'participants'->0->>'id' IS NOT NULL
            AND data->'participants'->1->>'id' IS NOT NULL
            ON CONFLICT (fixture_id)
            DO UPDATE SET
                home_score = EXCLUDED.home_score,
                away_score = EXCLUDED.away_score,
                status = EXCLUDED.status,
                attendance = EXCLUDED.attendance,
                result_info = EXCLUDED.result_info,
                updated_at = CURRENT_TIMESTAMP
        """)

        with self.get_session() as session:
            result = session.execute(sql)
            count = result.rowcount

        logger.info(f"✅ Transformed {count} fixtures to staging")
        return count

    # =============================================
    # ANALYTICS LAYER
    # =============================================

    def refresh_team_performance(self) -> int:
        """Refresh team performance analytics"""
        sql = text("SELECT analytics.refresh_team_performance()")

        with self.get_session() as session:
            result = session.execute(sql)
            count = result.scalar()

        logger.info(f"✅ Refreshed {count} team performance records")
        return count

    def refresh_player_performance(self) -> int:
        """Refresh player performance analytics"""
        sql = text("SELECT analytics.refresh_player_performance()")

        with self.get_session() as session:
            result = session.execute(sql)
            count = result.scalar()

        logger.info(f"✅ Refreshed {count} player performance records")
        return count

    # =============================================
    # METADATA & MONITORING
    # =============================================

    def log_ingestion(
        self,
        entity_type: str,
        entity_count: int,
        status: str,
        error_message: Optional[str] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None
    ) -> None:
        """Log ingestion job to metadata table"""
        if started_at and completed_at:
            duration = int((completed_at - started_at).total_seconds())
        else:
            duration = None

        sql = text("""
            INSERT INTO metadata.ingestion_log (
                entity_type, entity_count, status, error_message,
                started_at, completed_at, duration_seconds
            )
            VALUES (
                :entity_type, :entity_count, :status, :error_message,
                :started_at, :completed_at, :duration_seconds
            )
        """)

        with self.get_session() as session:
            session.execute(sql, {
                'entity_type': entity_type,
                'entity_count': entity_count,
                'status': status,
                'error_message': error_message,
                'started_at': started_at or datetime.now(),
                'completed_at': completed_at or datetime.now(),
                'duration_seconds': duration
            })

    def get_ingestion_stats(self) -> List[Dict]:
        """Get ingestion statistics"""
        sql = text("SELECT * FROM metadata.get_ingestion_stats()")

        with self.get_session() as session:
            result = session.execute(sql)
            rows = result.fetchall()

        return [dict(row._mapping) for row in rows]

    def check_data_quality(self) -> List[Dict]:
        """Check data quality metrics"""
        sql = text("SELECT * FROM metadata.check_data_quality()")

        with self.get_session() as session:
            result = session.execute(sql)
            rows = result.fetchall()

        return [dict(row._mapping) for row in rows]


if __name__ == "__main__":
    # Test the database manager
    from dotenv import load_dotenv
    load_dotenv()

    db = DatabaseManager()

    logger.info("Testing database connection...")
    if db.test_connection():
        logger.info("✅ Connection successful!")

        # Test getting stats
        stats = db.get_ingestion_stats()
        logger.info(f"Ingestion stats: {len(stats)} entities tracked")

        # Test data quality
        quality = db.check_data_quality()
        logger.info(f"Data quality checks: {len(quality)} metrics")

    logger.info("🎉 Database test completed!")
