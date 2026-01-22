# 事件規格說明

## 概述

本文檔定義了從 thor 匯出到後端的事件資料格式。所有事件透過 MQTT 發布，格式為 JSON。

## MQTT Topic 格式

- 事件：`nano/<device_id>/event`
- 狀態：`nano/<device_id>/state`（可選）

## 事件欄位

### 必填欄位

所有事件都必須包含以下欄位：

| 欄位名稱 | 類型 | 說明 |
|---------|------|------|
| `ts_unix_ms` | integer | Unix 時間戳（毫秒） |
| `trace_id` | string | 追蹤 ID（用於關聯相關事件） |
| `device_id` | string | 裝置 ID（例如 "nano-001"） |
| `session_id` | string | 會話 ID |
| `event_type` | string | 事件類型（見下方） |
| `severity` | string | 嚴重程度（"info", "warn", "error"） |
| `model_version` | string | 模型版本（目前為 "none"） |
| `policy_version` | string | 策略版本（例如 "rule-v1"） |
| `fw_version` | string | 韌體版本 |
| `hw_profile` | string | 硬體型號 |

### 事件類型

| 事件類型 | 說明 | 額外欄位 |
|---------|------|---------|
| `register` | 裝置註冊 | - |
| `heartbeat` | 心跳 | - |
| `frame_received` | 收到感測器幀 | - |
| `command_sent` | 下發指令 | `command_type` |
| `command_ack` | 指令確認 | `result_type` |
| `error` | 錯誤事件 | `error_message` |

## 事件範例

### register 事件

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

### command_sent 事件

```json
{
  "ts_unix_ms": 1704067201000,
  "trace_id": "660e8400-e29b-41d4-a716-446655440001",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "command_sent",
  "severity": "info",
  "model_version": "none",
  "policy_version": "rule-v1",
  "fw_version": "0.1.0",
  "hw_profile": "jetson-nano",
  "command_type": "set_mode"
}
```

### command_ack 事件

```json
{
  "ts_unix_ms": 1704067201500,
  "trace_id": "660e8400-e29b-41d4-a716-446655440001",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "command_ack",
  "severity": "info",
  "model_version": "none",
  "policy_version": "rule-v1",
  "fw_version": "0.1.0",
  "hw_profile": "jetson-nano",
  "result_type": "ack"
}
```

### error 事件

```json
{
  "ts_unix_ms": 1704067202000,
  "trace_id": "770e8400-e29b-41d4-a716-446655440002",
  "device_id": "nano-001",
  "session_id": "session-123",
  "event_type": "error",
  "severity": "error",
  "model_version": "none",
  "policy_version": "rule-v1",
  "fw_version": "0.1.0",
  "hw_profile": "jetson-nano",
  "error_message": "Connection timeout"
}
```

## 資料關聯

使用 `trace_id` 可以關聯相關事件：

- `command_sent` 和 `command_ack` 使用相同的 `trace_id`
- 同一會話的所有事件共享 `session_id`
- 同一裝置的所有事件共享 `device_id`

## 後端處理建議

1. **去重**：使用 `trace_id` 避免重複處理
2. **時序**：使用 `ts_unix_ms` 排序事件
3. **分區**：按 `device_id` 或時間分區儲存
4. **索引**：在 `trace_id`、`device_id`、`event_type` 上建立索引
