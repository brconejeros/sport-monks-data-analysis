#!/usr/bin/env python3
"""
Main ingestion script for SportMonks data
Fetches data from API and stores in database
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional
import argparse
from loguru import logger
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sportmonks_client import SportMonksClient
from database import DatabaseManager


class SportMonksIngestion:
    """Main ingestion orchestrator"""

    def __init__(self):
        """Initialize ingestion with API client and database"""
        load_dotenv()

        # Setup logging
        log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
        os.makedirs(log_dir, exist_ok=True)

        logger.add(
            os.path.join(log_dir, "ingestion_{time}.log"),
            rotation="1 day",
            retention="30 days",
            level="INFO"
        )

        self.client = SportMonksClient()
        self.db = DatabaseManager()

        logger.info("=" * 60)
        logger.info("SportMonks Data Ingestion Started")
        logger.info("=" * 60)

    def ingest_leagues(self) -> int:
        """
        Ingest all leagues

        Returns:
            Number of leagues ingested
        """
        logger.info("📊 Starting leagues ingestion...")
        started_at = datetime.now()

        try:
            # Fetch from API
            leagues = self.client.get_all_leagues(include='country,seasons')
            logger.info(f"Fetched {len(leagues)} leagues from API")

            # Save raw data
            count = self.db.save_raw_leagues(leagues)

            # Transform to staging
            self.db.transform_raw_to_staging_leagues()

            # Log success
            self.db.log_ingestion(
                entity_type='leagues',
                entity_count=count,
                status='success',
                started_at=started_at,
                completed_at=datetime.now()
            )

            logger.info(f"✅ Leagues ingestion completed: {count} records")
            return count

        except Exception as e:
            logger.error(f"❌ Leagues ingestion failed: {e}")
            self.db.log_ingestion(
                entity_type='leagues',
                entity_count=0,
                status='failed',
                error_message=str(e),
                started_at=started_at,
                completed_at=datetime.now()
            )
            raise

    def ingest_teams(self, season_id: Optional[int] = None) -> int:
        """
        Ingest teams for a season or all teams

        Args:
            season_id: Optional season ID to filter

        Returns:
            Number of teams ingested
        """
        logger.info(f"⚽ Starting teams ingestion (season: {season_id or 'all'})...")
        started_at = datetime.now()

        try:
            if season_id:
                teams = self.client.get_teams_by_season(season_id, include='venue,country')
            else:
                # For MVP, we'll fetch teams from a major league season
                # In production, you'd iterate through all active seasons
                logger.warning("No season_id provided, skipping teams ingestion")
                return 0

            logger.info(f"Fetched {len(teams)} teams from API")

            # Save raw data
            count = self.db.save_raw_teams(teams)

            # Transform to staging
            self.db.transform_raw_to_staging_teams()

            # Log success
            self.db.log_ingestion(
                entity_type='teams',
                entity_count=count,
                status='success',
                started_at=started_at,
                completed_at=datetime.now()
            )

            logger.info(f"✅ Teams ingestion completed: {count} records")
            return count

        except Exception as e:
            logger.error(f"❌ Teams ingestion failed: {e}")
            self.db.log_ingestion(
                entity_type='teams',
                entity_count=0,
                status='failed',
                error_message=str(e),
                started_at=started_at,
                completed_at=datetime.now()
            )
            raise

    def ingest_fixtures(self, days_back: int = 7, days_forward: int = 7) -> int:
        """
        Ingest fixtures for a date range

        Args:
            days_back: Days to look back
            days_forward: Days to look forward

        Returns:
            Number of fixtures ingested
        """
        logger.info(f"🏟️  Starting fixtures ingestion ({days_back} days back, {days_forward} days forward)...")
        started_at = datetime.now()

        try:
            # Calculate date range
            start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            end_date = (datetime.now() + timedelta(days=days_forward)).strftime('%Y-%m-%d')

            logger.info(f"Date range: {start_date} to {end_date}")

            # Fetch from API
            fixtures = self.client.get_fixtures_by_date_range(
                start_date,
                end_date,
                include='participants,scores,venue,referee'
            )
            logger.info(f"Fetched {len(fixtures)} fixtures from API")

            # Save raw data
            count = self.db.save_raw_fixtures(fixtures)

            # Transform to staging
            self.db.transform_raw_to_staging_fixtures()

            # Log success
            self.db.log_ingestion(
                entity_type='fixtures',
                entity_count=count,
                status='success',
                started_at=started_at,
                completed_at=datetime.now()
            )

            logger.info(f"✅ Fixtures ingestion completed: {count} records")
            return count

        except Exception as e:
            logger.error(f"❌ Fixtures ingestion failed: {e}")
            self.db.log_ingestion(
                entity_type='fixtures',
                entity_count=0,
                status='failed',
                error_message=str(e),
                started_at=started_at,
                completed_at=datetime.now()
            )
            raise

    def ingest_livescores(self) -> int:
        """
        Ingest current livescores

        Returns:
            Number of livescores ingested
        """
        logger.info("⚡ Starting livescores ingestion...")
        started_at = datetime.now()

        try:
            # Fetch from API
            livescores = self.client.get_livescores(include='participants,scores')
            logger.info(f"Fetched {len(livescores)} livescores from API")

            # Save raw data (no transformation needed for now)
            count = self.db.save_raw_livescores(livescores)

            # Log success
            self.db.log_ingestion(
                entity_type='livescores',
                entity_count=count,
                status='success',
                started_at=started_at,
                completed_at=datetime.now()
            )

            logger.info(f"✅ Livescores ingestion completed: {count} records")
            return count

        except Exception as e:
            logger.error(f"❌ Livescores ingestion failed: {e}")
            self.db.log_ingestion(
                entity_type='livescores',
                entity_count=0,
                status='failed',
                error_message=str(e),
                started_at=started_at,
                completed_at=datetime.now()
            )
            raise

    def ingest_standings(self, season_id: int) -> int:
        """
        Ingest standings for a season

        Args:
            season_id: Season ID

        Returns:
            Number of standings ingested
        """
        logger.info(f"📊 Starting standings ingestion for season {season_id}...")
        started_at = datetime.now()

        try:
            # Fetch from API
            standings = self.client.get_standings_by_season(season_id)
            logger.info(f"Fetched {len(standings)} standings from API")

            # Save raw data
            count = self.db.save_raw_standings(standings)

            # Log success
            self.db.log_ingestion(
                entity_type='standings',
                entity_count=count,
                status='success',
                started_at=started_at,
                completed_at=datetime.now()
            )

            logger.info(f"✅ Standings ingestion completed: {count} records")
            return count

        except Exception as e:
            logger.error(f"❌ Standings ingestion failed: {e}")
            self.db.log_ingestion(
                entity_type='standings',
                entity_count=0,
                status='failed',
                error_message=str(e),
                started_at=started_at,
                completed_at=datetime.now()
            )
            raise

    def run_full_ingestion(self):
        """Run full ingestion pipeline"""
        logger.info("🚀 Starting FULL ingestion pipeline...")
        started_at = datetime.now()

        try:
            # 1. Ingest leagues first
            leagues_count = self.ingest_leagues()

            # 2. Ingest fixtures (past week + next week)
            fixtures_count = self.ingest_fixtures(days_back=7, days_forward=7)

            # 3. Ingest livescores
            livescores_count = self.ingest_livescores()

            # 4. Refresh analytics
            logger.info("📊 Refreshing analytics...")
            self.db.refresh_team_performance()

            # Summary
            elapsed = (datetime.now() - started_at).total_seconds()
            logger.info("=" * 60)
            logger.info("✅ FULL INGESTION COMPLETED")
            logger.info(f"Leagues: {leagues_count}")
            logger.info(f"Fixtures: {fixtures_count}")
            logger.info(f"Livescores: {livescores_count}")
            logger.info(f"Duration: {elapsed:.2f}s")
            logger.info("=" * 60)

        except Exception as e:
            logger.error(f"❌ Full ingestion failed: {e}")
            raise

    def run_incremental_ingestion(self):
        """Run incremental ingestion (for scheduled jobs)"""
        logger.info("🔄 Starting INCREMENTAL ingestion...")
        started_at = datetime.now()

        try:
            # 1. Update fixtures (yesterday, today, tomorrow)
            fixtures_count = self.ingest_fixtures(days_back=1, days_forward=1)

            # 2. Update livescores
            livescores_count = self.ingest_livescores()

            # 3. Refresh analytics
            self.db.refresh_team_performance()

            # Summary
            elapsed = (datetime.now() - started_at).total_seconds()
            logger.info("=" * 60)
            logger.info("✅ INCREMENTAL INGESTION COMPLETED")
            logger.info(f"Fixtures: {fixtures_count}")
            logger.info(f"Livescores: {livescores_count}")
            logger.info(f"Duration: {elapsed:.2f}s")
            logger.info("=" * 60)

        except Exception as e:
            logger.error(f"❌ Incremental ingestion failed: {e}")
            raise

    def show_stats(self):
        """Show ingestion statistics"""
        logger.info("📊 Fetching statistics...")

        # Ingestion stats
        stats = self.db.get_ingestion_stats()
        logger.info("\n" + "=" * 60)
        logger.info("INGESTION STATISTICS")
        logger.info("=" * 60)

        for stat in stats:
            logger.info(
                f"{stat['entity']:12} | "
                f"Total: {stat['total_records']:6} | "
                f"Today: {stat['today_records']:4} | "
                f"Last: {stat['last_ingestion']}"
            )

        # Data quality
        quality = self.db.check_data_quality()
        logger.info("\n" + "=" * 60)
        logger.info("DATA QUALITY METRICS")
        logger.info("=" * 60)

        for metric in quality:
            logger.info(
                f"{metric['table_name']:30} | "
                f"{metric['metric']:20} | "
                f"{metric['value']:8} | "
                f"{metric['status']}"
            )

        logger.info("=" * 60)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='SportMonks Data Ingestion')

    parser.add_argument(
        'mode',
        choices=['full', 'incremental', 'leagues', 'fixtures', 'livescores', 'stats'],
        help='Ingestion mode'
    )

    parser.add_argument(
        '--days-back',
        type=int,
        default=7,
        help='Days to look back for fixtures (default: 7)'
    )

    parser.add_argument(
        '--days-forward',
        type=int,
        default=7,
        help='Days to look forward for fixtures (default: 7)'
    )

    args = parser.parse_args()

    # Initialize ingestion
    ingestion = SportMonksIngestion()

    # Run based on mode
    if args.mode == 'full':
        ingestion.run_full_ingestion()
    elif args.mode == 'incremental':
        ingestion.run_incremental_ingestion()
    elif args.mode == 'leagues':
        ingestion.ingest_leagues()
    elif args.mode == 'fixtures':
        ingestion.ingest_fixtures(args.days_back, args.days_forward)
    elif args.mode == 'livescores':
        ingestion.ingest_livescores()
    elif args.mode == 'stats':
        ingestion.show_stats()

    logger.info("🎉 Done!")


if __name__ == "__main__":
    main()
