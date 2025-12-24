"""Polymarket MCP Server - Prediction markets trading and data access.

This package provides an MCP (Model Context Protocol) server for Polymarket,
enabling AI assistants to interact with prediction markets.

Features:
- Market data access via Gamma API (public, no auth required)
- Trading operations via CLOB API (requires private key)
- Dual-mode support: read-only or trading
- 12 MCP tools for comprehensive market interaction

Modes:
- Read-Only: Market data, events, search (no credentials needed)
- Trading: Full access including order placement (requires POLYMARKET_PRIVATE_KEY)
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__license__ = "MIT"

from .config import PolymarketConfig
from .server import create_polymarket_server, run_server
from .gamma_client import GammaClient, GammaAPIError
from .clob_client import ClobClient, ClobAPIError

__all__ = [
    "PolymarketConfig",
    "create_polymarket_server",
    "run_server",
    "GammaClient",
    "GammaAPIError",
    "ClobClient",
    "ClobAPIError",
]
