"""Storage abstraction interfaces."""
from typing import Protocol

from app.domain.models import Block


class ChainStorage(Protocol):
    """Protocol for chain storage backends."""

    async def get_all_blocks(self) -> list[Block]:
        """Get all blocks in order."""
        ...

    async def get_block_by_hash(self, block_hash: str) -> Block | None:
        """Get block by hash."""
        ...

    async def get_latest_block(self) -> Block | None:
        """Get the latest block."""
        ...

    async def append_block(self, block: Block) -> None:
        """Append a block to the chain."""
        ...

    async def get_block_count(self) -> int:
        """Get total number of blocks."""
        ...

