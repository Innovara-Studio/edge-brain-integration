"""Dummy data source for testing."""
import time
import random
from typing import Iterator, Tuple


class DummySource:
    """Dummy data source that generates fake sensor frames."""
    
    def __init__(self, width: int = 640, height: int = 480, fps: float = 30.0):
        self.width = width
        self.height = height
        self.fps = fps
        self.frame_interval = 1.0 / fps
        self.frame_count = 0
    
    def get_frame(self) -> Tuple[bytes, dict]:
        """Get a dummy frame."""
        # Generate dummy bytes (simulating JPEG or raw data)
        # In real implementation, this would come from camera
        dummy_size = self.width * self.height * 3  # RGB
        dummy_data = bytes([random.randint(0, 255) for _ in range(min(dummy_size, 1024))])
        
        self.frame_count += 1
        
        meta = {
            'frame_number': str(self.frame_count),
            'source': 'dummy'
        }
        
        return dummy_data, meta
    
    def iter_frames(self) -> Iterator[Tuple[bytes, dict]]:
        """Iterator that yields frames at specified FPS."""
        last_time = time.time()
        
        while True:
            current_time = time.time()
            elapsed = current_time - last_time
            
            if elapsed >= self.frame_interval:
                yield self.get_frame()
                last_time = current_time
            else:
                time.sleep(self.frame_interval - elapsed)
                yield self.get_frame()
                last_time = time.time()
