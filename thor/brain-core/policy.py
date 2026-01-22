"""Rule-based policy engine."""
import time
import uuid
from typing import Dict, Optional

# Import generated protobuf code
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import edge_pb2
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'proto'))
    import edge_pb2

from .config import Config


class RuleBasedPolicy:
    """Simple rule-based policy engine."""
    
    def __init__(self, config: Config):
        self.config = config
        self.frame_counters: Dict[str, int] = {}  # device_id -> frame_count
    
    def process_frame(self, device_id: str, frame: edge_pb2.SensorFrame) -> Optional[edge_pb2.BrainCommand]:
        """Process a frame and potentially generate a command."""
        # Increment frame counter
        if device_id not in self.frame_counters:
            self.frame_counters[device_id] = 0
        self.frame_counters[device_id] += 1
        
        frame_count = self.frame_counters[device_id]
        interval = self.config.command_interval_frames
        
        # Generate command every N frames
        if frame_count % interval == 0:
            trace_id = str(uuid.uuid4())
            
            # Create command
            command = edge_pb2.BrainCommand(
                header=edge_pb2.Header(
                    device_id=device_id,
                    session_id=frame.header.session_id,
                    ts_unix_ms=int(time.time() * 1000),
                    fw_version="thor-0.1.0",
                    hw_profile="thor"
                ),
                command_type="set_mode",
                params={
                    "mode": "normal",
                    "frame_count": str(frame_count)
                },
                safety_level="normal",
                ttl_ms=self.config.default_ttl_ms,
                trace_id=trace_id
            )
            
            print(f"Policy: Generated command for {device_id} (frame {frame_count}, trace_id: {trace_id})")
            return command
        
        return None
    
    def reset_counter(self, device_id: str):
        """Reset frame counter for a device."""
        if device_id in self.frame_counters:
            del self.frame_counters[device_id]
