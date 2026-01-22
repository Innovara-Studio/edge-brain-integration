"""Main agent orchestrator."""
import threading
import time
from .config import Config
from .grpc_client import GRPCClient
from .state import DeviceStateCollector
from .streamer import Streamer
from .safety_gate import SafetyGate
from .spooler import Spooler


class NanoAgent:
    """Main nano agent."""
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        
        # Initialize components
        self.state_collector = DeviceStateCollector(config)
        self.spooler = Spooler(config)
        self.safety_gate = SafetyGate(config)
        self.grpc_client = GRPCClient(config, self.safety_gate, self.spooler)
        # Set session ID in state collector after grpc_client is created
        self.state_collector.set_session_id(self.grpc_client.session_id)
        self.streamer = Streamer(config, self.grpc_client, self.state_collector, 
                                 self.safety_gate, self.spooler)
    
    def start(self):
        """Start the agent."""
        print(f"Starting nano agent (device_id: {self.config.device_id})")
        self.running = True
        
        # Start state collector
        self.state_collector.start()
        
        # Register with thor
        if not self.grpc_client.register():
            print("Failed to register with thor. Exiting.")
            return
        
        # Start heartbeat
        self.grpc_client.start_heartbeat()
        
        # Start streaming
        self.streamer.start()
        
        # Keep running
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the agent."""
        print("Stopping nano agent...")
        self.running = False
        self.streamer.stop()
        self.grpc_client.stop_heartbeat()
        self.grpc_client.close()
        self.state_collector.stop()
        print("Nano agent stopped")
