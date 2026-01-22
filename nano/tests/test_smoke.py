"""Smoke tests for nano agent."""
import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from config import Config
from safety_gate import SafetyGate


class TestConfig(unittest.TestCase):
    """Test configuration loading."""
    
    def test_config_load(self):
        """Test that config can be loaded."""
        config_path = os.path.join(os.path.dirname(__file__), '..', 'configs', 'nano.yaml')
        if os.path.exists(config_path):
            config = Config(config_path)
            self.assertIsNotNone(config.device_id)
            self.assertIsNotNone(config.thor_host)
        else:
            self.skipTest("Config file not found")


class TestSafetyGate(unittest.TestCase):
    """Test safety gate."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a minimal config
        class MinimalConfig:
            def __init__(self):
                self.device_id = "test-device"
                self.safe_mode_on_disconnect = True
        
        self.config = MinimalConfig()
        self.safety_gate = SafetyGate(self.config)
    
    def test_safe_mode(self):
        """Test safe mode functionality."""
        self.assertFalse(self.safety_gate.is_safe_mode())
        self.safety_gate.enter_safe_mode()
        self.assertTrue(self.safety_gate.is_safe_mode())
        self.safety_gate.exit_safe_mode()
        self.assertFalse(self.safety_gate.is_safe_mode())


if __name__ == '__main__':
    unittest.main()
