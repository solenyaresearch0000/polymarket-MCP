#!/bin/bash
# Polymarket MCP Server launcher
# Handles dependencies and PYTHONPATH for externally-managed Python environments

cd "$(dirname "$0")"

# Add src to PYTHONPATH
export PYTHONPATH="$PWD/src:$PYTHONPATH"

# Check for required dependencies
python3 -c "
import sys
missing = []
for module in ['mcp', 'httpx', 'pydantic', 'dotenv']:
    try:
        __import__(module)
    except ImportError:
        missing.append(module)

if missing:
    print(f'ERROR: Missing dependencies: {', '.join(missing)}', file=sys.stderr)
    print('', file=sys.stderr)
    print('Install with:', file=sys.stderr)
    print(f'  pip3 install --user mcp httpx pydantic pydantic-settings python-dotenv', file=sys.stderr)
    print('', file=sys.stderr)
    print('Note: py-clob-client is optional (only needed for trading mode)', file=sys.stderr)
    sys.exit(1)
" || exit 1

# Run the server
exec python3 -m mcp_polymarket
