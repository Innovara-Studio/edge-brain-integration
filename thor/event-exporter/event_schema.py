"""Event schema definitions."""
from typing import Dict, Any, Optional
import time


def create_event(
    event_type: str,
    device_id: str,
    session_id: Optional[str] = None,
    trace_id: Optional[str] = None,
    severity: str = "info",
    fw_version: Optional[str] = None,
    hw_profile: Optional[str] = None,
    policy_version: Optional[str] = None,
    model_version: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """Create a standardized event dictionary."""
    event = {
        'ts_unix_ms': int(time.time() * 1000),
        'trace_id': trace_id or '',
        'device_id': device_id,
        'session_id': session_id or '',
        'event_type': event_type,
        'severity': severity,
        'model_version': model_version or 'none',
        'policy_version': policy_version or 'rule-v1',
        'fw_version': fw_version or '',
        'hw_profile': hw_profile or ''
    }
    
    # Add any additional fields
    event.update(kwargs)
    
    return event
