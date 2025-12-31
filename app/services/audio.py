"""Audio validation and preprocessing."""
import io
from typing import BinaryIO

try:
    import magic
except ImportError:
    # Fallback for systems without python-magic
    try:
        import magic1 as magic
    except ImportError:
        raise ImportError(
            "python-magic is required. Install with: pip install python-magic"
        )


class AudioValidationError(Exception):
    """Audio validation error."""


class AudioValidator:
    """Validates audio files."""

    def __init__(
        self,
        max_size_bytes: int,
        supported_mime_types: list[str],
    ):
        """
        Initialize audio validator.

        Args:
            max_size_bytes: Maximum file size in bytes
            supported_mime_types: List of supported MIME types
        """
        self.max_size_bytes = max_size_bytes
        self.supported_mime_types = set(supported_mime_types)

    def validate_file(self, file: BinaryIO) -> bytes:
        """
        Validate and read audio file.

        Args:
            file: File-like object

        Returns:
            Audio file bytes

        Raises:
            AudioValidationError: If validation fails
        """
        # Read file content
        content = file.read()

        # Check size
        if len(content) > self.max_size_bytes:
            raise AudioValidationError(
                f"File size {len(content)} bytes exceeds maximum {self.max_size_bytes} bytes"
            )

        # Check MIME type using magic bytes
        mime_type = magic.from_buffer(content, mime=True)
        if mime_type not in self.supported_mime_types:
            raise AudioValidationError(
                f"Unsupported audio format: {mime_type}. Supported: {self.supported_mime_types}"
            )

        return content

