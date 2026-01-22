"""MQTT event exporter."""
import json
import queue
import ssl
import threading
import time
from typing import Optional

import paho.mqtt.client as mqtt

from .config import Config
from .event_schema import create_event


class MQTTExporter:
    """MQTT event exporter."""
    
    def __init__(self, config: Config, event_queue: queue.Queue):
        self.config = config
        self.event_queue = event_queue
        self.client: Optional[mqtt.Client] = None
        self.connected = False
        self.running = False
        self.thread = None
    
    def _on_connect(self, client, userdata, flags, rc):
        """MQTT connect callback."""
        if rc == 0:
            self.connected = True
            print("MQTT exporter connected")
        else:
            print(f"MQTT connection failed with code {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """MQTT disconnect callback."""
        self.connected = False
        print("MQTT exporter disconnected")
    
    def _setup_mqtt_client(self):
        """Setup MQTT client with TLS."""
        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        
        # Setup TLS if enabled
        if self.config.mqtt_tls:
            self.client.tls_set(
                ca_certs=self.config.ca_cert_path,
                cert_reqs=ssl.CERT_REQUIRED,
                tls_version=ssl.PROTOCOL_TLS
            )
        
        # Set username and password
        self.client.username_pw_set(
            self.config.mqtt_username,
            self.config.mqtt_password
        )
    
    def _connect(self):
        """Connect to MQTT broker."""
        try:
            self.client.connect(
                self.config.mqtt_host,
                self.config.mqtt_port,
                60  # keepalive
            )
            self.client.loop_start()
        except Exception as e:
            print(f"Failed to connect to MQTT broker: {e}")
    
    def _publish_event(self, event: dict):
        """Publish an event to MQTT."""
        if not self.connected or not self.client:
            return
        
        device_id = event.get('device_id', 'unknown')
        topic = f"{self.config.topic_prefix}/{device_id}/event"
        
        try:
            payload = json.dumps(event, ensure_ascii=False)
            result = self.client.publish(topic, payload, qos=1)
            
            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                print(f"Failed to publish event to {topic}: {result.rc}")
        except Exception as e:
            print(f"Error publishing event: {e}")
    
    def start(self):
        """Start the exporter."""
        self.running = True
        self._setup_mqtt_client()
        self._connect()
        
        # Start processing thread
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        print("Event exporter started")
    
    def stop(self):
        """Stop the exporter."""
        self.running = False
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
        if self.thread:
            self.thread.join(timeout=5)
        print("Event exporter stopped")
    
    def _run(self):
        """Main processing loop."""
        while self.running:
            try:
                # Get event from queue (non-blocking)
                try:
                    event = self.event_queue.get(timeout=1.0)
                except queue.Empty:
                    # Reconnect if disconnected
                    if not self.connected:
                        try:
                            self._connect()
                        except:
                            pass
                    continue
                
                # Publish event
                if self.connected:
                    self._publish_event(event)
                else:
                    # Reconnect and retry
                    try:
                        self._connect()
                        time.sleep(1)
                        if self.connected:
                            self._publish_event(event)
                    except:
                        print("Failed to reconnect to MQTT broker")
                
            except Exception as e:
                print(f"Event exporter error: {e}")
                import traceback
                traceback.print_exc()
