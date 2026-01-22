"""Main entry point for brain-core service."""
import os
import sys
import queue
import signal
from .config import Config
from .router import BrainCoreRouter


def main():
    """Main function."""
    # Load configuration
    config_path = os.getenv("CONFIG_PATH", "thor/configs/thor.yaml")
    config = Config(config_path)
    
    # Create queues for inter-service communication
    # In production, use proper message queue (Redis, RabbitMQ, etc.)
    # For now, we use a shared command_queue_mgr passed via environment or file
    # In Docker, these would be separate containers using Redis/RabbitMQ
    input_queue = queue.Queue()  # Receive from edge-gateway
    command_queue_mgr = None  # Will be shared with edge-gateway (in production, use Redis)
    event_queue = queue.Queue()  # Send to event-exporter
    
    # Create and start router
    router = BrainCoreRouter(config, input_queue, command_queue_mgr, event_queue)
    router.start()
    
    # Handle shutdown
    def signal_handler(sig, frame):
        print("\nShutting down...")
        router.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Keep running
    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        router.stop()


if __name__ == "__main__":
    main()
