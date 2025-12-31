"""Serialized chain append service."""
import asyncio
from typing import Optional

from app.core.asr import ASRProvider, ASRError
from app.core.chain import create_block, verify_block
from app.domain.models import Block
from app.storage.interfaces import ChainStorage


class BlockchainService:
    """
    Service for managing blockchain operations.

    Ensures serialized append operations using asyncio.Lock.
    """

    def __init__(
        self,
        storage: ChainStorage,
        asr_provider: ASRProvider,
    ):
        """
        Initialize blockchain service.

        Args:
            storage: Chain storage backend
            asr_provider: ASR transcription provider
        """
        self.storage = storage
        self.asr_provider = asr_provider
        self._append_lock = asyncio.Lock()  # Serialize append operations

    async def append_transcript(self, transcript: str) -> Block:
        """
        Append a transcript to the chain.

        This operation is serialized to prevent concurrent block creation.

        Args:
            transcript: Transcript text to append

        Returns:
            Created block

        Raises:
            ValueError: If chain state is invalid
        """
        async with self._append_lock:
            # Get latest block
            latest_block = await self.storage.get_latest_block()
            if latest_block is None:
                raise ValueError("Chain not initialized (missing genesis block)")

            # Create new block
            new_index = latest_block.index + 1
            new_block = create_block(
                index=new_index,
                transcript=transcript,
                previous_hash=latest_block.hash,
            )

            # Verify before appending
            if not verify_block(new_block, previous_block=latest_block):
                raise ValueError("Created block failed verification")

            # Append to storage
            await self.storage.append_block(new_block)

            return new_block

    async def transcribe_and_append(self, audio_bytes: bytes) -> Block:
        """
        Transcribe audio and append to chain.

        Args:
            audio_bytes: Raw audio file bytes

        Returns:
            Created block

        Raises:
            ASRError: If transcription fails
            ValueError: If chain state is invalid
        """
        # Transcribe
        transcript = await self.asr_provider.transcribe(audio_bytes)

        # Append to chain
        return await self.append_transcript(transcript)

    async def get_block_by_hash(self, block_hash: str) -> Optional[Block]:
        """
        Get block by hash.

        Args:
            block_hash: Block hash

        Returns:
            Block if found, None otherwise
        """
        return await self.storage.get_block_by_hash(block_hash)

    async def get_all_blocks(self) -> list[Block]:
        """
        Get all blocks in the chain.

        Returns:
            List of blocks in order
        """
        return await self.storage.get_all_blocks()

    async def get_block_count(self) -> int:
        """
        Get total number of blocks.

        Returns:
            Block count
        """
        return await self.storage.get_block_count()

    async def get_latest_block(self) -> Optional[Block]:
        """
        Get the latest block in the chain.

        Returns:
            Latest block if exists, None otherwise
        """
        return await self.storage.get_latest_block()

