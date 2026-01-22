"""Smoke tests for edge-gateway."""
import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from registry import DeviceRegistry


class TestRegistry(unittest.TestCase):
    """Test device registry."""
    
    def setUp(self):
        """Set up test fixtures."""
        import tempfile
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
        self.temp_file.close()
        self.registry = DeviceRegistry(self.temp_file.name)
    
    def tearDown(self):
        """Clean up."""
        import os
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_register_device(self):
        """Test device registration."""
        self.registry.register("test-device", "session-123", "0.1.0", "test-hw")
        device = self.registry.get_device("test-device")
        self.assertIsNotNone(device)
        self.assertEqual(device['device_id'], "test-device")
        self.assertEqual(device['session_id'], "session-123")
    
    def test_update_heartbeat(self):
        """Test heartbeat update."""
        self.registry.register("test-device", "session-123", "0.1.0", "test-hw")
        result = self.registry.update_heartbeat("test-device", "session-456")
        self.assertTrue(result)
        device = self.registry.get_device("test-device")
        self.assertEqual(device['session_id'], "session-456")


if __name__ == '__main__':
    unittest.main()
