"""Configuration management for Polymarket MCP server."""

import os
from typing import Optional
from pydantic import BaseModel, Field


class PolymarketConfig(BaseModel):
    """Polymarket configuration from environment variables.

    Supports dual-mode operation:
    - Read-only mode: No private key required, only Gamma API tools available
    - Trading mode: Private key provided, full CLOB + Gamma API access
    """

    # CLOB API Configuration (Optional - for trading mode)
    private_key: Optional[str] = Field(
        default=None,
        description="Ethereum private key for wallet authentication (L1)"
    )
    funder: Optional[str] = Field(
        default=None,
        description="Funder address for proxy wallets (Magic Link, Gnosis Safe)"
    )
    signature_type: int = Field(
        default=0,
        description="Signature type: 0=EOA, 1=POLY_PROXY (Magic), 2=POLY_GNOSIS_SAFE"
    )
    chain_id: int = Field(
        default=137,
        description="Chain ID (137=Polygon mainnet, 80002=Polygon Amoy testnet)"
    )

    # API Endpoints
    clob_host: str = Field(
        default="https://clob.polymarket.com",
        description="Polymarket CLOB API endpoint"
    )
    gamma_host: str = Field(
        default="https://gamma-api.polymarket.com",
        description="Polymarket Gamma API endpoint"
    )

    # General Settings
    api_timeout: int = Field(
        default=30,
        description="API request timeout in seconds"
    )
    enable_trading: bool = Field(
        default=False,
        description="Enable trading mode (auto-set from private_key presence)"
    )

    class Config:
        case_sensitive = False

    @classmethod
    def from_env(cls) -> "PolymarketConfig":
        """Load configuration from environment variables.

        Returns:
            PolymarketConfig: Configuration object

        Raises:
            ValueError: If chain_id or signature_type are invalid
        """
        from dotenv import load_dotenv
        load_dotenv()

        private_key = os.getenv("POLYMARKET_PRIVATE_KEY") or None
        funder = os.getenv("POLYMARKET_FUNDER") or None
        signature_type_str = os.getenv("POLYMARKET_SIGNATURE_TYPE", "0")
        chain_id_str = os.getenv("POLYMARKET_CHAIN_ID", "137")

        # Parse numeric values
        try:
            signature_type = int(signature_type_str)
        except ValueError:
            raise ValueError(
                f"POLYMARKET_SIGNATURE_TYPE must be an integer (0-2), got '{signature_type_str}'"
            )

        try:
            chain_id = int(chain_id_str)
        except ValueError:
            raise ValueError(
                f"POLYMARKET_CHAIN_ID must be an integer, got '{chain_id_str}'"
            )

        # Validate signature type
        if signature_type not in (0, 1, 2):
            raise ValueError(
                f"POLYMARKET_SIGNATURE_TYPE must be 0 (EOA), 1 (POLY_PROXY), or 2 (POLY_GNOSIS_SAFE), got {signature_type}"
            )

        # Validate chain_id
        if chain_id not in (137, 80002):
            print(
                f"Warning: POLYMARKET_CHAIN_ID {chain_id} is not standard. "
                f"Expected 137 (mainnet) or 80002 (testnet)"
            )

        # Determine if trading mode should be enabled
        enable_trading = bool(private_key)

        return cls(
            private_key=private_key,
            funder=funder,
            signature_type=signature_type,
            chain_id=chain_id,
            enable_trading=enable_trading
        )

    def get_mode_description(self) -> str:
        """Get human-readable description of current mode."""
        if self.enable_trading:
            wallet_type = {
                0: "EOA (MetaMask/WalletConnect)",
                1: "POLY_PROXY (Magic Link)",
                2: "POLY_GNOSIS_SAFE (Gnosis Safe)"
            }.get(self.signature_type, "Unknown")

            return f"Trading Mode - {wallet_type} - Chain ID {self.chain_id}"
        else:
            return "Read-Only Mode - Market data only"
