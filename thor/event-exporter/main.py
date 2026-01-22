"""Main entry point for event-exporter service."""
import os
import sys
import queue
import signal
from .config import Config
from .exporter import MQTTExporter


def main():
    """Main function."""
    # Load configuration
    config_path = os.getenv("CONFIG_PATH", "thor/configs/thor.yaml")
    config = Config(config_path)
    
    # Create queue for events
    # In production, use proper message queue (Redis, RabbitMQ, etc.)
    event_queue = queue.Queue()
    
    # Create and start exporter
    exporter = MQTTExporter(config, event_queue)
    exporter.start()
    
    # Handle shutdown
    def signal_handler(sig, frame):
        print("\nShutting down...")
        exporter.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Keep running
    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        exporter.stop()


if __name__ == "__main__":
    main()
