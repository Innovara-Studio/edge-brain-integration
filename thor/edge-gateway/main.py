"""Main entry point for edge-gateway service."""
import os
import sys
import queue
import signal
from .config import Config
from .registry import DeviceRegistry
from .server import GRPCServer
from .command_queue import CommandQueueManager


def main():
    """Main function."""
    # Load configuration
    config_path = os.getenv("CONFIG_PATH", "thor/configs/thor.yaml")
    config = Config(config_path)
    
    # Create registry
    registry = DeviceRegistry(config.registry_file)
    
    # Create queues for inter-service communication
    # In production, use proper message queue (Redis, RabbitMQ, etc.)
    brain_core_queue = queue.Queue()
    event_queue = queue.Queue()
    command_queue_mgr = CommandQueueManager()
    
    # Create and start server
    server = GRPCServer(config, registry, brain_core_queue, event_queue, command_queue_mgr)
    
    # Handle shutdown
    def signal_handler(sig, frame):
        print("\nShutting down...")
        server.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start server (blocking)
    server.start()


if __name__ == "__main__":
    main()
