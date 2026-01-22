"""gRPC client for nano to communicate with thor."""
import grpc
import ssl
import threading
import time
import uuid
from typing import Optional

# Import generated protobuf code
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    import edge_pb2
    import edge_pb2_grpc
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'proto'))
    import edge_pb2
    import edge_pb2_grpc

from .config import Config
from .state import DeviceStateCollector


class GRPCClient:
    """gRPC client wrapper."""
    
    def __init__(self, config: Config, safety_gate=None, spooler=None):
        self.config = config
        self.safety_gate = safety_gate
        self.spooler = spooler
        self.channel: Optional[grpc.Channel] = None
        self.stub: Optional[edge_pb2_grpc.EdgeBridgeStub] = None
        self.session_id = str(uuid.uuid4())
        self.registered = False
        self.heartbeat_thread = None
        self.heartbeat_running = False
        self.heartbeat_failures = 0
        self.max_heartbeat_failures = config.max_heartbeat_failures
        self._lock = threading.Lock()
    
    def _create_channel(self) -> grpc.Channel:
        """Create gRPC channel with mTLS if enabled."""
        target = f"{self.config.thor_host}:{self.config.grpc_port}"
        
        if self.config.mtls_enabled:
            # Load credentials
            with open(self.config.ca_cert_path, 'rb') as f:
                ca_cert = f.read()
            with open(self.config.client_key_path, 'rb') as f:
                client_key = f.read()
            with open(self.config.client_cert_path, 'rb') as f:
                client_cert = f.read()
            
            # Create credentials
            credentials = grpc.ssl_channel_credentials(
                root_certificates=ca_cert,
                private_key=client_key,
                certificate_chain=client_cert
            )
            
            return grpc.secure_channel(target, credentials)
        else:
            return grpc.insecure_channel(target)
    
    def connect(self) -> bool:
        """Connect to thor."""
        try:
            self.channel = self._create_channel()
            self.stub = edge_pb2_grpc.EdgeBridgeStub(self.channel)
            return True
        except Exception as e:
            print(f"Failed to connect to thor: {e}")
            return False
    
    def register(self) -> bool:
        """Register with thor."""
        if not self.channel:
            if not self.connect():
                return False
        
        try:
            # Get device state (create temporary collector for registration)
            from .state import DeviceStateCollector
            temp_collector = DeviceStateCollector(self.config)
            temp_collector.set_session_id(self.session_id)
            state = temp_collector.get_state()
            
            # Call Register RPC
            result = self.stub.Register(state)
            
            if result.result_type == "ack":
                self.registered = True
                print(f"Successfully registered with thor (session: {self.session_id})")
                return True
            else:
                print(f"Registration failed: {result.result_type}")
                return False
                
        except grpc.RpcError as e:
            print(f"Registration RPC error: {e.code()} - {e.details()}")
            return False
        except Exception as e:
            print(f"Registration error: {e}")
            return False
    
    def heartbeat(self) -> bool:
        """Send heartbeat to thor."""
        if not self.stub or not self.registered:
            return False
        
        try:
            # Get current state (create temporary collector for heartbeat)
            from .state import DeviceStateCollector
            temp_collector = DeviceStateCollector(self.config)
            temp_collector.set_session_id(self.session_id)
            state = temp_collector.get_state()
            
            # Call Heartbeat RPC
            result = self.stub.Heartbeat(state)
            
            if result.result_type == "ack":
                with self._lock:
                    self.heartbeat_failures = 0
                return True
            else:
                with self._lock:
                    self.heartbeat_failures += 1
                return False
                
        except grpc.RpcError as e:
            print(f"Heartbeat RPC error: {e.code()} - {e.details()}")
            with self._lock:
                self.heartbeat_failures += 1
            
            # Check if we should enter safe mode
            with self._lock:
                if self.heartbeat_failures >= self.max_heartbeat_failures:
                    print(f"Heartbeat failed {self.heartbeat_failures} times. Entering safe mode.")
                    if self.safety_gate:
                        self.safety_gate.enter_safe_mode()
            
            return False
        except Exception as e:
            print(f"Heartbeat error: {e}")
            with self._lock:
                self.heartbeat_failures += 1
            return False
    
    def start_heartbeat(self):
        """Start heartbeat thread."""
        if self.heartbeat_running:
            return
        
        self.heartbeat_running = True
        self.heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self.heartbeat_thread.start()
        print("Heartbeat started")
    
    def stop_heartbeat(self):
        """Stop heartbeat thread."""
        self.heartbeat_running = False
        if self.heartbeat_thread:
            self.heartbeat_thread.join(timeout=2)
        print("Heartbeat stopped")
    
    def _heartbeat_loop(self):
        """Heartbeat loop."""
        while self.heartbeat_running:
            if self.registered:
                self.heartbeat()
            time.sleep(self.config.heartbeat_interval_sec)
    
    def close(self):
        """Close the connection."""
        if self.channel:
            self.channel.close()
            self.channel = None
            self.stub = None
        self.registered = False
