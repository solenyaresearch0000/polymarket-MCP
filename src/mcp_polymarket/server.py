"""MCP Server implementation for Polymarket prediction markets."""

import logging
import json
from typing import Any, Dict, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from pydantic import ValidationError

from .config import PolymarketConfig
from .gamma_client import GammaClient, GammaAPIError
from .clob_client import ClobClient, ClobAPIError
from .models import (
    PlaceOrderRequest,
    CancelOrderRequest,
    GetOrderStatusRequest,
    GetOrderBookRequest,
    GetMarketTradesRequest,
    GetMarketsRequest,
    GetMarketDetailsRequest,
    SearchMarketsRequest,
    GetEventsRequest,
    GetEventDetailsRequest,
    APIError
)

logger = logging.getLogger(__name__)


def create_polymarket_server(config: PolymarketConfig) -> Server:
    """Create and configure the Polymarket MCP server.

    Args:
        config: Polymarket configuration

    Returns:
        Configured MCP Server instance with dual-mode support
    """
    server = Server("polymarket")

    # Initialize Gamma client (always available for market data)
    gamma_client = GammaClient(
        base_url=config.gamma_host,
        timeout=config.api_timeout
    )

    # Initialize CLOB client (only if trading enabled)
    clob_client = None
    if config.enable_trading:
        try:
            clob_client = ClobClient(config)
            logger.info("CLOB client initialized - Trading mode active")
        except ClobAPIError as e:
            logger.warning(f"CLOB client initialization failed: {e}")
            logger.warning("Server will run in read-only mode")

    def create_error_response(error: str, error_code: Optional[str] = None) -> str:
        """Create a structured error response."""
        error_response = APIError(error=error, error_code=error_code)
        return error_response.model_dump_json()

    @server.list_tools()
    async def list_tools() -> list[types.Tool]:
        """List all available tools based on operational mode."""
        # Gamma API tools (always available)
        tools = [
            types.Tool(
                name="get_markets",
                description="List prediction markets with filtering options (limit, offset, closed, archived)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Maximum markets to return (1-500)",
                            "minimum": 1,
                            "maximum": 500,
                            "default": 100
                        },
                        "offset": {
                            "type": "integer",
                            "description": "Offset for pagination",
                            "minimum": 0,
                            "default": 0
                        },
                        "closed": {
                            "type": "boolean",
                            "description": "Include closed markets",
                            "default": False
                        },
                        "archived": {
                            "type": "boolean",
                            "description": "Include archived markets",
                            "default": False
                        }
                    },
                    "required": []
                }
            ),
            types.Tool(
                name="get_market_details",
                description="Get detailed information about a specific market by condition_id",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "condition_id": {
                            "type": "string",
                            "description": "Market condition ID",
                            "minLength": 1
                        }
                    },
                    "required": ["condition_id"]
                }
            ),
            types.Tool(
                name="search_markets",
                description="Search markets by keyword or phrase",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query",
                            "minLength": 1
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum results (1-100)",
                            "minimum": 1,
                            "maximum": 100,
                            "default": 20
                        }
                    },
                    "required": ["query"]
                }
            ),
            types.Tool(
                name="get_events",
                description="List events (collections of related markets)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Maximum events to return (1-500)",
                            "minimum": 1,
                            "maximum": 500,
                            "default": 100
                        },
                        "offset": {
                            "type": "integer",
                            "description": "Offset for pagination",
                            "minimum": 0,
                            "default": 0
                        },
                        "closed": {
                            "type": "boolean",
                            "description": "Include closed events",
                            "default": False
                        }
                    },
                    "required": []
                }
            ),
            types.Tool(
                name="get_event_details",
                description="Get detailed information about a specific event by slug",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "event_slug": {
                            "type": "string",
                            "description": "Event slug identifier",
                            "minLength": 1
                        }
                    },
                    "required": ["event_slug"]
                }
            ),
        ]

        # Add CLOB tools only if trading is enabled
        if clob_client:
            trading_tools = [
                types.Tool(
                    name="place_order",
                    description="Place a limit or market order on Polymarket CLOB",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "token_id": {
                                "type": "string",
                                "description": "Token ID for the outcome",
                                "minLength": 1
                            },
                            "side": {
                                "type": "string",
                                "enum": ["BUY", "SELL"],
                                "description": "Order side"
                            },
                            "size": {
                                "type": "number",
                                "description": "Order size/quantity",
                                "exclusiveMinimum": 0
                            },
                            "price": {
                                "type": "number",
                                "description": "Limit price (0-1, required for GTC)",
                                "minimum": 0,
                                "maximum": 1
                            },
                            "order_type": {
                                "type": "string",
                                "enum": ["GTC", "FOK", "GTD"],
                                "description": "Order type (GTC=limit, FOK=market)",
                                "default": "GTC"
                            }
                        },
                        "required": ["token_id", "side", "size"]
                    }
                ),
                types.Tool(
                    name="cancel_order",
                    description="Cancel a specific order by ID",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "Order ID to cancel",
                                "minLength": 1
                            }
                        },
                        "required": ["order_id"]
                    }
                ),
                types.Tool(
                    name="cancel_all_orders",
                    description="Cancel all open orders",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                types.Tool(
                    name="get_open_orders",
                    description="Get all open orders for the authenticated user",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                types.Tool(
                    name="get_order_status",
                    description="Get status of a specific order by ID",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "Order ID to check",
                                "minLength": 1
                            }
                        },
                        "required": ["order_id"]
                    }
                ),
                types.Tool(
                    name="get_order_book",
                    description="Get current order book (bids/asks) for a token",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "token_id": {
                                "type": "string",
                                "description": "Token ID for the outcome",
                                "minLength": 1
                            }
                        },
                        "required": ["token_id"]
                    }
                ),
                types.Tool(
                    name="get_market_trades",
                    description="Get recent trades for a market",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "token_id": {
                                "type": "string",
                                "description": "Token ID for the outcome",
                                "minLength": 1
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum trades to return",
                                "minimum": 1,
                                "maximum": 1000,
                                "default": 100
                            }
                        },
                        "required": ["token_id"]
                    }
                ),
            ]
            tools.extend(trading_tools)

        return tools

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
        """Handle tool calls with validation and error handling."""
        try:
            # ================================================================
            # Gamma API Tools (Market Data)
            # ================================================================

            if name == "get_markets":
                # Validate with Pydantic
                request = GetMarketsRequest(**arguments)
                result = await gamma_client.get_markets(
                    limit=request.limit,
                    offset=request.offset,
                    closed=request.closed,
                    archived=request.archived
                )
                return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

            elif name == "get_market_details":
                request = GetMarketDetailsRequest(**arguments)
                result = await gamma_client.get_market(request.condition_id)
                return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

            elif name == "search_markets":
                request = SearchMarketsRequest(**arguments)
                result = await gamma_client.search_markets(request.query, request.limit)
                return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

            elif name == "get_events":
                request = GetEventsRequest(**arguments)
                result = await gamma_client.get_events(
                    limit=request.limit,
                    offset=request.offset,
                    closed=request.closed
                )
                return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

            elif name == "get_event_details":
                request = GetEventDetailsRequest(**arguments)
                result = await gamma_client.get_event(request.event_slug)
                return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

            # ================================================================
            # CLOB API Tools (Trading)
            # ================================================================

            elif name in ["place_order", "cancel_order", "cancel_all_orders",
                         "get_open_orders", "get_order_status", "get_order_book", "get_market_trades"]:
                if not clob_client:
                    error_msg = (
                        "Trading tools not available. "
                        "Set POLYMARKET_PRIVATE_KEY in .env to enable trading mode."
                    )
                    return [types.TextContent(type="text", text=create_error_response(error_msg, "TRADING_DISABLED"))]

                if name == "place_order":
                    request = PlaceOrderRequest(**arguments)
                    result = await clob_client.place_order(
                        token_id=request.token_id,
                        side=request.side,
                        size=request.size,
                        price=request.price,
                        order_type=request.order_type
                    )
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

                elif name == "cancel_order":
                    request = CancelOrderRequest(**arguments)
                    result = await clob_client.cancel_order(request.order_id)
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

                elif name == "cancel_all_orders":
                    result = await clob_client.cancel_all_orders()
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

                elif name == "get_open_orders":
                    result = await clob_client.get_open_orders()
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

                elif name == "get_order_status":
                    request = GetOrderStatusRequest(**arguments)
                    result = await clob_client.get_order_status(request.order_id)
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

                elif name == "get_order_book":
                    request = GetOrderBookRequest(**arguments)
                    result = await clob_client.get_order_book(request.token_id)
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

                elif name == "get_market_trades":
                    request = GetMarketTradesRequest(**arguments)
                    result = await clob_client.get_market_trades(request.token_id, request.limit)
                    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

            else:
                error_msg = f"Unknown tool: {name}"
                return [types.TextContent(type="text", text=create_error_response(error_msg, "UNKNOWN_TOOL"))]

        except ValidationError as e:
            logger.error(f"Validation error in {name}: {e}")
            return [types.TextContent(type="text", text=create_error_response(str(e), "VALIDATION_ERROR"))]

        except (GammaAPIError, ClobAPIError) as e:
            logger.error(f"API error in {name}: {e}")
            return [types.TextContent(type="text", text=create_error_response(str(e), e.error_code if hasattr(e, 'error_code') else "API_ERROR"))]

        except Exception as e:
            logger.error(f"Unexpected error in {name}: {e}", exc_info=True)
            return [types.TextContent(type="text", text=create_error_response(f"Unexpected error: {e}", "INTERNAL_ERROR"))]

    # Store clients for cleanup
    server._gamma_client = gamma_client
    server._clob_client = clob_client

    return server


async def run_server(config: PolymarketConfig):
    """Run the Polymarket MCP server with stdio transport.

    Args:
        config: Polymarket configuration
    """
    server = create_polymarket_server(config)

    logger.info(f"Starting Polymarket MCP server - {config.get_mode_description()}")

    try:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())
    finally:
        # Cleanup
        if hasattr(server, '_gamma_client'):
            await server._gamma_client.close()
            logger.info("Gamma client closed")

        logger.info("Server shutdown complete")
