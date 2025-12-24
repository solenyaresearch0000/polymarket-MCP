"""Gamma API client for Polymarket market data.

This client handles public market data endpoints that don't require authentication.
"""

import logging
from typing import Any, Dict, List, Optional
import httpx

logger = logging.getLogger(__name__)


class GammaAPIError(Exception):
    """Exception raised for Gamma API errors."""

    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.response_data = response_data
        super().__init__(self.message)


class GammaClient:
    """Client for Polymarket Gamma API (public market data)."""

    def __init__(self, base_url: str, timeout: int = 30):
        """Initialize Gamma API client.

        Args:
            base_url: Base URL for Gamma API (e.g., https://gamma-api.polymarket.com)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
        self._cache: Dict[str, Any] = {}

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def _request(self, method: str, endpoint: str, params: Optional[Dict] = None) -> Any:
        """Make HTTP request to Gamma API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            Parsed JSON response

        Raises:
            GammaAPIError: If request fails
        """
        url = f"{self.base_url}{endpoint}"

        try:
            response = await self.client.request(method, url, params=params)
            response.raise_for_status()

            # Parse response
            data = response.json()
            logger.debug(f"{method} {endpoint} - Success")
            return data

        except httpx.HTTPStatusError as e:
            status_code = e.response.status_code
            try:
                error_data = e.response.json()
                error_message = error_data.get("error", str(e))
            except Exception:
                error_message = e.response.text or str(e)

            logger.error(f"{method} {endpoint} - HTTP {status_code}: {error_message}")
            raise GammaAPIError(
                message=f"HTTP {status_code}: {error_message}",
                status_code=status_code,
                response_data=error_data if 'error_data' in locals() else None
            )

        except httpx.RequestError as e:
            logger.error(f"{method} {endpoint} - Request error: {e}")
            raise GammaAPIError(f"Request failed: {e}")

        except Exception as e:
            logger.error(f"{method} {endpoint} - Unexpected error: {e}")
            raise GammaAPIError(f"Unexpected error: {e}")

    # ============================================================================
    # Markets Endpoints
    # ============================================================================

    async def get_markets(
        self,
        limit: int = 100,
        offset: int = 0,
        closed: bool = False,
        archived: bool = False
    ) -> List[Dict[str, Any]]:
        """Get list of prediction markets.

        Args:
            limit: Maximum number of markets to return (default: 100)
            offset: Offset for pagination (default: 0)
            closed: Include closed markets (default: False)
            archived: Include archived markets (default: False)

        Returns:
            List of market dictionaries

        API Docs: https://docs.polymarket.com/developers/gamma-markets-api/overview
        """
        params = {
            "limit": limit,
            "offset": offset,
            "closed": str(closed).lower(),
            "archived": str(archived).lower()
        }

        logger.info(f"Fetching markets (limit={limit}, offset={offset}, closed={closed})")
        return await self._request("GET", "/markets", params=params)

    async def get_market(self, condition_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific market.

        Args:
            condition_id: Unique condition/market ID

        Returns:
            Market details dictionary

        API Docs: https://docs.polymarket.com/developers/gamma-markets-api/overview
        """
        logger.info(f"Fetching market details for condition_id={condition_id}")
        return await self._request("GET", f"/markets/{condition_id}")

    async def search_markets(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search markets by keyword.

        Args:
            query: Search query string
            limit: Maximum results to return

        Returns:
            List of matching markets
        """
        params = {"query": query, "limit": limit}
        logger.info(f"Searching markets for query='{query}'")
        return await self._request("GET", "/search/markets", params=params)

    # ============================================================================
    # Events Endpoints
    # ============================================================================

    async def get_events(
        self,
        limit: int = 100,
        offset: int = 0,
        closed: bool = False,
        archived: bool = False
    ) -> List[Dict[str, Any]]:
        """Get list of events (collections of markets).

        Args:
            limit: Maximum number of events to return
            offset: Offset for pagination
            closed: Include closed events
            archived: Include archived events

        Returns:
            List of event dictionaries
        """
        params = {
            "limit": limit,
            "offset": offset,
            "closed": str(closed).lower(),
            "archived": str(archived).lower()
        }

        logger.info(f"Fetching events (limit={limit}, offset={offset})")
        return await self._request("GET", "/events", params=params)

    async def get_event(self, event_slug: str) -> Dict[str, Any]:
        """Get detailed information about a specific event.

        Args:
            event_slug: Event slug identifier

        Returns:
            Event details dictionary
        """
        logger.info(f"Fetching event details for slug={event_slug}")
        return await self._request("GET", f"/events/{event_slug}")

    # ============================================================================
    # Sampling/Simplified Endpoints
    # ============================================================================

    async def get_simplified_markets(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get simplified market data (useful for quick overview).

        Args:
            limit: Number of markets to return

        Returns:
            Simplified market list with key fields only
        """
        markets = await self.get_markets(limit=limit, closed=False)

        # Simplify response - extract key fields
        simplified = []
        for market in markets:
            simplified.append({
                "condition_id": market.get("condition_id"),
                "question": market.get("question"),
                "description": market.get("description"),
                "end_date": market.get("end_date_iso"),
                "volume": market.get("volume"),
                "liquidity": market.get("liquidity"),
                "outcome_prices": market.get("outcome_prices", [])
            })

        return simplified
