"""Bidirectional streaming handler."""
import threading
import time
import uuid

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
from .grpc_client import GRPCClient
from .state import DeviceStateCollector
from .capture.dummy_source import DummySource
from .preprocess.basic_encoder import BasicEncoder
from .safety_gate import SafetyGate
from .spooler import Spooler
from .spooler import Spooler


class Streamer:
    """Bidirectional stream handler."""
    
    def __init__(self, config: Config, grpc_client: GRPCClient,
                 state_collector: DeviceStateCollector,
                 safety_gate: SafetyGate, spooler: Spooler):
        self.config = config
        self.grpc_client = grpc_client
        self.state_collector = state_collector
        self.safety_gate = safety_gate
        self.spooler = spooler
        
        self.capture_source = DummySource(width=640, height=480, fps=30.0)
        self.encoder = BasicEncoder()
        
        self.running = False
        self.stream_thread = None
    
    def stop(self):
        """Stop streaming."""
        self.running = False
        if self.stream_thread:
            self.stream_thread.join(timeout=2)
        print("Streaming stopped")
    
    def _stream_loop(self):
        """Bidirectional streaming loop."""
        if not self.grpc_client.stub:
            print("gRPC client not connected. Cannot start streaming.")
            return
        
        try:
            # Create bidirectional stream
            stream = self.grpc_client.stub.Stream()
            
            # Start receiving in a separate thread
            import queue
            recv_queue = queue.Queue()
            
            def receive_worker():
                try:
                    for server_msg in stream:
                        if not self.running:
                            break
                        recv_queue.put(server_msg)
                except Exception as e:
                    print(f"Stream receive error: {e}")
                    recv_queue.put(None)  # Signal error
            
            recv_thread = threading.Thread(target=receive_worker, daemon=True)
            recv_thread.start()
            
            frame_counter = 0
            
            # Send frames and handle received commands
            for frame_data, meta in self.capture_source.iter_frames():
                if not self.running:
                    break
                
                # Check for received commands (non-blocking)
                try:
                    server_msg = recv_queue.get_nowait()
                    if server_msg is None:
                        break  # Error signal
                    
                    if server_msg.HasField('command'):
                        command = server_msg.command
                        
                        # Check safety gate
                        if self.safety_gate.check_command(command):
                            # Execute command
                            result = self._execute_command(command)
                            
                            # Send result back
                            result_msg = edge_pb2.ClientMsg(result=result)
                            try:
                                stream.send(result_msg)
                            except Exception as e:
                                print(f"Failed to send result: {e}")
                        else:
                            print(f"Command rejected by safety gate: {command.trace_id}")
                except queue.Empty:
                    pass  # No command received
                
                # Encode frame
                encoded_data, encoding = self.encoder.encode(frame_data, "raw")
                
                # Create SensorFrame
                frame = edge_pb2.SensorFrame(
                    header=edge_pb2.Header(
                        device_id=self.config.device_id,
                        session_id=self.grpc_client.session_id,
                        ts_unix_ms=int(time.time() * 1000),
                        fw_version=self.config.fw_version,
                        hw_profile=self.config.hw_profile
                    ),
                    modality="rgb",
                    payload=encoded_data,
                    encoding=encoding,
                    width=640,
                    height=480,
                    fps=30.0,
                    meta=meta
                )
                
                # Create ClientMsg
                client_msg = edge_pb2.ClientMsg(frame=frame)
                
                # Send frame
                try:
                    stream.send(client_msg)
                    frame_counter += 1
                except Exception as e:
                    print(f"Failed to send frame: {e}")
                    break
                
                # Send state periodically (every 10 frames)
                if frame_counter % 10 == 0:
                    state = self.state_collector.get_state()
                    state_msg = edge_pb2.ClientMsg(state=state)
                    try:
                        stream.send(state_msg)
                    except Exception as e:
                        print(f"Failed to send state: {e}")
            
            # Close stream
            stream.close()
            
        except Exception as e:
            print(f"Stream error: {e}")
            import traceback
            traceback.print_exc()
    
    def start(self):
        """Start streaming."""
        if self.running:
            return
        
        self.running = True
        
        # Start single bidirectional stream thread
        self.stream_thread = threading.Thread(target=self._stream_loop, daemon=True)
        self.stream_thread.start()
        
        print("Streaming started")
    
    def _execute_command(self, command: edge_pb2.BrainCommand) -> edge_pb2.BrainResult:
        """Execute a command and return result."""
        start_time = time.time()
        
        # Simulate command execution
        # In real implementation, this would control actuators, change modes, etc.
        print(f"Executing command: {command.command_type} (trace_id: {command.trace_id})")
        
        # Calculate latency
        latency_ms = int((time.time() - start_time) * 1000)
        
        # Create result
        result = edge_pb2.BrainResult(
            header=edge_pb2.Header(
                device_id=self.config.device_id,
                session_id=self.grpc_client.session_id,
                ts_unix_ms=int(time.time() * 1000),
                fw_version=self.config.fw_version,
                hw_profile=self.config.hw_profile
            ),
            result_type="ack",
            confidence=1.0,
            outputs={
                "latency_ms": str(latency_ms)
            },
            trace_id=command.trace_id
        )
        
        return result
