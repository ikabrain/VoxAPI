"""Block creation and chain verification logic."""
from datetime import datetime, timezone
from typing import Optional

from app.core.crypto import compute_block_hash
from app.domain.models import Block


def create_genesis_block() -> Block:
    """
    Create the genesis block with deterministic values.

    Returns:
        Genesis block
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    transcript = "GENESIS"
    previous_hash = "0" * 64  # 64 hex characters (256 bits)
    hash_value = compute_block_hash(
        index=0,
        timestamp=timestamp,
        transcript=transcript,
        previous_hash=previous_hash,
    )

    return Block(
        index=0,
        timestamp=timestamp,
        transcript=transcript,
        previous_hash=previous_hash,
        hash=hash_value,
    )


def create_block(
    index: int,
    transcript: str,
    previous_hash: str,
) -> Block:
    """
    Create a new block linked to the previous block.

    Args:
        index: Block index (must be previous index + 1)
        transcript: Transcript text
        previous_hash: Hash of the previous block

    Returns:
        New block with computed hash
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    hash_value = compute_block_hash(
        index=index,
        timestamp=timestamp,
        transcript=transcript,
        previous_hash=previous_hash,
    )

    return Block(
        index=index,
        timestamp=timestamp,
        transcript=transcript,
        previous_hash=previous_hash,
        hash=hash_value,
    )


def verify_block(block: Block, previous_block: Optional[Block] = None) -> bool:
    """
    Verify a block's hash and linkage to previous block.

    Args:
        block: Block to verify
        previous_block: Previous block in chain (None for genesis)

    Returns:
        True if block is valid, False otherwise
    """
    # Verify hash computation
    computed_hash = compute_block_hash(
        index=block.index,
        timestamp=block.timestamp,
        transcript=block.transcript,
        previous_hash=block.previous_hash,
    )

    if computed_hash != block.hash:
        return False

    # Verify linkage
    if previous_block is None:
        # Genesis block
        if block.index != 0:
            return False
        if block.previous_hash != "0" * 64:
            return False
    else:
        # Regular block
        if block.index != previous_block.index + 1:
            return False
        if block.previous_hash != previous_block.hash:
            return False

    return True


def verify_chain(blocks: list[Block]) -> bool:
    """
    Verify the entire chain's integrity.

    Args:
        blocks: List of blocks in order

    Returns:
        True if chain is valid, False otherwise
    """
    if not blocks:
        return False

    # Verify genesis block
    if not verify_block(blocks[0], previous_block=None):
        return False

    # Verify subsequent blocks
    for i in range(1, len(blocks)):
        if not verify_block(blocks[i], previous_block=blocks[i - 1]):
            return False

    return True

