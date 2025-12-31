"""Cryptographic utilities for canonical JSON hashing."""
import hashlib
import json
from typing import Any


def compute_block_hash(
    index: int,
    timestamp: str,
    transcript: str,
    previous_hash: str,
) -> str:
    """
    Compute SHA-256 hash of block using canonical JSON representation.

    Args:
        index: Block index
        timestamp: ISO-8601 UTC timestamp
        transcript: Transcript text
        previous_hash: Hash of previous block

    Returns:
        Hexadecimal hash string
    """
    payload = {
        "index": index,
        "timestamp": timestamp,
        "transcript": transcript,
        "previous_hash": previous_hash,
    }

    # Canonical JSON: sorted keys, UTF-8 encoding
    canonical_json = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    encoded = canonical_json.encode("utf-8")

    hash_obj = hashlib.sha256(encoded)
    return hash_obj.hexdigest()

