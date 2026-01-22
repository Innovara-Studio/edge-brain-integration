-- Edge-Brain Integration Database Schema
-- PostgreSQL schema for backend event storage

-- Device Registry Table
CREATE TABLE IF NOT EXISTS device_registry (
    device_id VARCHAR(100) PRIMARY KEY,
    session_id VARCHAR(100),
    fw_version VARCHAR(50),
    hw_profile VARCHAR(100),
    last_seen_ts BIGINT,
    registered_at_ts BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_device_registry_last_seen ON device_registry(last_seen_ts);
CREATE INDEX IF NOT EXISTS idx_device_registry_session ON device_registry(session_id);

-- Event Log Table
CREATE TABLE IF NOT EXISTS event_log (
    id BIGSERIAL PRIMARY KEY,
    ts_unix_ms BIGINT NOT NULL,
    trace_id VARCHAR(100) NOT NULL,
    device_id VARCHAR(100) NOT NULL,
    session_id VARCHAR(100),
    event_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    model_version VARCHAR(50),
    policy_version VARCHAR(50),
    fw_version VARCHAR(50),
    hw_profile VARCHAR(100),
    payload JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for event_log
CREATE INDEX IF NOT EXISTS idx_event_log_ts ON event_log(ts_unix_ms);
CREATE INDEX IF NOT EXISTS idx_event_log_trace_id ON event_log(trace_id);
CREATE INDEX IF NOT EXISTS idx_event_log_device_id ON event_log(device_id);
CREATE INDEX IF NOT EXISTS idx_event_log_session_id ON event_log(session_id);
CREATE INDEX IF NOT EXISTS idx_event_log_event_type ON event_log(event_type);
CREATE INDEX IF NOT EXISTS idx_event_log_severity ON event_log(severity);
CREATE INDEX IF NOT EXISTS idx_event_log_created_at ON event_log(created_at);

-- Composite index for common queries
CREATE INDEX IF NOT EXISTS idx_event_log_device_ts ON event_log(device_id, ts_unix_ms);
CREATE INDEX IF NOT EXISTS idx_event_log_trace_event ON event_log(trace_id, event_type);

-- Command History Table (optional, for tracking commands)
CREATE TABLE IF NOT EXISTS command_history (
    id BIGSERIAL PRIMARY KEY,
    trace_id VARCHAR(100) NOT NULL,
    device_id VARCHAR(100) NOT NULL,
    session_id VARCHAR(100),
    command_type VARCHAR(50) NOT NULL,
    command_params JSONB,
    safety_level VARCHAR(50),
    ttl_ms INTEGER,
    sent_ts_unix_ms BIGINT,
    ack_ts_unix_ms BIGINT,
    result_type VARCHAR(50),
    latency_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_command_history_trace_id ON command_history(trace_id);
CREATE INDEX IF NOT EXISTS idx_command_history_device_id ON command_history(device_id);
CREATE INDEX IF NOT EXISTS idx_command_history_sent_ts ON command_history(sent_ts_unix_ms);

-- Function to update device_registry updated_at timestamp
CREATE OR REPLACE FUNCTION update_device_registry_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_device_registry_updated_at
    BEFORE UPDATE ON device_registry
    FOR EACH ROW
    EXECUTE FUNCTION update_device_registry_updated_at();

-- View for recent events (last 24 hours)
CREATE OR REPLACE VIEW recent_events AS
SELECT 
    id,
    ts_unix_ms,
    trace_id,
    device_id,
    session_id,
    event_type,
    severity,
    payload,
    created_at
FROM event_log
WHERE ts_unix_ms > EXTRACT(EPOCH FROM NOW() - INTERVAL '24 hours') * 1000
ORDER BY ts_unix_ms DESC;

-- View for device status
CREATE OR REPLACE VIEW device_status AS
SELECT 
    dr.device_id,
    dr.session_id,
    dr.fw_version,
    dr.hw_profile,
    dr.last_seen_ts,
    dr.registered_at_ts,
    CASE 
        WHEN dr.last_seen_ts > EXTRACT(EPOCH FROM NOW() - INTERVAL '1 minute') * 1000 THEN 'online'
        WHEN dr.last_seen_ts > EXTRACT(EPOCH FROM NOW() - INTERVAL '5 minutes') * 1000 THEN 'degraded'
        ELSE 'offline'
    END AS status,
    (SELECT COUNT(*) FROM event_log WHERE device_id = dr.device_id AND event_type = 'error' AND ts_unix_ms > EXTRACT(EPOCH FROM NOW() - INTERVAL '1 hour') * 1000) AS error_count_1h
FROM device_registry dr;

-- Comments
COMMENT ON TABLE device_registry IS 'Device registration and status information';
COMMENT ON TABLE event_log IS 'Event log from edge devices';
COMMENT ON TABLE command_history IS 'Command history for audit trail';
COMMENT ON COLUMN event_log.payload IS 'JSON payload containing event-specific data';
COMMENT ON COLUMN command_history.command_params IS 'JSON parameters for the command';
