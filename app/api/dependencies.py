"""Dependency injection for API endpoints."""
from functools import lru_cache

from app.config import settings
from app.core.asr import MockASRProvider
from app.services.audio import AudioValidator
from app.services.blockchain import BlockchainService
from app.storage.memory_store import MemoryChainStore


@lru_cache()
def get_storage() -> MemoryChainStore:
    """Get storage instance (singleton)."""
    return MemoryChainStore()


@lru_cache()
def get_asr_provider() -> MockASRProvider:
    """Get ASR provider instance (singleton)."""
    return MockASRProvider(
        latency_seconds=settings.asr_latency_seconds,
        failure_rate=settings.asr_failure_rate,
    )


@lru_cache()
def get_audio_validator() -> AudioValidator:
    """Get audio validator instance (singleton)."""
    max_size_bytes = settings.max_audio_size_mb * 1024 * 1024
    return AudioValidator(
        max_size_bytes=max_size_bytes,
        supported_mime_types=settings.supported_audio_formats,
    )


def get_blockchain_service() -> BlockchainService:
    """Get blockchain service instance."""
    storage = get_storage()
    asr_provider = get_asr_provider()
    return BlockchainService(storage=storage, asr_provider=asr_provider)

