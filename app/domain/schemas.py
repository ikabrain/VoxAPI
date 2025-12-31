"""API request/response schemas."""
from pydantic import BaseModel, Field


class BlockResponse(BaseModel):
    """Block API response."""

    index: int
    timestamp: str
    transcript: str
    previous_hash: str
    hash: str


class ChainResponse(BaseModel):
    """Chain API response."""

    blocks: list[BlockResponse]
    total_blocks: int
    verified: bool = Field(default=False, description="Whether chain was verified")


class BlockDetailResponse(BaseModel):
    """Block detail with neighbors."""

    block: BlockResponse
    previous: BlockResponse | None = None
    next: BlockResponse | None = None


class ErrorResponse(BaseModel):
    """Error response."""

    error: str
    detail: str | None = None

