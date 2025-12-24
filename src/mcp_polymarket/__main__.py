"""Entry point for Polymarket MCP server."""

import asyncio
import logging
import sys
from dotenv import load_dotenv

from .config import PolymarketConfig
from .server import run_server

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point for Polymarket MCP server.

    Supports two operational modes:
    - Read-only: No credentials required, market data only
    - Trading: Requires private key, full CLOB + Gamma access
    """
    try:
        # Load environment variables from .env file
        load_dotenv()

        # Load configuration from environment
        logger.info("Loading Polymarket configuration...")
        config = PolymarketConfig.from_env()

        # Log operational mode
        mode_desc = config.get_mode_description()
        logger.info(f"Starting MCP server - {mode_desc}")

        if not config.enable_trading:
            logger.info("Running in READ-ONLY mode - Only market data tools available")
            logger.info("To enable trading, set POLYMARKET_PRIVATE_KEY in .env file")
        else:
            logger.info("Running in TRADING mode - Full CLOB + Gamma API access")
            logger.info(f"Chain ID: {config.chain_id}")

        # Run the server
        asyncio.run(run_server(config))

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        print("\nTip: Copy .env.example to .env and configure your settings", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
