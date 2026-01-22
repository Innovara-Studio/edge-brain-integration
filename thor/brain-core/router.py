"""Router for brain-core to communicate with edge-gateway."""
import queue
import threading
import time
from typing import Optional

# Import generated protobuf code
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import edge_pb2
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'proto'))
    import edge_pb2

from .policy import RuleBasedPolicy
from .config import Config


class BrainCoreRouter:
    """Router that processes frames and generates commands."""
    
    def __init__(self, config: Config, input_queue: queue.Queue, 
                 command_queue_mgr=None, event_queue: queue.Queue = None):
        self.config = config
        self.input_queue = input_queue  # Receive frames from edge-gateway
        self.command_queue_mgr = command_queue_mgr  # Command queue manager (shared with edge-gateway)
        self.event_queue = event_queue  # Send events to event-exporter
        self.policy = RuleBasedPolicy(config)
        self.running = False
        self.thread = None
    
    def start(self):
        """Start the router."""
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        print("Brain-core router started")
    
    def stop(self):
        """Stop the router."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("Brain-core router stopped")
    
    def _run(self):
        """Main processing loop."""
        while self.running:
            try:
                # Get frame from queue (non-blocking)
                try:
                    item = self.input_queue.get(timeout=1.0)
                except queue.Empty:
                    continue
                
                if item['type'] == 'frame':
                    frame = item['frame']
                    device_id = item['device_id']
                    trace_id = item['trace_id']
                    
                    # Process frame through policy
                    command = self.policy.process_frame(device_id, frame)
                    
                    if command:
                        # Send command to edge-gateway via command queue manager
                        if self.command_queue_mgr:
                            self.command_queue_mgr.put_command(device_id, {
                            'type': 'command',
                            'command': command,
                            'device_id': device_id,
                            'trace_id': command.trace_id
                        })
                        
                        # Emit event
                        if self.event_queue:
                            self.event_queue.put({
                                'ts_unix_ms': int(time.time() * 1000),
                                'trace_id': command.trace_id,
                                'device_id': device_id,
                                'session_id': frame.header.session_id,
                                'event_type': 'command_sent',
                                'severity': 'info',
                                'command_type': command.command_type,
                                'policy_version': self.config.policy_version,
                                'model_version': self.config.model_version
                            })
                
            except Exception as e:
                print(f"Brain-core router error: {e}")
                import traceback
                traceback.print_exc()
