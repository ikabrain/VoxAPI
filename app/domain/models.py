"""Internal domain models."""
from pydantic import BaseModel, Field


class Block(BaseModel):
    """Block in the hash-linked chain."""

    index: int = Field(..., description="Block index (0 for genesis)")
    timestamp: str = Field(..., description="ISO-8601 UTC timestamp")
    transcript: str = Field(..., description="Transcript text")
    previous_hash: str = Field(..., description="Hash of previous block")
    hash: str = Field(..., description="SHA-256 hash of this block")

    class Config:
        frozen = True  # Immutable


class ChainState(BaseModel):
    """Current state of the chain."""

    blocks: list[Block] = Field(default_factory=list, description="All blocks in order")
    total_blocks: int = Field(default=0, description="Total number of blocks")

    def add_block(self, block: Block) -> None:
        """Add a block to the chain."""
        self.blocks.append(block)
        self.total_blocks = len(self.blocks)

