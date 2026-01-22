"""Configuration loader for brain-core."""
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
    def brain_core(self) -> Dict[str, Any]:
        """Get brain_core config."""
        return self.get('brain_core', {})
    
    @property
    def policy_version(self) -> str:
        """Get policy version."""
        return self.brain_core.get('policy_version', 'rule-v1')
    
    @property
    def command_interval_frames(self) -> int:
        """Get command interval (frames)."""
        return self.brain_core.get('command_interval_frames', 30)
    
    @property
    def default_ttl_ms(self) -> int:
        """Get default TTL in milliseconds."""
        return self.brain_core.get('default_ttl_ms', 3000)
    
    @property
    def model_version(self) -> str:
        """Get model version."""
        return self.brain_core.get('model_version', 'none')
