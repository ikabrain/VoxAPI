"""In-memory chain storage (v1 only)."""
from app.domain.models import Block
from app.storage.interfaces import ChainStorage


class MemoryChainStore:
    """
    In-memory chain storage implementation.

    TODO: Phase 2 - Replace with persistent storage (PostgreSQL, etc.)
    """

    def __init__(self):
        """Initialize empty chain store."""
        self._blocks: list[Block] = []

    async def get_all_blocks(self) -> list[Block]:
        """Get all blocks in order."""
        return self._blocks.copy()

    async def get_block_by_hash(self, block_hash: str) -> Block | None:
        """Get block by hash."""
        for block in self._blocks:
            if block.hash == block_hash:
                return block
        return None

    async def get_latest_block(self) -> Block | None:
        """Get the latest block."""
        if not self._blocks:
            return None
        return self._blocks[-1]

    async def append_block(self, block: Block) -> None:
        """Append a block to the chain."""
        self._blocks.append(block)

    async def get_block_count(self) -> int:
        """Get total number of blocks."""
        return len(self._blocks)

