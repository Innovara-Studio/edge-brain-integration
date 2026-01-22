# 系統架構技術文檔

## 目錄

1. [系統概述](#系統概述)
2. [架構設計](#架構設計)
3. [通訊協定](#通訊協定)
4. [資料流程](#資料流程)
5. [安全機制](#安全機制)
6. [部署架構](#部署架構)
7. [擴展性設計](#擴展性設計)

## 系統概述

### 系統目標

Edge-Brain Integration 是一個邊緣計算系統，由兩個主要節點組成：

- **nano（前端節點）**：負責感測資料擷取、前處理、可靠傳輸、接收並執行指令、安全保護
- **thor（大腦節點）**：負責接收資料、推論/融合/決策、下發指令、事件/稽核輸出

### 核心特性

- **雙向即時通訊**：使用 gRPC 雙向串流實現即時資料傳輸與指令下發
- **安全傳輸**：mTLS 加密、MQTT TLS、安全閘門驗證
- **可靠傳輸**：斷線保護、事件 spool、自動重連
- **可擴展性**：模組化設計，易於擴展新功能

## 架構設計

### 整體架構圖

```
┌─────────────────────────────────────────────────────────────┐
│                        nano 節點                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ Capture  │→ │Preprocess│→ │ Streamer │→ │gRPC Client│    │
│  │  Source  │  │ Encoder  │  │          │  │          │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
│       │              │             │              │          │
│       └──────────────┴─────────────┴──────────────┘          │
│                          │                                    │
│                    ┌─────▼─────┐                             │
│                    │ SafetyGate│                             │
│                    │  Spooler  │                             │
│                    └─────┬─────┘                             │
└──────────────────────────┼──────────────────────────────────┘
                            │ gRPC (mTLS)
                            │ Port 50051
┌───────────────────────────▼──────────────────────────────────┐
│                        thor 節點                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │Edge Gateway  │→ │  Brain Core │→ │Event Exporter│       │
│  │ (gRPC Server)│  │  (Policy)   │  │  (MQTT)      │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
│         │                 │                    │              │
│         └─────────────────┴────────────────────┘              │
│                          │                                    │
│                    ┌─────▼─────┐                             │
│                    │ Registry  │                             │
│                    │  (JSON)   │                             │
│                    └───────────┘                             │
└─────────────────────────────────────────────────────────────┘
                            │ MQTT TLS
                            │ Port 8883
┌───────────────────────────▼──────────────────────────────────┐
│                     後端系統                                   │
│              (MQTT Broker / Database)                        │
└─────────────────────────────────────────────────────────────┘
```

### nano 節點架構

#### 核心模組

1. **Capture Source** (`nano/src/capture/`)
   - 職責：從感測器（攝影機、感測器等）擷取資料
   - 目前實現：`DummySource`（測試用假資料）
   - 擴展：可替換為真實感測器驅動

2. **Preprocess Encoder** (`nano/src/preprocess/`)
   - 職責：資料編碼與前處理
   - 目前實現：`BasicEncoder`（支援 raw、jpeg）
   - 擴展：可加入壓縮、格式轉換等

3. **Streamer** (`nano/src/streamer.py`)
   - 職責：管理雙向串流、發送 frame、接收 command
   - 關鍵功能：
     - 持續發送感測器幀
     - 接收並處理 brain command
     - 回傳執行結果

4. **GRPC Client** (`nano/src/grpc_client.py`)
   - 職責：gRPC 連線管理、註冊、心跳
   - 關鍵功能：
     - 建立 mTLS 連線
     - 裝置註冊
     - 定期心跳（預設 5 秒）
     - 連線狀態監控

5. **Safety Gate** (`nano/src/safety_gate.py`)
   - 職責：指令安全驗證
   - 檢查項目：
     - TTL 過期檢查
     - 指令類型白名單
     - 參數範圍驗證
     - 安全模式檢查

6. **Spooler** (`nano/src/spooler.py`)
   - 職責：離線事件儲存
   - 功能：
     - 斷線時事件落地
     - 連線恢復後補送

7. **State Collector** (`nano/src/state.py`)
   - 職責：收集裝置狀態
   - 收集項目：
     - CPU 使用率
     - 記憶體使用率
     - 溫度
     - 網路狀態

### thor 節點架構

#### 核心服務

1. **Edge Gateway** (`thor/edge-gateway/`)
   - 職責：gRPC server、裝置管理、資料路由
   - 關鍵組件：
     - `server.py`：gRPC 服務實現
     - `registry.py`：裝置註冊表（記憶體 + JSON 持久化）
     - `auth.py`：mTLS 驗證
     - `command_queue.py`：命令佇列管理（按裝置 ID）

2. **Brain Core** (`thor/brain-core/`)
   - 職責：決策引擎、指令產生
   - 目前實現：規則式策略（`RuleBasedPolicy`）
   - 策略邏輯：
     - 每收到 N 個 frame（預設 30）產生一個指令
     - 可透過配置調整頻率與指令內容
   - 擴展：可替換為 ML 模型推理

3. **Event Exporter** (`thor/event-exporter/`)
   - 職責：事件匯出到 MQTT
   - 事件類型：
     - register：裝置註冊
     - heartbeat：心跳
     - frame_received：收到幀
     - command_sent：下發指令
     - command_ack：指令確認
     - error：錯誤事件

## 通訊協定

### gRPC 通訊（nano ↔ thor）

#### 服務定義

```protobuf
service EdgeBridge {
  // 雙向串流（主要資料通道）
  rpc Stream(stream ClientMsg) returns (stream ServerMsg);
  
  // 註冊（unary）
  rpc Register(DeviceState) returns (BrainResult);
  
  // 心跳（unary）
  rpc Heartbeat(DeviceState) returns (BrainResult);
}
```

#### 訊息類型

**ClientMsg（nano → thor）**：
- `SensorFrame`：感測器幀
- `DeviceState`：裝置狀態
- `BrainResult`：指令執行結果

**ServerMsg（thor → nano）**：
- `BrainCommand`：大腦指令
- `BrainResult`：結果（目前未使用）

#### 連線流程

1. nano 啟動 → 建立 mTLS 連線
2. 呼叫 `Register()` → 註冊裝置
3. 啟動 `Stream()` → 建立雙向串流
4. 定期呼叫 `Heartbeat()` → 維持連線

### MQTT 通訊（thor → 後端）

#### 連線設定

- **協議**：MQTT over TLS
- **端口**：8883
- **認證**：帳密 + TLS
- **QoS**：1（至少一次傳遞）

#### Topic 格式

- 事件：`nano/<device_id>/event`
- 狀態：`nano/<device_id>/state`（可選）

#### 事件格式

所有事件為 JSON，包含以下必填欄位：
- `ts_unix_ms`：時間戳
- `trace_id`：追蹤 ID
- `device_id`：裝置 ID
- `event_type`：事件類型
- `severity`：嚴重程度
- 其他欄位見 `backend-contract/event_spec.md`

## 資料流程

### 感測器資料流程

```
Capture Source → Preprocess → Streamer → gRPC Stream → Edge Gateway → Brain Core
                                                                         ↓
                                                                    Policy Engine
                                                                         ↓
                                                                    Command Queue
                                                                         ↓
                                                                    Edge Gateway
                                                                         ↓
                                                                    gRPC Stream
                                                                         ↓
                                                                    nano Streamer
                                                                         ↓
                                                                    Safety Gate
                                                                         ↓
                                                                    Execute Command
                                                                         ↓
                                                                    Return Result
```

### 事件流程

```
nano/thor 各模組 → Event Queue → Event Exporter → MQTT Broker → 後端系統
```

### 註冊與心跳流程

```
nano 啟動
    ↓
建立 gRPC 連線（mTLS）
    ↓
呼叫 Register(DeviceState)
    ↓
thor 記錄到 Registry
    ↓
返回 BrainResult(ack)
    ↓
啟動心跳線程（每 5 秒）
    ↓
定期呼叫 Heartbeat(DeviceState)
    ↓
thor 更新 last_seen_ts
```

## 安全機制

### mTLS（Mutual TLS）

#### 憑證結構

```
CA Certificate (ca.crt)
    ├── thor Server Certificate (thor.crt + thor.key)
    └── nano Client Certificate (nano.crt + nano.key)
```

#### 驗證流程

1. nano 連線時提供 client cert
2. thor 驗證 client cert 是否由 CA 簽發
3. thor 提供 server cert
4. nano 驗證 server cert 是否由 CA 簽發
5. 雙方驗證通過後建立加密連線

### 安全閘門（Safety Gate）

#### 檢查項目

1. **TTL 檢查**：
   - 指令必須包含 `ttl_ms`
   - 檢查指令是否過期（age > ttl_ms）

2. **指令類型白名單**：
   - 允許：`set_mode`, `actuate`, `update_param`, `emergency_stop`
   - 其他類型一律拒絕

3. **參數範圍檢查**：
   - 例如：`actuate` 指令的 `power` 參數必須在 0-100 範圍內

4. **安全模式檢查**：
   - 斷線時進入安全模式
   - 安全模式下僅允許 `emergency_stop` 指令

### MQTT TLS

- 使用 TLS 加密傳輸
- 帳密認證（可擴展為 client cert）
- 憑證驗證（驗證 broker 憑證）

## 部署架構

### nano 節點部署

#### 單機部署

```
nano 裝置
├── Python 3.8+
├── nano-agent (systemd service)
├── 憑證 (/etc/nano/certs/)
└── 配置 (/etc/nano-agent/nano.yaml)
```

#### 系統需求

- CPU：ARM Cortex-A57 或以上（Jetson Nano 等級）
- RAM：至少 2GB
- 儲存：至少 8GB
- 網路：穩定的網路連線到 thor

### thor 節點部署

#### Docker Compose 部署

```
thor 伺服器
├── Docker & Docker Compose
├── mosquitto (MQTT Broker)
├── edge-gateway (gRPC Server)
├── brain-core (決策引擎)
└── event-exporter (事件匯出)
```

#### 系統需求

- CPU：4 核心或以上
- RAM：至少 8GB
- 儲存：至少 20GB
- 網路：穩定的網路連線

### 網路架構

```
nano (LAN) ──[Internet/VPN]──> thor (LAN)
                                    │
                                    └──> MQTT Broker ──> 後端系統
```

#### 防火牆規則

**nano 端**：
- 出站：允許連線到 thor:50051 (gRPC)、thor:8883 (MQTT)

**thor 端**：
- 入站：允許來自 nano 的連線到 50051 (gRPC)、8883 (MQTT)
- 出站：允許連線到 MQTT broker

## 擴展性設計

### 水平擴展

#### nano 節點

- 每個 nano 節點獨立運作
- 可同時支援多個 nano 連線到同一個 thor
- thor 透過 `device_id` 區分不同 nano

#### thor 節點

- **Edge Gateway**：可部署多個實例，使用負載均衡器
- **Brain Core**：可部署多個實例，使用消息佇列分發
- **Event Exporter**：可部署多個實例，MQTT 自動負載均衡

### 垂直擴展

#### 效能優化

1. **串流優化**：
   - 調整 frame rate
   - 資料壓縮
   - 批次處理

2. **決策優化**：
   - 模型量化
   - 批次推理
   - 快取機制

3. **儲存優化**：
   - 事件歸檔
   - 資料清理策略
   - 索引優化

### 模組化設計

#### 可替換組件

1. **Capture Source**：可替換為不同感測器
2. **Preprocess Encoder**：可替換為不同編碼器
3. **Policy Engine**：可替換為 ML 模型
4. **Event Exporter**：可替換為不同匯出目標

#### 擴展點

- 新增感測器模態（depth、IMU 等）
- 新增指令類型
- 新增事件類型
- 新增安全檢查規則

## 效能指標

### 延遲

- **註冊延遲**：< 100ms
- **心跳延遲**：< 50ms
- **Frame 傳輸延遲**：< 200ms（取決於網路）
- **指令下發延遲**：< 100ms
- **指令執行延遲**：< 50ms（不含實際執行時間）

### 吞吐量

- **Frame 速率**：最高 30 FPS（可配置）
- **並發連線**：每個 thor 可支援 100+ nano
- **事件速率**：最高 1000 events/sec

### 可靠性

- **連線恢復**：自動重連，最多 3 次失敗後進入安全模式
- **事件可靠性**：QoS 1，至少一次傳遞
- **資料持久化**：斷線時事件落地到 spool

## 監控與可觀測性

### 日誌

- **nano**：systemd journal（`journalctl -u nano-agent`）
- **thor**：Docker logs（`docker compose logs`）

### 指標（未來擴展）

- 連線數
- Frame 速率
- 指令執行率
- 錯誤率
- 延遲分佈

### 追蹤

- 使用 `trace_id` 追蹤指令生命週期
- 使用 `session_id` 追蹤會話

## 故障處理

### 常見問題

1. **連線失敗**：檢查網路、防火牆、憑證
2. **註冊失敗**：檢查憑證、thor 服務狀態
3. **串流中斷**：自動重連機制
4. **指令未執行**：檢查安全閘門日誌

詳細故障排除見 `docs/TROUBLESHOOTING.md`
