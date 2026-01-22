"""Configuration loader for edge-gateway."""
import os
import yaml
from typing import Dict, Any


class Config:
    """Configuration manager."""
    
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.getenv("CONFIG_PATH", "thor/configs/thor.yaml")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """Get config value by dot-separated path."""
        keys = key_path.split('.')
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    @property
    def edge_gateway(self) -> Dict[str, Any]:
        """Get edge_gateway config."""
        return self.get('edge_gateway', {})
    
    @property
    def grpc_port(self) -> int:
        """Get gRPC port."""
        return self.edge_gateway.get('grpc_port', 50051)
    
    @property
    def grpc_host(self) -> str:
        """Get gRPC host."""
        return self.edge_gateway.get('grpc_host', '0.0.0.0')
    
    @property
    def mtls_enabled(self) -> bool:
        """Check if mTLS is enabled."""
        return self.edge_gateway.get('mtls_enabled', True)
    
    @property
    def ca_cert_path(self) -> str:
        """Get CA certificate path."""
        return self.edge_gateway.get('ca_cert_path', '/etc/thor/certs/ca.crt')
    
    @property
    def server_cert_path(self) -> str:
        """Get server certificate path."""
        return self.edge_gateway.get('server_cert_path', '/etc/thor/certs/thor.crt')
    
    @property
    def server_key_path(self) -> str:
        """Get server key path."""
        return self.edge_gateway.get('server_key_path', '/etc/thor/certs/thor.key')
    
    @property
    def registry_file(self) -> str:
        """Get registry file path."""
        return self.edge_gateway.get('registry_file', '/var/lib/thor-agent/registry.json')
