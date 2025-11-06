"""
SportMonks API Client
Handles authentication, rate limiting, and API requests
"""

import os
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential


class SportMonksClient:
    """Client for interacting with SportMonks API v3"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        rate_limit: int = 3000
    ):
        """
        Initialize SportMonks API client

        Args:
            api_key: API key for authentication
            base_url: Base URL for API (default: v3 football)
            rate_limit: Requests per hour limit
        """
        self.api_key = api_key or os.getenv('SPORTMONKS_API_KEY')
        self.base_url = base_url or os.getenv(
            'SPORTMONKS_API_URL',
            'https://api.sportmonks.com/v3/football'
        )
        self.rate_limit = rate_limit

        if not self.api_key:
            raise ValueError("SPORTMONKS_API_KEY not found in environment variables")

        # Setup session with retries
        self.session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 3600 / rate_limit  # seconds between requests

        logger.info(f"SportMonks client initialized with rate limit: {rate_limit}/hour")

    def _wait_for_rate_limit(self):
        """Ensure we don't exceed rate limit"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            sleep_time = self.min_request_interval - elapsed
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
            time.sleep(sleep_time)
        self.last_request_time = time.time()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Make HTTP request to API with retry logic

        Args:
            endpoint: API endpoint (without base URL)
            params: Query parameters

        Returns:
            JSON response as dict
        """
        self._wait_for_rate_limit()

        url = f"{self.base_url}/{endpoint}"
        headers = {
            'Authorization': self.api_key,
            'Accept': 'application/json'
        }

        logger.debug(f"Making request to: {endpoint}")

        try:
            response = self.session.get(
                url,
                headers=headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()

            # Log rate limit info if available
            if 'rate_limit' in data:
                logger.info(f"Rate limit: {data['rate_limit']}")

            return data

        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error: {e}")
            logger.error(f"Response: {e.response.text if hasattr(e, 'response') else 'N/A'}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            raise

    def get_all_leagues(self, include: Optional[str] = None) -> List[Dict]:
        """
        Get all leagues

        Args:
            include: Comma-separated list of includes (e.g., 'country,seasons')

        Returns:
            List of league dictionaries
        """
        params = {}
        if include:
            params['include'] = include

        response = self._make_request('leagues', params)
        return response.get('data', [])

    def get_teams_by_season(self, season_id: int, include: Optional[str] = None) -> List[Dict]:
        """
        Get all teams for a season

        Args:
            season_id: Season ID
            include: Comma-separated list of includes

        Returns:
            List of team dictionaries
        """
        params = {}
        if include:
            params['include'] = include

        response = self._make_request(f'teams/seasons/{season_id}', params)
        return response.get('data', [])

    def get_fixtures_by_date_range(
        self,
        start_date: str,
        end_date: str,
        include: Optional[str] = None
    ) -> List[Dict]:
        """
        Get fixtures between two dates

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            include: Comma-separated list of includes

        Returns:
            List of fixture dictionaries
        """
        params = {
            'filter[between]': f'{start_date},{end_date}'
        }
        if include:
            params['include'] = include

        response = self._make_request('fixtures', params)
        return response.get('data', [])

    def get_livescores(self, include: Optional[str] = None) -> List[Dict]:
        """
        Get current livescores

        Args:
            include: Comma-separated list of includes

        Returns:
            List of livescore dictionaries
        """
        params = {}
        if include:
            params['include'] = include

        response = self._make_request('livescores', params)
        return response.get('data', [])

    def get_livescores_inplay(self, include: Optional[str] = None) -> List[Dict]:
        """
        Get only in-play livescores

        Args:
            include: Comma-separated list of includes

        Returns:
            List of livescore dictionaries
        """
        params = {}
        if include:
            params['include'] = include

        response = self._make_request('livescores/inplay', params)
        return response.get('data', [])

    def get_standings_by_season(self, season_id: int) -> List[Dict]:
        """
        Get standings for a season

        Args:
            season_id: Season ID

        Returns:
            List of standing dictionaries
        """
        response = self._make_request(f'standings/seasons/{season_id}')
        return response.get('data', [])

    def get_players_by_team(self, team_id: int, include: Optional[str] = None) -> List[Dict]:
        """
        Get players for a team

        Args:
            team_id: Team ID
            include: Comma-separated list of includes

        Returns:
            List of player dictionaries
        """
        params = {}
        if include:
            params['include'] = include

        response = self._make_request(f'players/teams/{team_id}', params)
        return response.get('data', [])

    def search_teams(self, name: str) -> List[Dict]:
        """
        Search teams by name

        Args:
            name: Team name to search

        Returns:
            List of team dictionaries
        """
        response = self._make_request(f'teams/search/{name}')
        return response.get('data', [])

    def get_fixture_by_id(self, fixture_id: int, include: Optional[str] = None) -> Dict:
        """
        Get single fixture by ID

        Args:
            fixture_id: Fixture ID
            include: Comma-separated list of includes

        Returns:
            Fixture dictionary
        """
        params = {}
        if include:
            params['include'] = include

        response = self._make_request(f'fixtures/{fixture_id}', params)
        return response.get('data', {})


if __name__ == "__main__":
    # Test the client
    from dotenv import load_dotenv
    load_dotenv()

    client = SportMonksClient()

    logger.info("Testing SportMonks API Client...")

    # Test getting leagues
    leagues = client.get_all_leagues()
    logger.info(f"✅ Found {len(leagues)} leagues")

    if leagues:
        logger.info(f"First league: {leagues[0].get('name', 'N/A')}")

    # Test getting livescores
    livescores = client.get_livescores()
    logger.info(f"✅ Found {len(livescores)} livescores")

    logger.info("🎉 API client test completed!")
