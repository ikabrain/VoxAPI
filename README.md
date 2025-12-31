# VoxAPI - Tamper-Evident ASR Transcript Ledger

**Version 1.0** - Production-grade single-node, append-only, hash-linked ledger for ASR transcripts.

## Overview

VoxAPI is a FastAPI service that:
- Accepts audio uploads
- Transcribes audio (mocked in v1)
- Appends transcripts to an immutable hash-linked chain
- Exposes REST APIs for querying and verification
- Is Kubernetes-deployable with observability and health checks

## Architecture

### Key Constraints (v1)

- **Single-node**: Kubernetes replicas MUST be 1
- **In-memory storage**: Acceptable for v1 only
- **Serialized appends**: Chain append operations are serialized using `asyncio.Lock`
- **Canonical JSON hashing**: Block hashes computed from sorted-key JSON, UTF-8 encoded

### Project Structure

```
app/
├── main.py              # App factory, startup/shutdown
├── api/
│   ├── endpoints.py     # Route handlers only
│   ├── dependencies.py # Dependency injection
│   └── middleware.py   # Logging, request IDs
├── core/
│   ├── chain.py         # Block creation + verification logic
│   ├── crypto.py        # Hashing utilities (canonical JSON)
│   └── asr.py           # ASR provider interface
├── services/
│   ├── blockchain.py   # Serialized chain append service
│   └── audio.py        # Audio validation & preprocessing
├── storage/
│   ├── interfaces.py   # Storage abstraction
│   └── memory_store.py # In-memory chain (v1 only)
├── domain/
│   ├── models.py       # Internal domain models
│   └── schemas.py      # API request/response schemas
└── config.py           # Env-based configuration
```

## Installation

### Prerequisites

- Python 3.12+
- `uv` package manager (or pip)

### Local Development

1. Install dependencies:
```bash
uv sync
```

2. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Docker

Build the image:
```bash
docker build -t voxapi:1.0 .
```

Run the container:
```bash
docker run -p 8000:8000 voxapi:1.0
```

## API Endpoints

### `POST /v1/transcribe`

Upload audio file for transcription and chain append.

**Request:**
- `multipart/form-data` with audio file
- Supported formats: WAV, MP3, FLAC
- Max size: 100MB (configurable via `VOX_MAX_AUDIO_SIZE_MB`)

**Response:**
```json
{
  "index": 1,
  "timestamp": "2024-01-01T12:00:00+00:00",
  "transcript": "[Mock Transcript] Audio length: 12345 bytes",
  "previous_hash": "...",
  "hash": "..."
}
```

### `GET /v1/chain`

Get full chain.

**Query Parameters:**
- `verify` (optional): Verify chain integrity before returning (default: `false`)

**Response:**
```json
{
  "blocks": [...],
  "total_blocks": 10,
  "verified": true
}
```

### `GET /v1/chain/{block_hash}`

Get block by hash with previous and next blocks.

**Response:**
```json
{
  "block": {...},
  "previous": {...},
  "next": {...}
}
```

### Health & Observability

- `GET /health/live` - Liveness probe
- `GET /health/ready` - Readiness probe (checks chain initialization)
- `GET /metrics` - Prometheus metrics

## Configuration

Environment variables (all prefixed with `VOX_`):

- `VOX_DEBUG` - Debug mode (default: `false`)
- `VOX_HOST` - Server host (default: `0.0.0.0`)
- `VOX_PORT` - Server port (default: `8000`)
- `VOX_MAX_AUDIO_SIZE_MB` - Max audio file size in MB (default: `100`)
- `VOX_ASR_LATENCY_SECONDS` - Mock ASR latency (default: `2.0`)
- `VOX_ASR_FAILURE_RATE` - Mock ASR failure rate 0.0-1.0 (default: `0.0`)
- `VOX_LOG_LEVEL` - Logging level (default: `INFO`)
- `VOX_LOG_FORMAT` - Log format: `json` or `text` (default: `json`)

## Metrics

Prometheus metrics exposed at `/metrics`:

- `asr_transcription_latency_seconds` (Histogram)
- `asr_requests_total` (Counter, labeled by status)
- `chain_blocks_total` (Gauge)
- `http_requests_total` (Counter)

## Block Specification

### Block Fields

- `index: int` - Block index (0 for genesis)
- `timestamp: str` - ISO-8601 UTC timestamp
- `transcript: str` - Transcript text
- `previous_hash: str` - Hash of previous block
- `hash: str` - SHA-256 hash of this block

### Hash Computation

```python
payload = {
  "index": index,
  "timestamp": timestamp,
  "transcript": transcript,
  "previous_hash": previous_hash,
}
hash = sha256(json.dumps(payload, sort_keys=True).encode("utf-8"))
```

## Testing

Example API calls:

```bash
# Transcribe audio
curl -X POST "http://localhost:8000/v1/transcribe" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@audio.wav"

# Get chain
curl "http://localhost:8000/v1/chain?verify=true"

# Get block by hash
curl "http://localhost:8000/v1/chain/{block_hash}"

# Health check
curl "http://localhost:8000/health/ready"
```

## Future Work (Phase 2)

- [ ] Persistent storage (PostgreSQL, etc.)
- [ ] Real ASR provider integration
- [ ] Horizontal scaling with shared storage
- [ ] Additional verification endpoints
- [ ] Chain export/import functionality

## License

[Add your license here]

