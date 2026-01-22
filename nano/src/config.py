"""Configuration loader for nano agent."""
import os
import yaml
from typing import Dict, Any


class Config:
    """Configuration manager."""
    
    def __init__(self, config_path: str):
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
        
        # Override with environment variables
        self._override_from_env()
    
    def _override_from_env(self):
        """Override config with environment variables."""
        env_mappings = {
            'NANO_DEVICE_ID': ('node', 'device_id'),
            'THOR_HOST': ('network', 'thor_host'),
            'MQTT_HOST': ('network', 'mqtt_host'),
            'MQTT_USERNAME': ('mqtt', 'username'),
            'MQTT_PASSWORD': ('mqtt', 'password'),
        }
        
        for env_key, (section, key) in env_mappings.items():
            value = os.getenv(env_key)
            if value:
                if section not in self._config:
                    self._config[section] = {}
                self._config[section][key] = value
    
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
    def device_id(self) -> str:
        """Get device ID."""
        return self.get('node.device_id', 'nano-001')
    
    @property
    def hw_profile(self) -> str:
        """Get hardware profile."""
        return self.get('node.hw_profile', 'unknown')
    
    @property
    def fw_version(self) -> str:
        """Get firmware version."""
        return self.get('node.fw_version', '0.1.0')
    
    @property
    def thor_host(self) -> str:
        """Get thor host."""
        return self.get('network.thor_host', 'localhost')
    
    @property
    def grpc_port(self) -> int:
        """Get gRPC port."""
        return self.get('network.grpc_port', 50051)
    
    @property
    def mqtt_host(self) -> str:
        """Get MQTT host."""
        return self.get('network.mqtt_host', 'localhost')
    
    @property
    def mqtt_tls_port(self) -> int:
        """Get MQTT TLS port."""
        return self.get('network.mqtt_tls_port', 8883)
    
    @property
    def mtls_enabled(self) -> bool:
        """Check if mTLS is enabled."""
        return self.get('security.grpc_mtls_enabled', True)
    
    @property
    def ca_cert_path(self) -> str:
        """Get CA certificate path."""
        return self.get('security.ca_cert_path', '/etc/nano/certs/ca.crt')
    
    @property
    def client_cert_path(self) -> str:
        """Get client certificate path."""
        return self.get('security.client_cert_path', '/etc/nano/certs/nano.crt')
    
    @property
    def client_key_path(self) -> str:
        """Get client key path."""
        return self.get('security.client_key_path', '/etc/nano/certs/nano.key')
    
    @property
    def heartbeat_interval_sec(self) -> int:
        """Get heartbeat interval in seconds."""
        return self.get('runtime.heartbeat_interval_sec', 5)
    
    @property
    def safe_mode_on_disconnect(self) -> bool:
        """Check if safe mode on disconnect is enabled."""
        return self.get('runtime.safe_mode_on_disconnect', True)
    
    @property
    def spool_dir(self) -> str:
        """Get spool directory."""
        return self.get('runtime.spool_dir', '/var/lib/nano-agent/spool')
    
    @property
    def max_heartbeat_failures(self) -> int:
        """Get max heartbeat failures before disconnect."""
        return self.get('runtime.max_heartbeat_failures', 3)
