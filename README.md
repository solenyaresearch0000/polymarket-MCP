# Polymarket MCP Server

**Model Context Protocol server for Polymarket prediction markets**

Enables AI assistants (Claude Code, Claude Desktop) to interact with Polymarket for market data analysis and automated trading.

## Features

### Dual-Mode Operation
- **Read-Only Mode**: Market data access without credentials (Gamma API)
- **Trading Mode**: Full trading capabilities with private key (CLOB API)

### 12 MCP Tools

**Market Data (Gamma API - No Auth Required)**
1. `get_markets` - List/filter prediction markets
2. `get_market_details` - Detailed market information by condition_id
3. `search_markets` - Search markets by keyword
4. `get_events` - List market events
5. `get_event_details` - Event details by slug

**Trading (CLOB API - Requires Private Key)**
6. `place_order` - Place limit/market orders
7. `cancel_order` - Cancel specific order
8. `cancel_all_orders` - Cancel all open orders
9. `get_open_orders` - List user's open orders
10. `get_order_status` - Check order status
11. `get_order_book` - View order book for token
12. `get_market_trades` - Recent trades for market

## Installation

### Prerequisites
- Python 3.10+
- pip or uv (recommended)

### Install Package

```bash
# Using pip
pip install -e .

# Using uv (faster)
uv pip install -e .
```

## Quick Start

### 1. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# For read-only mode: Leave POLYMARKET_PRIVATE_KEY blank
# For trading mode: Add your Ethereum private key
```

### 2. Claude Code Integration

Add to Claude Code's MCP settings:

```bash
# Method 1: Using installed package
claude mcp add polymarket --command "python -m mcp_polymarket"

# Method 2: Direct path
claude mcp add polymarket --command "python /path/to/mcp-polymarket/src/mcp_polymarket/__main__.py"
```

### 3. Test the Server

```bash
# Run server directly
python -m mcp_polymarket

# Or use installed command
mcp-polymarket
```

## Configuration

### Environment Variables

```bash
# ============================================================================
# TRADING MODE (Optional)
# ============================================================================
# Leave blank for read-only mode
POLYMARKET_PRIVATE_KEY=0x...

# Proxy wallet settings (optional - only for Magic Link, Gnosis Safe)
POLYMARKET_FUNDER=0x...
POLYMARKET_SIGNATURE_TYPE=0  # 0=EOA, 1=POLY_PROXY, 2=POLY_GNOSIS_SAFE

# Network
POLYMARKET_CHAIN_ID=137  # 137=Polygon mainnet, 80002=Polygon testnet

# ============================================================================
# ADVANCED (Optional)
# ============================================================================
# API timeout in seconds (default: 30)
# POLYMARKET_API_TIMEOUT=30
```

## Usage Examples

### In Claude Code

```
# Market research
Get the top 10 most liquid prediction markets

# Search for specific topics
Search for markets related to "2024 election"

# View market details
Show me details for market condition_id 0x123...

# Trading (requires private key)
Place a buy order for 100 shares at 0.52 price on token_id 21742...

# Check your positions
Show me my open orders
```

## API Documentation

### Gamma API (Market Data)
- **Base URL**: https://gamma-api.polymarket.com
- **Auth**: None required (public endpoints)
- **Rate Limits**: Generous for public data
- **Docs**: https://docs.polymarket.com/developers/gamma-markets-api

### CLOB API (Trading)
- **Base URL**: https://clob.polymarket.com
- **Auth**: L1 (wallet signature) + L2 (API keys, auto-derived)
- **SDK**: py-clob-client (official Python SDK)
- **Docs**: https://docs.polymarket.com/developers/CLOB

## Architecture

```
mcp-polymarket/
├── src/mcp_polymarket/
│   ├── __init__.py           # Package exports
│   ├── __main__.py           # Entry point
│   ├── config.py             # Configuration management
│   ├── server.py             # MCP server + tool registration
│   ├── gamma_client.py       # Gamma API client (httpx)
│   ├── clob_client.py        # CLOB API client (py-clob-client)
│   └── models.py             # Pydantic validation models
├── tests/                    # Test suite
├── pyproject.toml            # Package configuration
├── .env.example              # Environment template
└── README.md                 # This file
```

## Security

- **Never commit `.env` file** - Contains private keys
- **`.gitignore` protects credentials** - Already configured
- **Private keys masked in logs** - No key exposure in error messages
- **Optional trading mode** - Can run read-only without any credentials

## Development

### Run Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests with coverage
pytest

# Run specific test file
pytest tests/test_gamma_client.py
```

### Code Quality

```bash
# Format code
black src/

# Lint code
ruff check src/
```

## Troubleshooting

### Server won't start

- Check Python version (3.10+ required)
- Verify dependencies installed: `pip list | grep mcp`
- Check .env file exists and is valid

### Authentication errors

- Verify POLYMARKET_PRIVATE_KEY is correct
- Check POLYMARKET_CHAIN_ID matches your wallet network
- For proxy wallets, ensure POLYMARKET_FUNDER is set

### No trading tools available

- Trading disabled if POLYMARKET_PRIVATE_KEY is blank
- This is normal for read-only mode
- Set private key in .env to enable trading

## Resources

- **Polymarket Docs**: https://docs.polymarket.com
- **py-clob-client**: https://github.com/Polymarket/py-clob-client
- **MCP Protocol**: https://modelcontextprotocol.io
- **Claude Code**: https://claude.ai/code

## License

MIT License - See LICENSE file

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## Support

- **Docs**: https://docs.polymarket.com
- **Claude Code Help**: https://claude.ai/code

---

**Built with**:
- Python 3.10+
- MCP SDK
- py-clob-client (official Polymarket SDK)
- httpx (async HTTP)
- Pydantic (validation)
