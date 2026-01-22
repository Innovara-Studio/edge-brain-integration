"""Basic encoder for sensor frames."""
from typing import Tuple


class BasicEncoder:
    """Basic encoder for payload encoding."""
    
    def encode(self, data: bytes, encoding: str = "raw") -> Tuple[bytes, str]:
        """Encode data.
        
        Args:
            data: Raw data bytes
            encoding: Encoding format ("jpeg", "raw", etc.)
        
        Returns:
            Tuple of (encoded_data, encoding_format)
        """
        if encoding == "raw":
            return data, "raw"
        elif encoding == "jpeg":
            # In real implementation, this would use PIL or OpenCV to encode as JPEG
            # For now, just return raw data
            return data, "jpeg"
        else:
            # Default to raw
            return data, "raw"
