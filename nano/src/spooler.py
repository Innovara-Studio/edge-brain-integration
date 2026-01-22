"""Spooler for offline event storage."""
import json
import os
import time
from typing import Dict, List
from threading import Lock

from .config import Config


class Spooler:
    """Spooler for storing events when offline."""
    
    def __init__(self, config: Config):
        self.config = config
        self.spool_dir = config.spool_dir
        self._lock = Lock()
        
        # Create spool directory
        os.makedirs(self.spool_dir, exist_ok=True)
    
    def spool_event(self, event: Dict) -> str:
        """Store an event to spool directory.
        
        Args:
            event: Event dictionary
        
        Returns:
            Path to spooled file
        """
        timestamp = int(time.time() * 1000)
        trace_id = event.get('trace_id', 'unknown')
        filename = f"{timestamp}_{trace_id}.json"
        filepath = os.path.join(self.spool_dir, filename)
        
        with self._lock:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(event, f, ensure_ascii=False, indent=2)
                return filepath
            except Exception as e:
                print(f"Failed to spool event: {e}")
                return ""
    
    def list_spooled_events(self) -> List[str]:
        """List all spooled event files.
        
        Returns:
            List of file paths
        """
        with self._lock:
            if not os.path.exists(self.spool_dir):
                return []
            
            files = []
            for filename in os.listdir(self.spool_dir):
                if filename.endswith('.json'):
                    files.append(os.path.join(self.spool_dir, filename))
            
            # Sort by filename (which includes timestamp)
            files.sort()
            return files
    
    def load_event(self, filepath: str) -> Dict:
        """Load an event from spool file.
        
        Args:
            filepath: Path to spool file
        
        Returns:
            Event dictionary
        """
        with self._lock:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Failed to load event from {filepath}: {e}")
                return {}
    
    def mark_sent(self, filepath: str):
        """Mark an event as sent (rename or delete).
        
        Args:
            filepath: Path to spool file
        """
        with self._lock:
            try:
                # Option 1: Delete the file
                if os.path.exists(filepath):
                    os.remove(filepath)
                
                # Option 2: Rename to .sent (alternative approach)
                # sent_path = filepath + '.sent'
                # if os.path.exists(filepath):
                #     os.rename(filepath, sent_path)
            except Exception as e:
                print(f"Failed to mark event as sent: {e}")
    
    def clear_spool(self):
        """Clear all spooled events."""
        with self._lock:
            try:
                for filename in os.listdir(self.spool_dir):
                    filepath = os.path.join(self.spool_dir, filename)
                    if os.path.isfile(filepath) and filename.endswith('.json'):
                        os.remove(filepath)
            except Exception as e:
                print(f"Failed to clear spool: {e}")
    
    def replay_events(self, callback) -> int:
        """Replay all spooled events through a callback.
        
        Args:
            callback: Function to call with each event
        
        Returns:
            Number of events replayed
        """
        events = self.list_spooled_events()
        count = 0
        
        for filepath in events:
            event = self.load_event(filepath)
            if event:
                try:
                    callback(event)
                    self.mark_sent(filepath)
                    count += 1
                except Exception as e:
                    print(f"Failed to replay event {filepath}: {e}")
        
        return count
