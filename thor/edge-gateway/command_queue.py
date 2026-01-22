"""Command queue manager for per-device command distribution."""
import queue
import threading
from typing import Dict, Optional


class CommandQueueManager:
    """Manages command queues per device."""
    
    def __init__(self):
        self._queues: Dict[str, queue.Queue] = {}
        self._lock = threading.Lock()
    
    def get_queue(self, device_id: str) -> queue.Queue:
        """Get or create command queue for a device."""
        with self._lock:
            if device_id not in self._queues:
                self._queues[device_id] = queue.Queue()
            return self._queues[device_id]
    
    def put_command(self, device_id: str, command):
        """Put a command in the device's queue."""
        q = self.get_queue(device_id)
        q.put(command)
    
    def get_command(self, device_id: str, timeout: float = 0.1) -> Optional:
        """Get a command from the device's queue (non-blocking)."""
        q = self.get_queue(device_id)
        try:
            return q.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def remove_queue(self, device_id: str):
        """Remove a device's queue."""
        with self._lock:
            if device_id in self._queues:
                del self._queues[device_id]
