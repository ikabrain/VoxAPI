"""ASR provider interface and implementations."""
import asyncio
import random
from typing import Protocol


class ASRProvider(Protocol):
    """Protocol for ASR transcription providers."""

    async def transcribe(self, audio_bytes: bytes) -> str:
        """
        Transcribe audio bytes to text.

        Args:
            audio_bytes: Raw audio file bytes

        Returns:
            Transcript text

        Raises:
            ASRError: If transcription fails
        """
        ...


class ASRError(Exception):
    """ASR transcription error."""


class MockASRProvider:
    """
    Mock ASR provider for v1.

    Simulates transcription with configurable latency and failure rate.
    """

    def __init__(
        self,
        latency_seconds: float = 2.0,
        failure_rate: float = 0.0,
    ):
        """
        Initialize mock ASR provider.

        Args:
            latency_seconds: Simulated transcription latency
            failure_rate: Probability of failure (0.0-1.0)
        """
        self.latency_seconds = latency_seconds
        self.failure_rate = failure_rate

    async def transcribe(self, audio_bytes: bytes) -> str:
        """
        Mock transcription with simulated latency and potential failure.

        Args:
            audio_bytes: Raw audio file bytes

        Returns:
            Mock transcript text

        Raises:
            ASRError: If failure rate triggers
        """
        # Simulate latency
        await asyncio.sleep(self.latency_seconds)

        # Simulate failure
        if random.random() < self.failure_rate:
            raise ASRError("Mock ASR provider simulated failure")

        # Generate deterministic mock transcript based on audio size
        transcript = f"[Mock Transcript] Audio length: {len(audio_bytes)} bytes"
        return transcript

