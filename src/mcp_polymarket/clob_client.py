"""CLOB API client for Polymarket trading operations.

This client wraps the official py-clob-client SDK for trading functionality.
Requires authentication (private key).
"""

import logging
from typing import Any, Dict, List, Optional

# Optional import - only required for trading mode
try:
    from py_clob_client.client import ClobClient as PyClobClient
    from py_clob_client.clob_types import OrderArgs, MarketOrderArgs
    from py_clob_client.exceptions import PolyException
    CLOB_AVAILABLE = True
except ImportError:
    PyClobClient = None
    OrderArgs = None
    MarketOrderArgs = None
    PolyException = Exception
    CLOB_AVAILABLE = False

from .config import PolymarketConfig

logger = logging.getLogger(__name__)


class ClobAPIError(Exception):
    """Exception raised for CLOB API errors."""

    def __init__(self, message: str, error_code: Optional[str] = None, original_error: Optional[Exception] = None):
        self.message = message
        self.error_code = error_code
        self.original_error = original_error
        super().__init__(self.message)


class ClobClient:
    """Client for Polymarket CLOB API (trading operations).

    Wraps py-clob-client SDK and handles L1+L2 authentication automatically.
    """

    def __init__(self, config: PolymarketConfig):
        """Initialize CLOB client.

        Args:
            config: Polymarket configuration with private key

        Raises:
            ClobAPIError: If initialization fails
        """
        if not CLOB_AVAILABLE:
            raise ClobAPIError(
                "py-clob-client not installed. Install with: pip install py-clob-client"
            )

        if not config.private_key:
            raise ClobAPIError(
                "Private key required for CLOB client. "
                "Set POLYMARKET_PRIVATE_KEY in .env file."
            )

        try:
            logger.info(f"Initializing CLOB client (chain_id={config.chain_id})")

            # Initialize py-clob-client
            self.client = PyClobClient(
                host=config.clob_host,
                key=config.private_key,
                chain_id=config.chain_id,
                signature_type=config.signature_type,
                funder=config.funder
            )

            # Derive L2 API credentials automatically
            logger.info("Deriving L2 API credentials...")
            api_creds = self.client.create_or_derive_api_creds()
            self.client.set_api_creds(api_creds)

            logger.info("CLOB client initialized successfully")

        except PolyException as e:
            logger.error(f"Failed to initialize CLOB client: {e}")
            raise ClobAPIError(
                f"CLOB initialization failed: {e}",
                error_code="INIT_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error initializing CLOB client: {e}")
            raise ClobAPIError(
                f"Unexpected initialization error: {e}",
                original_error=e
            )

    # ============================================================================
    # Order Management
    # ============================================================================

    async def place_order(
        self,
        token_id: str,
        side: str,
        size: float,
        price: Optional[float] = None,
        order_type: str = "GTC"
    ) -> Dict[str, Any]:
        """Place an order on Polymarket.

        Args:
            token_id: Token ID for the outcome
            side: "BUY" or "SELL"
            size: Order size/quantity
            price: Limit price (0-1, required for GTC orders)
            order_type: "GTC" (limit), "FOK" (market), or "GTD"

        Returns:
            Order response with order_id and status

        Raises:
            ClobAPIError: If order placement fails
        """
        try:
            logger.info(f"Placing {side} order: {size} @ {price} (token_id={token_id[:10]}...)")

            order_type_upper = order_type.upper()
            side_upper = side.upper()

            if order_type_upper == "FOK":
                # Market order - use MarketOrderArgs
                market_args = MarketOrderArgs(
                    token_id=token_id,
                    amount=size,
                    side=side_upper,
                    price=price if price is not None else 0,
                    order_type="FOK"
                )
                signed_order = self.client.create_market_order(market_args)
            else:
                # Limit order (GTC, GTD) - use OrderArgs
                if price is None:
                    raise ClobAPIError(
                        "Price required for limit orders (GTC/GTD)",
                        error_code="PRICE_REQUIRED"
                    )
                order_args = OrderArgs(
                    token_id=token_id,
                    price=price,
                    size=size,
                    side=side_upper
                )
                signed_order = self.client.create_order(order_args)

            # Post the signed order
            response = self.client.post_order(signed_order, order_type_upper)

            logger.info(f"Order placed successfully: {response.get('orderID', 'unknown')}")
            return response

        except PolyException as e:
            logger.error(f"Order placement failed: {e}")
            raise ClobAPIError(
                f"Failed to place order: {e}",
                error_code="ORDER_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error placing order: {e}")
            raise ClobAPIError(
                f"Unexpected order error: {e}",
                original_error=e
            )

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Cancel a specific order.

        Args:
            order_id: Order ID to cancel

        Returns:
            Cancellation confirmation

        Raises:
            ClobAPIError: If cancellation fails
        """
        try:
            logger.info(f"Canceling order: {order_id}")
            response = self.client.cancel(order_id=order_id)
            logger.info(f"Order canceled: {order_id}")
            return response

        except PolyException as e:
            logger.error(f"Order cancellation failed: {e}")
            raise ClobAPIError(
                f"Failed to cancel order: {e}",
                error_code="CANCEL_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error canceling order: {e}")
            raise ClobAPIError(
                f"Unexpected cancellation error: {e}",
                original_error=e
            )

    async def cancel_all_orders(self) -> Dict[str, Any]:
        """Cancel all open orders.

        Returns:
            Cancellation summary

        Raises:
            ClobAPIError: If operation fails
        """
        try:
            logger.info("Canceling all open orders")
            response = self.client.cancel_all()
            logger.info(f"All orders canceled")
            return response

        except PolyException as e:
            logger.error(f"Cancel all failed: {e}")
            raise ClobAPIError(
                f"Failed to cancel all orders: {e}",
                error_code="CANCEL_ALL_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error canceling all orders: {e}")
            raise ClobAPIError(
                f"Unexpected cancel all error: {e}",
                original_error=e
            )

    async def get_open_orders(self) -> List[Dict[str, Any]]:
        """Get all open orders for the authenticated user.

        Returns:
            List of open orders

        Raises:
            ClobAPIError: If retrieval fails
        """
        try:
            logger.info("Fetching open orders")
            response = self.client.get_orders()
            logger.info(f"Retrieved {len(response)} open orders")
            return response

        except PolyException as e:
            logger.error(f"Failed to get open orders: {e}")
            raise ClobAPIError(
                f"Failed to retrieve open orders: {e}",
                error_code="GET_ORDERS_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error getting orders: {e}")
            raise ClobAPIError(
                f"Unexpected error retrieving orders: {e}",
                original_error=e
            )

    async def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """Get status of a specific order.

        Args:
            order_id: Order ID to check

        Returns:
            Order status details

        Raises:
            ClobAPIError: If retrieval fails
        """
        try:
            logger.info(f"Fetching order status: {order_id}")
            response = self.client.get_order(order_id=order_id)
            return response

        except PolyException as e:
            logger.error(f"Failed to get order status: {e}")
            raise ClobAPIError(
                f"Failed to get order status: {e}",
                error_code="GET_ORDER_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error getting order status: {e}")
            raise ClobAPIError(
                f"Unexpected error: {e}",
                original_error=e
            )

    # ============================================================================
    # Market Data (CLOB-specific)
    # ============================================================================

    async def get_order_book(self, token_id: str) -> Dict[str, Any]:
        """Get order book for a specific token/outcome.

        Args:
            token_id: Token ID for the outcome

        Returns:
            Order book with bids and asks

        Raises:
            ClobAPIError: If retrieval fails
        """
        try:
            logger.info(f"Fetching order book for token_id={token_id[:10]}...")
            response = self.client.get_order_book(token_id=token_id)

            # Convert OrderBookSummary to dict if needed
            if hasattr(response, '__dict__'):
                result = {}
                for key, value in response.__dict__.items():
                    if isinstance(value, list):
                        result[key] = [
                            item.__dict__ if hasattr(item, '__dict__') else item
                            for item in value
                        ]
                    else:
                        result[key] = value
                return result
            return response

        except PolyException as e:
            logger.error(f"Failed to get order book: {e}")
            raise ClobAPIError(
                f"Failed to get order book: {e}",
                error_code="GET_ORDERBOOK_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error getting order book: {e}")
            raise ClobAPIError(
                f"Unexpected error: {e}",
                original_error=e
            )

    async def get_market_trades(self, token_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent trades for a market.

        Args:
            token_id: Token ID for the outcome
            limit: Maximum number of trades to return

        Returns:
            List of recent trades

        Raises:
            ClobAPIError: If retrieval fails
        """
        try:
            logger.info(f"Fetching trades for token_id={token_id[:10]}... (limit={limit})")
            response = self.client.get_trades(token_id=token_id)

            # Limit results
            if isinstance(response, list) and len(response) > limit:
                response = response[:limit]

            return response

        except PolyException as e:
            logger.error(f"Failed to get trades: {e}")
            raise ClobAPIError(
                f"Failed to get trades: {e}",
                error_code="GET_TRADES_FAILED",
                original_error=e
            )
        except Exception as e:
            logger.error(f"Unexpected error getting trades: {e}")
            raise ClobAPIError(
                f"Unexpected error: {e}",
                original_error=e
            )
