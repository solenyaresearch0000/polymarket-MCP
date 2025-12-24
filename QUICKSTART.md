# Polymarket MCP - 5-Minute Quickstart

Get up and running with Polymarket MCP in 5 minutes or less.

## Step 1: Install (30 seconds)

```bash
cd /home/user/Desktop/claude/mcp-polymarket
pip install -e .
```

## Step 2: Configure (1 minute)

### Option A: Read-Only Mode (No Credentials)

```bash
cp .env.example .env
# Done! Leave POLYMARKET_PRIVATE_KEY blank
```

### Option B: Trading Mode (Requires Private Key)

```bash
cp .env.example .env

# Edit .env and add your private key:
# POLYMARKET_PRIVATE_KEY=0x...
```

**Where to get your private key:**
1. Use MetaMask or any Ethereum wallet
2. Export private key (Settings → Security → Show private key)
3. Paste into .env file

**Security**: Never commit .env to git! Already protected by .gitignore.

## Step 3: Test the Server (30 seconds)

```bash
python -m mcp_polymarket
```

**Expected output:**
```
INFO - Loading Polymarket configuration...
INFO - Starting MCP server - Read-Only Mode / Trading Mode
INFO - Server startup <5 seconds
```

Press Ctrl+C to stop.

## Step 4: Add to Claude Code (1 minute)

```bash
claude mcp add polymarket --command "python -m mcp_polymarket"
```

**Verify installation:**
```bash
claude mcp list
# Should show: polymarket ✓ Connected
```

## Step 5: Try It Out (2 minutes)

### In Claude Code:

**Read-Only Examples:**
```
Show me the top 10 most liquid prediction markets

Search for markets about "AI" or "technology"

What events are currently active on Polymarket?
```

**Trading Examples (if private key set):**
```
Show me my open orders

Place a limit buy order for 50 shares at 0.45 on token_id [TOKEN_ID]

Cancel all my open orders
```

---

## What's Next?

### Learn More
- **Full Documentation**: See README.md
- **Polymarket Docs**: https://docs.polymarket.com
- **API Reference**: https://docs.polymarket.com/developers

### Common Tasks

**Find a market's token_id:**
```
Search for markets about "2024 election"
# Returns condition_id and token_ids
```

**Check market liquidity:**
```
Get details for market condition_id 0x123...
# Shows liquidity, volume, outcome prices
```

**Monitor positions:**
```
Show my open orders
Get order status for order_id 0xabc...
```

### Troubleshooting

**Server won't start?**
- Check Python version: `python --version` (need 3.10+)
- Verify install: `pip list | grep mcp`

**No trading tools?**
- Normal if POLYMARKET_PRIVATE_KEY is blank (read-only mode)
- Add private key to .env to enable trading

**Authentication errors?**
- Check POLYMARKET_CHAIN_ID matches your wallet (137 for mainnet)
- For MetaMask: Always use signature_type=0 (default)

---

## Quick Reference

### File Locations
- **Config**: `/home/user/Desktop/claude/mcp-polymarket/.env`
- **Logs**: Server output in terminal
- **Package**: `/home/user/Desktop/claude/mcp-polymarket/src/mcp_polymarket/`

### Environment Variables
```bash
POLYMARKET_PRIVATE_KEY=      # Optional (blank = read-only)
POLYMARKET_CHAIN_ID=137      # 137=mainnet, 80002=testnet
POLYMARKET_SIGNATURE_TYPE=0  # 0=EOA, 1=Magic, 2=Gnosis
```

### MCP Tools Available

**Read-Only (5 tools):**
- get_markets, get_market_details, search_markets
- get_events, get_event_details

**Trading (7 tools):**
- place_order, cancel_order, cancel_all_orders
- get_open_orders, get_order_status
- get_order_book, get_market_trades

---

**That's it! You're ready to use Polymarket MCP.**

For advanced features, see README.md.
For issues, check troubleshooting or consult Polymarket docs.
