"""Device state collector."""
import psutil
import threading
import time
from .config import Config

# Import generated protobuf code
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    import edge_pb2
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'proto'))
    import edge_pb2


class DeviceStateCollector:
    """Collect device state information."""
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.thread = None
        self.current_state = None
        self.session_id = None
        self._lock = threading.Lock()
    
    def set_session_id(self, session_id: str):
        """Set session ID."""
        with self._lock:
            self.session_id = session_id
    
    def _collect_state(self) -> edge_pb2.DeviceState:
        """Collect current device state."""
        try:
            cpu_util = psutil.cpu_percent(interval=0.1)
            mem = psutil.virtual_memory()
            mem_util = mem.percent
            
            # Try to get temperature (platform dependent)
            temp_c = 0.0
            try:
                if hasattr(psutil, "sensors_temperatures"):
                    temps = psutil.sensors_temperatures()
                    if temps:
                        # Get first available temperature
                        for name, entries in temps.items():
                            if entries:
                                temp_c = entries[0].current
                                break
            except:
                pass
            
            # Create header
            header = edge_pb2.Header(
                device_id=self.config.device_id,
                session_id=self.session_id or "",
                ts_unix_ms=int(time.time() * 1000),
                fw_version=self.config.fw_version,
                hw_profile=self.config.hw_profile
            )
            
            # Create state
            state = edge_pb2.DeviceState(
                header=header,
                cpu_util=cpu_util,
                mem_util=mem_util,
                temp_c=temp_c,
                drop_rate=0.0,  # TODO: Calculate from actual drops
                net_state="connected",  # TODO: Check actual network state
                errors=[]
            )
            
            with self._lock:
                self.current_state = state
            
            return state
            
        except Exception as e:
            print(f"Error collecting device state: {e}")
            # Return minimal state
            header = edge_pb2.Header(
                device_id=self.config.device_id,
                session_id=self.session_id or "",
                ts_unix_ms=int(time.time() * 1000),
                fw_version=self.config.fw_version,
                hw_profile=self.config.hw_profile
            )
            return edge_pb2.DeviceState(
                header=header,
                cpu_util=0.0,
                mem_util=0.0,
                temp_c=0.0,
                drop_rate=0.0,
                net_state="unknown",
                errors=[str(e)]
            )
    
    def get_state(self) -> edge_pb2.DeviceState:
        """Get current device state."""
        with self._lock:
            if self.current_state:
                return self.current_state
        return self._collect_state()
    
    def start(self):
        """Start state collection thread."""
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop state collection."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
    
    def _run(self):
        """State collection loop."""
        while self.running:
            self._collect_state()
            time.sleep(1)  # Update every second
