"""Configuration loader for event-exporter."""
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
    def event_exporter(self) -> Dict[str, Any]:
        """Get event_exporter config."""
        return self.get('event_exporter', {})
    
    @property
    def mqtt_host(self) -> str:
        """Get MQTT host."""
        return self.event_exporter.get('mqtt_host', 'mosquitto')
    
    @property
    def mqtt_port(self) -> int:
        """Get MQTT port."""
        return self.event_exporter.get('mqtt_port', 8883)
    
    @property
    def mqtt_tls(self) -> bool:
        """Check if MQTT TLS is enabled."""
        return self.event_exporter.get('mqtt_tls', True)
    
    @property
    def mqtt_username(self) -> str:
        """Get MQTT username."""
        return self.event_exporter.get('mqtt_username', 'thor')
    
    @property
    def mqtt_password(self) -> str:
        """Get MQTT password."""
        return self.event_exporter.get('mqtt_password', 'change_me')
    
    @property
    def topic_prefix(self) -> str:
        """Get topic prefix."""
        return self.event_exporter.get('topic_prefix', 'nano')
    
    @property
    def mqtt_config(self) -> Dict[str, Any]:
        """Get MQTT config."""
        return self.get('mqtt', {})
    
    @property
    def ca_cert_path(self) -> str:
        """Get CA certificate path."""
        return self.mqtt_config.get('ca_cert_path', '/etc/thor/certs/ca.crt')
