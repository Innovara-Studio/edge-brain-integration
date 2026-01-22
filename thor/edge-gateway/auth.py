"""mTLS authentication and device ID ACL."""
import ssl
from typing import Optional


class AuthManager:
    """Authentication manager for mTLS."""
    
    def __init__(self, ca_cert_path: str, allowed_device_ids: Optional[list] = None):
        self.ca_cert_path = ca_cert_path
        self.allowed_device_ids = allowed_device_ids or []  # Empty list = allow all
    
    def get_ssl_context(self, server_cert_path: str, server_key_path: str) -> ssl.SSLContext:
        """Create SSL context for mTLS."""
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(server_cert_path, server_key_path)
        context.load_verify_locations(self.ca_cert_path)
        context.verify_mode = ssl.CERT_REQUIRED
        return context
    
    def verify_device_id(self, device_id: str) -> bool:
        """Verify if device_id is allowed."""
        if not self.allowed_device_ids:
            return True  # Allow all if list is empty
        return device_id in self.allowed_device_ids
    
    def extract_device_id_from_peer(self, peer_cert) -> Optional[str]:
        """Extract device_id from peer certificate (if stored in CN or SAN)."""
        # This is a placeholder - in production, device_id might be in cert CN or SAN
        # For now, we'll rely on the message header
        return None
