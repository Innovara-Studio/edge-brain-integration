"""Safety gate for command validation."""
import threading
import time
from typing import Dict

# Import generated protobuf code
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    import edge_pb2
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'proto'))
    import edge_pb2

from .config import Config


class SafetyGate:
    """Safety gate for command validation."""
    
    # Allowed command types
    ALLOWED_COMMAND_TYPES = {"set_mode", "actuate", "update_param", "emergency_stop"}
    
    def __init__(self, config: Config):
        self.config = config
        self.safe_mode = False
        self._lock = threading.Lock()
    
    def check_command(self, command: edge_pb2.BrainCommand) -> bool:
        """Check if command is safe to execute.
        
        Returns:
            True if command is safe, False otherwise
        """
        # Check TTL
        if command.ttl_ms <= 0:
            print(f"Command rejected: TTL expired or invalid (ttl_ms={command.ttl_ms})")
            return False
        
        # Check if command is expired
        current_time_ms = int(time.time() * 1000)
        command_time_ms = command.header.ts_unix_ms
        age_ms = current_time_ms - command_time_ms
        
        if age_ms > command.ttl_ms:
            print(f"Command rejected: TTL expired (age={age_ms}ms, ttl={command.ttl_ms}ms)")
            return False
        
        # Check command type whitelist
        if command.command_type not in self.ALLOWED_COMMAND_TYPES:
            print(f"Command rejected: Unknown command type ({command.command_type})")
            return False
        
        # Emergency stop always allowed
        if command.safety_level == "emergency_stop":
            print("Emergency stop command received - executing immediately")
            return True
        
        # If in safe mode, only allow emergency_stop
        with self._lock:
            if self.safe_mode and command.safety_level != "emergency_stop":
                print(f"Command rejected: Safe mode active (command_type={command.command_type})")
                return False
        
        # Check parameter ranges (example rules)
        if command.command_type == "actuate":
            # Example: Check if params are within safe ranges
            if "power" in command.params:
                try:
                    power = float(command.params["power"])
                    if power < 0.0 or power > 100.0:
                        print(f"Command rejected: Power out of range ({power})")
                        return False
                except ValueError:
                    print(f"Command rejected: Invalid power value ({command.params['power']})")
                    return False
        
        return True
    
    def enter_safe_mode(self):
        """Enter safe mode."""
        with self._lock:
            if not self.safe_mode:
                self.safe_mode = True
                print("Entered safe mode")
                # In real implementation, this would:
                # - Stop all actuators
                # - Reduce sensor sampling rate
                # - Only maintain basic reporting
    
    def exit_safe_mode(self):
        """Exit safe mode."""
        with self._lock:
            if self.safe_mode:
                self.safe_mode = False
                print("Exited safe mode")
    
    def is_safe_mode(self) -> bool:
        """Check if in safe mode."""
        with self._lock:
            return self.safe_mode
