"""Device registry for managing connected devices."""
import json
import os
import time
from typing import Dict, Optional
from threading import Lock


class DeviceRegistry:
    """In-memory device registry with JSON persistence."""
    
    def __init__(self, registry_file: str):
        self.registry_file = registry_file
        self._devices: Dict[str, Dict] = {}
        self._lock = Lock()
        self._load()
    
    def _load(self):
        """Load registry from file."""
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, 'r', encoding='utf-8') as f:
                    self._devices = json.load(f)
            except Exception as e:
                print(f"Warning: Failed to load registry: {e}")
                self._devices = {}
    
    def _save(self):
        """Save registry to file."""
        try:
            os.makedirs(os.path.dirname(self.registry_file), exist_ok=True)
            with open(self.registry_file, 'w', encoding='utf-8') as f:
                json.dump(self._devices, f, indent=2)
        except Exception as e:
            print(f"Warning: Failed to save registry: {e}")
    
    def register(self, device_id: str, session_id: str, fw_version: str, 
                 hw_profile: str) -> None:
        """Register a device."""
        with self._lock:
            self._devices[device_id] = {
                'device_id': device_id,
                'session_id': session_id,
                'fw_version': fw_version,
                'hw_profile': hw_profile,
                'last_seen_ts': int(time.time() * 1000),
                'registered_at': int(time.time() * 1000)
            }
            self._save()
    
    def update_heartbeat(self, device_id: str, session_id: str) -> bool:
        """Update heartbeat timestamp. Returns True if device exists."""
        with self._lock:
            if device_id in self._devices:
                self._devices[device_id]['last_seen_ts'] = int(time.time() * 1000)
                self._devices[device_id]['session_id'] = session_id
                self._save()
                return True
            return False
    
    def get_device(self, device_id: str) -> Optional[Dict]:
        """Get device info."""
        with self._lock:
            return self._devices.get(device_id)
    
    def list_devices(self) -> Dict[str, Dict]:
        """List all registered devices."""
        with self._lock:
            return self._devices.copy()
    
    def remove_device(self, device_id: str) -> None:
        """Remove a device."""
        with self._lock:
            if device_id in self._devices:
                del self._devices[device_id]
                self._save()
