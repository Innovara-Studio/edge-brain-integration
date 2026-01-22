# API 文檔

## 目錄

1. [gRPC API](#grpc-api)
2. [MQTT API](#mqtt-api)
3. [配置 API](#配置-api)
4. [事件格式](#事件格式)

## gRPC API

### EdgeBridge 服務

#### Register

註冊裝置到 thor 節點。

**請求**：
```protobuf
message DeviceState {
  Header header = 1;
  float cpu_util = 2;
  float mem_util = 3;
  float temp_c = 4;
  float drop_rate = 5;
  string net_state = 6;
  repeated string errors = 7;
}
```

**回應**：
```protobuf
message BrainResult {
  Header header = 1;
  string result_type = 2;  // "ack" 或 "nack"
  float confidence = 3;
  map<string, string> outputs = 4;
  repeated string warnings = 5;
  string trace_id = 6;
}
```

**範例**：
```python
state = edge_pb2.DeviceState(
    header=edge_pb2.Header(
        device_id="nano-001",
        session_id="session-123",
        ts_unix_ms=int(time.time() * 1000),
        fw_version="0.1.0",
        hw_profile="jetson-nano"
    ),
    cpu_util=45.0,
    mem_util=60.0,
    temp_c=55.0,
    drop_rate=0.0,
    net_state="connected"
)

result = stub.Register(state)
```

#### Heartbeat

發送心跳維持連線。

**請求**：同 `Register`（DeviceState）

**回應**：同 `Register`（BrainResult）

**範例**：
```python
state = get_current_state()
result = stub.Heartbeat(state)
```

#### Stream

雙向串流，用於傳輸感測器資料和接收指令。

**請求流**（ClientMsg）：
```protobuf
message ClientMsg {
  oneof msg {
    SensorFrame frame = 1;
    DeviceState state = 2;
    BrainResult result = 3;
  }
}
```

**回應流**（ServerMsg）：
```protobuf
message ServerMsg {
  oneof msg {
    BrainCommand command = 1;
    BrainResult result = 2;
  }
}
```

**範例**：
```python
def stream_frames():
    stream = stub.Stream()
    
    # 發送 frame
    frame = create_sensor_frame()
    client_msg = edge_pb2.ClientMsg(frame=frame)
    stream.send(client_msg)
    
    # 接收 command
    for server_msg in stream:
        if server_msg.HasField('command'):
            command = server_msg.command
            # 處理指令
            result = execute_command(command)
            # 回傳結果
            result_msg = edge_pb2.ClientMsg(result=result)
            stream.send(result_msg)
```

### 訊息類型

#### Header

所有訊息的通用標頭。

```protobuf
message Header {
  string device_id = 1;      // 裝置 ID
  string session_id = 2;     // 會話 ID
  int64 ts_unix_ms = 3;     // Unix 時間戳（毫秒）
  string fw_version = 4;    // 韌體版本
  string hw_profile = 5;    // 硬體型號
}
```

#### SensorFrame

感測器資料幀。

```protobuf
message SensorFrame {
  Header header = 1;
  string modality = 2;           // "rgb", "depth", "imu" 等
  bytes payload = 3;             // 編碼後的資料
  string encoding = 4;            // "jpeg", "raw", "h264" 等
  int32 width = 5;               // 影像寬度
  int32 height = 6;              // 影像高度
  float fps = 7;                 // 幀率
  map<string, string> meta = 8; // 額外元資料
}
```

#### DeviceState

裝置狀態資訊。

```protobuf
message DeviceState {
  Header header = 1;
  float cpu_util = 2;            // CPU 使用率（0-100）
  float mem_util = 3;             // 記憶體使用率（0-100）
  float temp_c = 4;               // 溫度（攝氏）
  float drop_rate = 5;            // 資料丟失率（0-1）
  string net_state = 6;          // "connected", "disconnected", "degraded"
  repeated string errors = 7;     // 錯誤列表
}
```

#### BrainCommand

大腦下發的指令。

```protobuf
message BrainCommand {
  Header header = 1;
  string command_type = 2;        // "set_mode", "actuate", "update_param", "emergency_stop"
  map<string, string> params = 3; // 指令參數
  string safety_level = 4;        // "normal", "caution", "emergency_stop"
  int32 ttl_ms = 5;               // 存活時間（毫秒），必填
  string trace_id = 6;            // 追蹤 ID
}
```

**指令類型說明**：

- `set_mode`：設定運作模式
  - 參數：`mode`（"normal", "safe", "maintenance"）
  
- `actuate`：執行動作
  - 參數：`power`（0-100）、`direction` 等
  
- `update_param`：更新參數
  - 參數：各種配置參數
  
- `emergency_stop`：緊急停止
  - 無參數

#### BrainResult

指令執行結果。

```protobuf
message BrainResult {
  Header header = 1;
  string result_type = 2;         // "ack", "nack", "error"
  float confidence = 3;           // 信心度（0-1）
  map<string, string> outputs = 4; // 輸出資料（如 latency_ms）
  repeated string warnings = 5;    // 警告列表
  string trace_id = 6;            // 對應的 trace_id
}
```

## MQTT API

### 連線設定

- **協議**：MQTT over TLS
- **端口**：8883
- **認證**：帳密 + TLS
- **QoS**：1（至少一次傳遞）

### Topic 格式

#### 事件 Topic

```
nano/<device_id>/event
```

**範例**：
- `nano/nano-001/event`
- `nano/nano-002/event`

#### 狀態 Topic（可選）

```
nano/<device_id>/state
```

### 事件格式

所有事件為 JSON 格式，包含以下必填欄位：

```json
{
  "ts_unix_ms": 1704067200000,
  "trace_id": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "register",
  "severity": "info",
  "model_version": "none",
  "policy_version": "rule-v1",
  "fw_version": "0.1.0",
  "hw_profile": "jetson-nano"
}
```

### 事件類型

#### register

裝置註冊事件。

```json
{
  "ts_unix_ms": 1704067200000,
  "trace_id": "xxx",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "register",
  "severity": "info",
  "fw_version": "0.1.0",
  "hw_profile": "jetson-nano"
}
```

#### heartbeat

心跳事件。

```json
{
  "ts_unix_ms": 1704067201000,
  "trace_id": "xxx",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "heartbeat",
  "severity": "info"
}
```

#### frame_received

收到感測器幀事件。

```json
{
  "ts_unix_ms": 1704067202000,
  "trace_id": "xxx",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "frame_received",
  "severity": "info"
}
```

#### command_sent

下發指令事件。

```json
{
  "ts_unix_ms": 1704067203000,
  "trace_id": "xxx",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "command_sent",
  "severity": "info",
  "command_type": "set_mode",
  "policy_version": "rule-v1",
  "model_version": "none"
}
```

#### command_ack

指令確認事件。

```json
{
  "ts_unix_ms": 1704067203500,
  "trace_id": "xxx",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "command_ack",
  "severity": "info",
  "result_type": "ack"
}
```

#### error

錯誤事件。

```json
{
  "ts_unix_ms": 1704067204000,
  "trace_id": "xxx",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "error",
  "severity": "error",
  "error_message": "Connection timeout"
}
```

### 訂閱範例

#### Python

```python
import paho.mqtt.client as mqtt
import ssl

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected")
        client.subscribe("nano/+/event")

def on_message(client, userdata, msg):
    print(f"Topic: {msg.topic}, Message: {msg.payload}")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.tls_set(ca_certs="thor/certs/dev-ca/ca.crt", cert_reqs=ssl.CERT_REQUIRED)
client.username_pw_set("thor", "change_me")
client.connect("localhost", 8883, 60)
client.loop_forever()
```

#### 命令列

```bash
mosquitto_sub -h localhost -p 8883 \
    -t "nano/+/event" \
    --cafile thor/certs/dev-ca/ca.crt \
    -u thor -P change_me
```

## 配置 API

### nano.yaml

```yaml
node:
  role: "nano"
  device_id: "nano-001"      # 裝置 ID
  hw_profile: "unknown"        # 硬體型號
  fw_version: "0.1.0"         # 韌體版本

network:
  thor_host: "localhost"       # thor 主機地址
  grpc_port: 50051            # gRPC 端口
  mqtt_host: "localhost"      # MQTT broker 地址
  mqtt_tls_port: 8883        # MQTT TLS 端口

security:
  grpc_mtls_enabled: true     # 啟用 mTLS
  ca_cert_path: "/etc/nano/certs/ca.crt"
  client_cert_path: "/etc/nano/certs/nano.crt"
  client_key_path: "/etc/nano/certs/nano.key"

mqtt:
  username: "nano"            # MQTT 用戶名
  password: "change_me"       # MQTT 密碼
  topic_prefix: "nano"        # Topic 前綴

runtime:
  heartbeat_interval_sec: 5   # 心跳間隔（秒）
  safe_mode_on_disconnect: true  # 斷線時進入安全模式
  spool_dir: "/var/lib/nano-agent/spool"  # Spool 目錄
  max_heartbeat_failures: 3   # 最大心跳失敗次數
```

### thor.yaml

```yaml
node:
  role: "thor"
  node_id: "thor-001"

edge_gateway:
  grpc_port: 50051
  grpc_host: "0.0.0.0"
  mtls_enabled: true
  ca_cert_path: "/etc/thor/certs/ca.crt"
  server_cert_path: "/etc/thor/certs/thor.crt"
  server_key_path: "/etc/thor/certs/thor.key"
  registry_file: "/var/lib/thor-agent/registry.json"

brain_core:
  policy_version: "rule-v1"
  command_interval_frames: 30  # 每 N 個 frame 下發指令
  default_ttl_ms: 3000         # 預設 TTL（毫秒）
  model_version: "none"

event_exporter:
  mqtt_host: "mosquitto"
  mqtt_port: 8883
  mqtt_tls: true
  mqtt_username: "thor"
  mqtt_password: "change_me"
  topic_prefix: "nano"

mqtt:
  broker_host: "mosquitto"
  broker_port: 8883
  tls_enabled: true
  ca_cert_path: "/etc/thor/certs/ca.crt"
  client_cert_path: "/etc/thor/certs/thor.crt"
  client_key_path: "/etc/thor/certs/thor.key"

logging:
  level: "INFO"
  format: "json"
```

## 事件格式

詳細的事件格式說明見 `backend-contract/event_spec.md`。

### 必填欄位

- `ts_unix_ms`：Unix 時間戳（毫秒）
- `trace_id`：追蹤 ID
- `device_id`：裝置 ID
- `session_id`：會話 ID
- `event_type`：事件類型
- `severity`：嚴重程度
- `model_version`：模型版本
- `policy_version`：策略版本
- `fw_version`：韌體版本
- `hw_profile`：硬體型號

### 可選欄位

根據事件類型不同，可能包含：
- `command_type`：指令類型
- `result_type`：結果類型
- `error_message`：錯誤訊息
- 其他事件特定欄位
