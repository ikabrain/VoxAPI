"""API route handlers."""
import logging
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from prometheus_client import Counter, Histogram, Gauge

from app.core.asr import ASRError
from app.core.chain import verify_chain
from app.domain.schemas import (
    BlockDetailResponse,
    BlockResponse,
    ChainResponse,
    ErrorResponse,
)
from app.services.audio import AudioValidationError
from app.api.dependencies import get_blockchain_service
from app.services.blockchain import BlockchainService

logger = logging.getLogger(__name__)

# Prometheus metrics
asr_transcription_latency = Histogram(
    "asr_transcription_latency_seconds",
    "ASR transcription latency in seconds",
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0],
)

asr_requests_total = Counter(
    "asr_requests_total",
    "Total ASR transcription requests",
    ["status"],  # success, error
)

chain_blocks_total = Gauge(
    "chain_blocks_total",
    "Total number of blocks in the chain",
)

http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

router = APIRouter(prefix="/v1", tags=["v1"])


def _block_to_response(block) -> BlockResponse:
    """Convert domain Block to API response."""
    return BlockResponse(
        index=block.index,
        timestamp=block.timestamp,
        transcript=block.transcript,
        previous_hash=block.previous_hash,
        hash=block.hash,
    )


@router.post(
    "/transcribe",
    response_model=BlockResponse,
    status_code=201,
    summary="Transcribe audio and append to chain",
)
async def transcribe_audio(
    request: Request,
    file: Annotated[UploadFile, File(description="Audio file to transcribe")],
    service: Annotated[BlockchainService, Depends(get_blockchain_service)],
) -> BlockResponse:
    """
    Accept audio upload, transcribe, and append transcript to chain.

    This endpoint blocks until transcription completes.
    """
    request_id = getattr(request.state, "request_id", "unknown")

    try:
        # Read file content
        audio_bytes = await file.read()

        # Validate audio file
        from app.api.dependencies import get_audio_validator
        import io

        validator = get_audio_validator()
        # Validate using a BytesIO wrapper since validate_file expects a file-like object
        validator.validate_file(io.BytesIO(audio_bytes))

        logger.info(
            "Starting transcription",
            extra={
                "request_id": request_id,
                "filename": file.filename,
                "size": len(audio_bytes),
            },
        )

        # Transcribe and append (with metrics)
        with asr_transcription_latency.time():
            block = await service.transcribe_and_append(audio_bytes)

        asr_requests_total.labels(status="success").inc()
        chain_blocks_total.set(await service.get_block_count())
        http_requests_total.labels(
            method="POST", endpoint="/v1/transcribe", status="201"
        ).inc()

        logger.info(
            "Transcription completed",
            extra={
                "request_id": request_id,
                "block_index": block.index,
                "block_hash": block.hash,
            },
        )

        return _block_to_response(block)

    except AudioValidationError as e:
        asr_requests_total.labels(status="error").inc()
        http_requests_total.labels(
            method="POST", endpoint="/v1/transcribe", status="400"
        ).inc()
        logger.warning(
            "Audio validation failed",
            extra={"request_id": request_id, "error": str(e)},
        )
        raise HTTPException(status_code=400, detail=str(e))

    except ASRError as e:
        asr_requests_total.labels(status="error").inc()
        http_requests_total.labels(
            method="POST", endpoint="/v1/transcribe", status="500"
        ).inc()
        logger.error(
            "ASR transcription failed",
            extra={"request_id": request_id, "error": str(e)},
        )
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")

    except Exception as e:
        asr_requests_total.labels(status="error").inc()
        http_requests_total.labels(
            method="POST", endpoint="/v1/transcribe", status="500"
        ).inc()
        logger.error(
            "Unexpected error during transcription",
            extra={"request_id": request_id, "error": str(e)},
            exc_info=True,
        )
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/chain",
    response_model=ChainResponse,
    summary="Get full chain",
)
async def get_chain(
    request: Request,
    verify: Annotated[bool, Query(description="Verify chain integrity")] = False,
    service: Annotated[BlockchainService, Depends(get_blockchain_service)],
) -> ChainResponse:
    """Get all blocks in the chain, optionally verifying integrity."""
    request_id = getattr(request.state, "request_id", "unknown")

    blocks = await service.get_all_blocks()
    verified = False

    if verify:
        from app.core.chain import verify_chain

        verified = verify_chain(blocks)
        logger.info(
            "Chain verification",
            extra={"request_id": request_id, "verified": verified},
        )

    http_requests_total.labels(
        method="GET", endpoint="/v1/chain", status="200"
    ).inc()

    return ChainResponse(
        blocks=[_block_to_response(block) for block in blocks],
        total_blocks=len(blocks),
        verified=verified,
    )


@router.get(
    "/chain/{block_hash}",
    response_model=BlockDetailResponse,
    summary="Get block by hash",
)
async def get_block_by_hash(
    request: Request,
    block_hash: str,
    service: Annotated[BlockchainService, Depends(get_blockchain_service)],
) -> BlockDetailResponse:
    """Get block by hash with previous and next blocks."""
    request_id = getattr(request.state, "request_id", "unknown")

    block = await service.get_block_by_hash(block_hash)
    if block is None:
        http_requests_total.labels(
            method="GET", endpoint="/v1/chain/{block_hash}", status="404"
        ).inc()
        raise HTTPException(status_code=404, detail="Block not found")

    # Get previous and next blocks
    all_blocks = await service.get_all_blocks()
    previous = None
    next_block = None

    for i, b in enumerate(all_blocks):
        if b.hash == block_hash:
            if i > 0:
                previous = all_blocks[i - 1]
            if i < len(all_blocks) - 1:
                next_block = all_blocks[i + 1]
            break

    http_requests_total.labels(
        method="GET", endpoint="/v1/chain/{block_hash}", status="200"
    ).inc()

    return BlockDetailResponse(
        block=_block_to_response(block),
        previous=_block_to_response(previous) if previous else None,
        next=_block_to_response(next_block) if next_block else None,
    )


@router.get(
    "/health/live",
    summary="Liveness probe",
)
async def liveness() -> dict[str, str]:
    """Liveness check - process is running."""
    return {"status": "alive"}


@router.get(
    "/health/ready",
    summary="Readiness probe",
)
async def readiness(
    service: Annotated[BlockchainService, Depends(get_blockchain_service)],
) -> dict[str, str]:
    """Readiness check - chain initialized and storage available."""
    try:
        # Check if chain is initialized (has at least genesis block)
        latest = await service.get_latest_block()
        if latest is None:
            return {"status": "not_ready", "reason": "Chain not initialized"}

        return {"status": "ready"}
    except Exception as e:
        return {"status": "not_ready", "reason": str(e)}



