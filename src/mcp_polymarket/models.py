"""Pydantic models for input validation and type safety."""

from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator, model_validator


# ============================================================================
# CLOB API Models (Trading)
# ============================================================================

class PlaceOrderRequest(BaseModel):
    """Validated request model for place_order tool."""

    token_id: str = Field(
        ...,
        description="Token ID for the outcome (e.g., '12345')",
        min_length=1
    )
    side: Literal["BUY", "SELL"] = Field(
        ...,
        description="Order side - BUY or SELL"
    )
    size: float = Field(
        ...,
        gt=0,
        description="Order size/quantity (must be positive)"
    )
    price: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
        description="Limit price between 0 and 1 (probability). Required for GTC orders."
    )
    order_type: Literal["GTC", "FOK", "GTD"] = Field(
        default="GTC",
        description="Order type: GTC (Good Till Cancel), FOK (Fill Or Kill), GTD (Good Till Date)"
    )

    @model_validator(mode="after")
    def validate_price_for_order_type(self) -> "PlaceOrderRequest":
        """Ensure price is provided for GTC orders."""
        if self.order_type == "GTC" and self.price is None:
            raise ValueError("Price is required for GTC (limit) orders")
        return self

    class Config:
        json_schema_extra = {
            "example": {
                "token_id": "21742633143463906290569050155826241533067272736897614950488156847949938836455",
                "side": "BUY",
                "size": 100.0,
                "price": 0.52,
                "order_type": "GTC"
            }
        }


class CancelOrderRequest(BaseModel):
    """Validated request model for cancel_order tool."""

    order_id: str = Field(
        ...,
        description="Order ID to cancel",
        min_length=1
    )

    class Config:
        json_schema_extra = {
            "example": {
                "order_id": "0x1234567890abcdef"
            }
        }


class GetOrderStatusRequest(BaseModel):
    """Validated request model for get_order_status tool."""

    order_id: str = Field(
        ...,
        description="Order ID to check status",
        min_length=1
    )

    class Config:
        json_schema_extra = {
            "example": {
                "order_id": "0x1234567890abcdef"
            }
        }


class GetOrderBookRequest(BaseModel):
    """Validated request model for get_order_book tool."""

    token_id: str = Field(
        ...,
        description="Token ID for the market outcome",
        min_length=1
    )

    class Config:
        json_schema_extra = {
            "example": {
                "token_id": "21742633143463906290569050155826241533067272736897614950488156847949938836455"
            }
        }


class GetMarketTradesRequest(BaseModel):
    """Validated request model for get_market_trades tool."""

    token_id: str = Field(
        ...,
        description="Token ID for the market outcome",
        min_length=1
    )
    limit: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum number of trades to return (1-1000)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "token_id": "21742633143463906290569050155826241533067272736897614950488156847949938836455",
                "limit": 50
            }
        }


# ============================================================================
# Gamma API Models (Market Data)
# ============================================================================

class GetMarketsRequest(BaseModel):
    """Validated request model for get_markets tool."""

    limit: int = Field(
        default=100,
        ge=1,
        le=500,
        description="Maximum number of markets to return (1-500)"
    )
    offset: int = Field(
        default=0,
        ge=0,
        description="Offset for pagination"
    )
    closed: bool = Field(
        default=False,
        description="Include closed markets"
    )
    archived: bool = Field(
        default=False,
        description="Include archived markets"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "limit": 20,
                "offset": 0,
                "closed": False,
                "archived": False
            }
        }


class GetMarketDetailsRequest(BaseModel):
    """Validated request model for get_market_details tool."""

    condition_id: str = Field(
        ...,
        description="Market condition ID",
        min_length=1
    )

    class Config:
        json_schema_extra = {
            "example": {
                "condition_id": "0x1234567890abcdef..."
            }
        }


class SearchMarketsRequest(BaseModel):
    """Validated request model for search_markets tool."""

    query: str = Field(
        ...,
        description="Search query string",
        min_length=1
    )
    limit: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Maximum results to return (1-100)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "election 2024",
                "limit": 10
            }
        }


class GetEventsRequest(BaseModel):
    """Validated request model for get_events tool."""

    limit: int = Field(
        default=100,
        ge=1,
        le=500,
        description="Maximum number of events to return (1-500)"
    )
    offset: int = Field(
        default=0,
        ge=0,
        description="Offset for pagination"
    )
    closed: bool = Field(
        default=False,
        description="Include closed events"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "limit": 20,
                "offset": 0,
                "closed": False
            }
        }


class GetEventDetailsRequest(BaseModel):
    """Validated request model for get_event_details tool."""

    event_slug: str = Field(
        ...,
        description="Event slug identifier",
        min_length=1
    )

    class Config:
        json_schema_extra = {
            "example": {
                "event_slug": "2024-presidential-election"
            }
        }


# ============================================================================
# Error Response Model
# ============================================================================

class APIError(BaseModel):
    """Standardized API error response."""

    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code if available")
    status_code: Optional[int] = Field(None, description="HTTP status code")
    is_error: bool = Field(default=True, description="Always true for errors")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Order placement failed: Insufficient balance",
                "error_code": "INSUFFICIENT_BALANCE",
                "status_code": 400,
                "is_error": True
            }
        }
