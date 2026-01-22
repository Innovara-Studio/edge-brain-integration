"""gRPC server implementation for EdgeBridge service."""
import grpc
import time
import uuid
from concurrent import futures
from typing import Iterator

# Import generated protobuf code
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import edge_pb2
    import edge_pb2_grpc
except ImportError:
    # Fallback: try to import from proto directory
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'proto'))
    import edge_pb2
    import edge_pb2_grpc

from .config import Config
from .registry import DeviceRegistry
from .auth import AuthManager
from .command_queue import CommandQueueManager


class EdgeBridgeServicer(edge_pb2_grpc.EdgeBridgeServicer):
    """Implementation of EdgeBridge service."""
    
    def __init__(self, config: Config, registry: DeviceRegistry, 
                 brain_core_queue=None, event_queue=None, command_queue_mgr=None):
        self.config = config
        self.registry = registry
        self.brain_core_queue = brain_core_queue  # Queue to send frames to brain-core
        self.event_queue = event_queue  # Queue to send events to event-exporter
        self.command_queue_mgr = command_queue_mgr or CommandQueueManager()
    
    def Register(self, request: edge_pb2.DeviceState, context) -> edge_pb2.BrainResult:
        """Handle device registration."""
        device_id = request.header.device_id
        session_id = request.header.session_id
        fw_version = request.header.fw_version
        hw_profile = request.header.hw_profile
        
        # Register device
        self.registry.register(device_id, session_id, fw_version, hw_profile)
        
        # Emit event
        if self.event_queue:
            self.event_queue.put({
                'ts_unix_ms': int(time.time() * 1000),
                'trace_id': str(uuid.uuid4()),
                'device_id': device_id,
                'session_id': session_id,
                'event_type': 'register',
                'severity': 'info',
                'fw_version': fw_version,
                'hw_profile': hw_profile
            })
        
        print(f"Device registered: {device_id} (session: {session_id})")
        
        # Return success result
        return edge_pb2.BrainResult(
            header=edge_pb2.Header(
                device_id=device_id,
                session_id=session_id,
                ts_unix_ms=int(time.time() * 1000),
                fw_version="thor-0.1.0",
                hw_profile="thor"
            ),
            result_type="ack",
            confidence=1.0
        )
    
    def Heartbeat(self, request: edge_pb2.DeviceState, context) -> edge_pb2.BrainResult:
        """Handle device heartbeat."""
        device_id = request.header.device_id
        session_id = request.header.session_id
        
        # Update heartbeat
        exists = self.registry.update_heartbeat(device_id, session_id)
        
        # Emit event
        if self.event_queue:
            self.event_queue.put({
                'ts_unix_ms': int(time.time() * 1000),
                'trace_id': str(uuid.uuid4()),
                'device_id': device_id,
                'session_id': session_id,
                'event_type': 'heartbeat',
                'severity': 'info'
            })
        
        if not exists:
            print(f"Warning: Heartbeat from unregistered device: {device_id}")
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Device {device_id} not registered")
            return edge_pb2.BrainResult(
                header=edge_pb2.Header(
                    device_id=device_id,
                    session_id=session_id,
                    ts_unix_ms=int(time.time() * 1000)
                ),
                result_type="nack"
            )
        
        return edge_pb2.BrainResult(
            header=edge_pb2.Header(
                device_id=device_id,
                session_id=session_id,
                ts_unix_ms=int(time.time() * 1000),
                fw_version="thor-0.1.0",
                hw_profile="thor"
            ),
            result_type="ack",
            confidence=1.0
        )
    
    def Stream(self, request_iterator: Iterator[edge_pb2.ClientMsg], 
               context) -> Iterator[edge_pb2.ServerMsg]:
        """Handle bidirectional streaming."""
        import queue
        import threading
        
        device_id = None
        session_id = None
        frame_count = 0
        
        # Queue for commands from brain-core
        command_queue = queue.Queue()
        
        # Thread to process incoming messages
        def process_requests():
            nonlocal device_id, session_id, frame_count
            try:
                for client_msg in request_iterator:
                    trace_id = str(uuid.uuid4())
                    
                    if client_msg.HasField('frame'):
                        # Handle SensorFrame
                        frame = client_msg.frame
                        device_id = frame.header.device_id
                        session_id = frame.header.session_id
                        frame_count += 1
                        
                        # Forward to brain-core
                        if self.brain_core_queue:
                            self.brain_core_queue.put({
                                'type': 'frame',
                                'frame': frame,
                                'trace_id': trace_id,
                                'device_id': device_id
                            })
                        
                        # Emit event
                        if self.event_queue:
                            self.event_queue.put({
                                'ts_unix_ms': int(time.time() * 1000),
                                'trace_id': trace_id,
                                'device_id': device_id,
                                'session_id': session_id,
                                'event_type': 'frame_received',
                                'severity': 'info'
                            })
                        
                        if frame_count % 10 == 0:
                            print(f"Received {frame_count} frames from {device_id}")
                    
                    elif client_msg.HasField('state'):
                        # Handle DeviceState
                        state = client_msg.state
                        device_id = state.header.device_id
                        session_id = state.header.session_id
                        
                        # Update registry
                        if device_id:
                            self.registry.update_heartbeat(device_id, session_id)
                    
                    elif client_msg.HasField('result'):
                        # Handle BrainResult (ack from nano)
                        result = client_msg.result
                        device_id = result.header.device_id
                        trace_id = result.trace_id
                        
                        # Emit event
                        if self.event_queue:
                            self.event_queue.put({
                                'ts_unix_ms': int(time.time() * 1000),
                                'trace_id': trace_id,
                                'device_id': device_id,
                                'session_id': session_id,
                                'event_type': 'command_ack',
                                'severity': 'info',
                                'result_type': result.result_type
                            })
                        
                        print(f"Received ack from {device_id} for trace_id: {trace_id}")
            except Exception as e:
                print(f"Stream request processing error: {e}")
        
        # Start request processing thread
        req_thread = threading.Thread(target=process_requests, daemon=True)
        req_thread.start()
        
        # Yield commands from brain-core
        try:
            while device_id is None:
                import time
                time.sleep(0.1)  # Wait for first message to get device_id
            
            while True:
                # Check for commands from brain-core for this device
                command_item = self.command_queue_mgr.get_command(device_id, timeout=0.1)
                if command_item:
                    command = command_item.get('command')
                    if command:
                        # Yield command to client
                        server_msg = edge_pb2.ServerMsg(command=command)
                        yield server_msg
                
                # Small delay to avoid busy waiting
                import time
                time.sleep(0.01)
        except GeneratorExit:
            pass
        except Exception as e:
            print(f"Stream error: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
        finally:
            # Clean up command queue when stream ends
            if device_id:
                self.command_queue_mgr.remove_queue(device_id)


class GRPCServer:
    """gRPC server wrapper."""
    
    def __init__(self, config: Config, registry: DeviceRegistry,
                 brain_core_queue=None, event_queue=None, command_queue_mgr=None):
        self.config = config
        self.registry = registry
        self.brain_core_queue = brain_core_queue
        self.event_queue = event_queue
        self.command_queue_mgr = command_queue_mgr
        self.server = None
    
    def start(self):
        """Start the gRPC server."""
        # Create server
        self.server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
        
        # Add servicer
        servicer = EdgeBridgeServicer(
            self.config, self.registry, 
            self.brain_core_queue, self.event_queue, self.command_queue_mgr
        )
        edge_pb2_grpc.add_EdgeBridgeServicer_to_server(servicer, self.server)
        
        # Setup TLS if enabled
        if self.config.mtls_enabled:
            auth_mgr = AuthManager(self.config.ca_cert_path)
            ssl_context = auth_mgr.get_ssl_context(
                self.config.server_cert_path,
                self.config.server_key_path
            )
            self.server.add_secure_port(
                f'{self.config.grpc_host}:{self.config.grpc_port}',
                ssl_context
            )
            print(f"Starting gRPC server with mTLS on {self.config.grpc_host}:{self.config.grpc_port}")
        else:
            self.server.add_insecure_port(
                f'{self.config.grpc_host}:{self.config.grpc_port}'
            )
            print(f"Starting gRPC server (insecure) on {self.config.grpc_host}:{self.config.grpc_port}")
        
        # Start server
        self.server.start()
        print("gRPC server started")
        
        # Wait for termination
        try:
            self.server.wait_for_termination()
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the gRPC server."""
        if self.server:
            self.server.stop(0)
            print("gRPC server stopped")
