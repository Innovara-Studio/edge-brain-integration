"""Main entry point for nano agent."""
import argparse
import sys
import signal
from .config import Config
from .agent import NanoAgent


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description='Nano Agent')
    parser.add_argument('--config', type=str, required=True,
                       help='Path to configuration file')
    args = parser.parse_args()
    
    # Load configuration
    try:
        config = Config(args.config)
    except Exception as e:
        print(f"Failed to load configuration: {e}")
        sys.exit(1)
    
    # Create and start agent
    agent = NanoAgent(config)
    
    # Handle shutdown
    def signal_handler(sig, frame):
        print("\nShutting down...")
        agent.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start agent (blocking)
    try:
        agent.start()
    except KeyboardInterrupt:
        agent.stop()


if __name__ == "__main__":
    main()
