# 新人快速上手指南

## 目錄

1. [環境準備](#環境準備)
2. [專案結構說明](#專案結構說明)
3. [第一次啟動](#第一次啟動)
4. [驗證系統運作](#驗證系統運作)
5. [開發環境設置](#開發環境設置)
6. [常見操作](#常見操作)
7. [下一步學習](#下一步學習)

## 環境準備

### 系統需求

#### nano 節點（邊緣裝置）

- **作業系統**：Linux（Ubuntu 18.04+、Raspberry Pi OS、Jetson Nano）
- **Python**：3.8 或以上
- **硬體**：
  - CPU：ARM Cortex-A57 或以上
  - RAM：至少 2GB
  - 儲存：至少 8GB
  - 網路：穩定的網路連線

#### thor 節點（伺服器）

- **作業系統**：Linux（Ubuntu 20.04+ 推薦）或 macOS、Windows（使用 Docker）
- **Docker**：20.10 或以上
- **Docker Compose**：1.29 或以上
- **硬體**：
  - CPU：4 核心或以上
  - RAM：至少 8GB
  - 儲存：至少 20GB
  - 網路：穩定的網路連線

### 必要軟體安裝

#### 在 thor 節點安裝 Docker

**Ubuntu/Debian**：
```bash
# 更新套件列表
sudo apt update

# 安裝必要套件
sudo apt install -y apt-transport-https ca-certificates curl gnupg lsb-release

# 添加 Docker 官方 GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# 添加 Docker repository
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安裝 Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 驗證安裝
docker --version
docker compose version
```

**macOS**：
```bash
# 使用 Homebrew
brew install docker docker-compose

# 或下載 Docker Desktop
# https://www.docker.com/products/docker-desktop
```

**Windows**：
- 下載並安裝 Docker Desktop
- https://www.docker.com/products/docker-desktop

#### 在 nano 節點安裝 Python

**Ubuntu/Debian**：
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

**Raspberry Pi**：
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

**Jetson Nano**：
```bash
# Jetson Nano 通常已預裝 Python 3
python3 --version
```

### 安裝 Git（如未安裝）

```bash
# Ubuntu/Debian
sudo apt install -y git

# macOS
brew install git

# Windows
# 下載 Git for Windows
# https://git-scm.com/download/win
```

## 專案結構說明

### 整體結構

```
edge-brain-integration/
├── proto/                    # Protobuf 定義檔
│   └── edge.proto
├── nano/                     # nano 節點程式碼
│   ├── src/                  # 主要程式碼
│   │   ├── main.py          # 入口點
│   │   ├── agent.py         # 主代理程式
│   │   ├── config.py        # 配置載入
│   │   ├── grpc_client.py   # gRPC 客戶端
│   │   ├── streamer.py      # 串流處理
│   │   ├── state.py          # 狀態收集
│   │   ├── safety_gate.py   # 安全閘門
│   │   ├── spooler.py       # 事件儲存
│   │   ├── capture/         # 感測器擷取
│   │   └── preprocess/      # 資料前處理
│   ├── configs/             # 配置檔
│   │   └── nano.yaml
│   ├── systemd/             # systemd 服務檔
│   ├── tests/               # 測試檔
│   └── requirements.txt     # Python 依賴
├── thor/                     # thor 節點程式碼
│   ├── edge-gateway/        # gRPC 伺服器
│   ├── brain-core/          # 決策引擎
│   ├── event-exporter/      # 事件匯出
│   ├── configs/             # 配置檔
│   ├── docker/              # Docker 配置
│   │   ├── docker-compose.yml
│   │   └── mosquitto/       # MQTT broker 配置
│   └── requirements.txt     # Python 依賴
├── backend-contract/         # 後端契約
│   ├── event_spec.md        # 事件規格
│   └── db_schema.sql        # 資料庫 schema
├── scripts/                 # 腳本
│   └── e2e_run.sh          # E2E 測試腳本
├── docs/                    # 文檔
├── Makefile                # 構建指令
├── README.md               # 主要文檔
└── QUICKSTART.md           # 快速啟動指南
```

### 關鍵檔案說明

#### 配置檔

- **`nano/configs/nano.yaml`**：nano 節點配置
  - 裝置 ID、硬體型號
  - thor 主機地址
  - 憑證路徑
  - 運行參數

- **`thor/configs/thor.yaml`**：thor 節點配置
  - gRPC 端口
  - 策略參數
  - MQTT 設定

#### 程式入口

- **`nano/src/main.py`**：nano 節點主程式
- **`thor/edge-gateway/main.py`**：edge-gateway 服務
- **`thor/brain-core/main.py`**：brain-core 服務
- **`thor/event-exporter/main.py`**：event-exporter 服務

## 第一次啟動

### 步驟 1：克隆專案

```bash
git clone <repository-url>
cd edge-brain-integration
```

### 步驟 2：生成開發用憑證

**在 thor 節點執行**：

```bash
# 確保有 OpenSSL
which openssl

# 執行憑證生成腳本
bash thor/certs/gen_dev_certs.sh
```

**預期輸出**：
```
Generating development certificates...
Certificate Authority created
thor server certificate created
nano client certificate created
mosquitto certificate created
Certificates generated successfully!
```

**如果腳本無法執行（Windows）**：

```bash
# 使用 Git Bash 或 WSL
# 或手動執行 openssl 命令（見下方）
```

**手動生成憑證（如腳本無法執行）**：

```bash
cd thor/certs/dev-ca

# 生成 CA
openssl genrsa -out ca.key 4096
openssl req -new -x509 -days 3650 -key ca.key -out ca.crt \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=Dev-CA"

# 生成 thor 憑證
openssl genrsa -out thor.key 4096
openssl req -new -key thor.key -out thor.csr \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=thor"
openssl x509 -req -days 365 -in thor.csr -CA ca.crt \
    -CAkey ca.key -CAcreateserial -out thor.crt

# 生成 nano 憑證
openssl genrsa -out nano.key 4096
openssl req -new -key nano.key -out nano.csr \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=nano-001"
openssl x509 -req -days 365 -in nano.csr -CA ca.crt \
    -CAkey ca.key -CAcreateserial -out nano.crt

# 生成 mosquitto 憑證
openssl genrsa -out mosquitto.key 4096
openssl req -new -key mosquitto.key -out mosquitto.csr \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=mosquitto"
openssl x509 -req -days 365 -in mosquitto.csr -CA ca.crt \
    -CAkey ca.key -CAcreateserial -out mosquitto.crt

# 複製憑證到正確位置
cp ca.crt ../docker/mosquitto/certs/
cp thor.crt ../docker/mosquitto/certs/
cp thor.key ../docker/mosquitto/certs/
cp mosquitto.crt ../docker/mosquitto/certs/
cp mosquitto.key ../docker/mosquitto/certs/
cp ca.crt ../../nano/certs/
cp nano.crt ../../nano/certs/
cp nano.key ../../nano/certs/
```

### 步驟 3：配置 nano 節點

編輯 `nano/configs/nano.yaml`：

```yaml
node:
  device_id: "nano-001"  # 可改為其他 ID
  hw_profile: "unknown"     # 可填寫實際硬體型號

network:
  thor_host: "192.168.1.100"  # ⚠️ 改為實際的 thor IP 地址
  grpc_port: 50051
  mqtt_host: "192.168.1.100"  # ⚠️ 改為實際的 thor IP 地址
  mqtt_tls_port: 8883

security:
  grpc_mtls_enabled: true
  ca_cert_path: "nano/certs/ca.crt"        # 開發環境使用相對路徑
  client_cert_path: "nano/certs/nano.crt"
  client_key_path: "nano/certs/nano.key"
```

**重要**：將 `thor_host` 和 `mqtt_host` 改為實際的 thor 節點 IP 地址。

### 步驟 4：配置 thor 節點（可選）

編輯 `thor/configs/thor.yaml`（通常不需要修改）：

```yaml
brain_core:
  command_interval_frames: 30  # 每 30 個 frame 下發一次指令
  default_ttl_ms: 3000         # 指令 TTL 3 秒
```

### 步驟 5：安裝 Python 依賴

**在 nano 節點**：

```bash
cd edge-brain-integration

# 創建虛擬環境（推薦）
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r nano/requirements.txt
```

**在 thor 節點**（如果需要本地開發）：

```bash
cd edge-brain-integration

# 創建虛擬環境
python3 -m venv venv
source venv/bin/activate

# 安裝依賴
pip install -r thor/requirements.txt
```

### 步驟 6：編譯 Protobuf

**在 nano 和 thor 節點都需要執行**：

```bash
# 使用 Make
make proto

# 或手動執行
python -m grpc_tools.protoc -I proto --python_out=. --grpc_python_out=. proto/edge.proto
```

**驗證編譯成功**：

```bash
# 應該會生成以下檔案
ls proto/edge_pb2.py
ls proto/edge_pb2_grpc.py
```

### 步驟 7：啟動 thor 服務

**在 thor 節點執行**：

```bash
cd thor/docker

# 啟動所有服務
docker compose up -d

# 查看服務狀態
docker compose ps

# 查看日誌
docker compose logs -f
```

**預期輸出**：
```
[+] Running 4/4
 ✔ Container thor-mosquitto      Started
 ✔ Container thor-edge-gateway   Started
 ✔ Container thor-brain-core     Started
 ✔ Container thor-event-exporter  Started
```

**檢查服務是否正常**：

```bash
# 檢查端口
netstat -tuln | grep -E '50051|8883'

# 或使用 ss
ss -tuln | grep -E '50051|8883'
```

### 步驟 8：啟動 nano agent

**在 nano 節點執行**：

```bash
cd edge-brain-integration

# 確保在虛擬環境中
source venv/bin/activate  # Windows: venv\Scripts\activate

# 啟動 nano agent
python -m nano.src.main --config nano/configs/nano.yaml
```

**預期輸出**：
```
Starting nano agent (device_id: nano-001)
Device registered: nano-001 (session: xxxxx)
Successfully registered with thor (session: xxxxx)
Heartbeat started
Streaming started
```

## 驗證系統運作

### 檢查 1：nano 註冊成功

**在 thor 節點查看日誌**：

```bash
cd thor/docker
docker compose logs edge-gateway | grep "Device registered"
```

**預期輸出**：
```
Device registered: nano-001 (session: xxxxx)
```

### 檢查 2：心跳正常

**在 nano 節點**：應該看到定期的心跳訊息（每 5 秒）

**在 thor 節點**：

```bash
docker compose logs edge-gateway | grep "Heartbeat"
```

### 檢查 3：Frame 串流

**在 thor 節點**：

```bash
docker compose logs edge-gateway | grep "Received.*frames"
```

**預期輸出**（每 10 個 frame 一次）：
```
Received 10 frames from nano-001
Received 20 frames from nano-001
...
```

### 檢查 4：指令下發

**在 thor 節點**：

```bash
docker compose logs brain-core | grep "Generated command"
```

**預期輸出**（每 30 個 frame 一次）：
```
Policy: Generated command for nano-001 (frame 30, trace_id: xxxxx)
```

**在 nano 節點**：應該看到指令執行訊息

### 檢查 5：MQTT 事件

**訂閱 MQTT topic**（需要安裝 mosquitto-clients）：

```bash
# 安裝 mosquitto-clients
sudo apt install -y mosquitto-clients

# 訂閱事件
mosquitto_sub -h localhost -p 8883 \
    -t "nano/+/event" \
    --cafile thor/certs/dev-ca/ca.crt \
    -u thor -P change_me
```

**預期輸出**（JSON 格式的事件）：
```json
{
  "ts_unix_ms": 1704067200000,
  "trace_id": "xxxxx",
  "device_id": "nano-001",
  "event_type": "register",
  ...
}
```

## 開發環境設置

### IDE 設置

#### VS Code

1. **安裝擴展**：
   - Python
   - Pylance
   - YAML
   - Docker

2. **設置 Python 解釋器**：
   - 按 `Ctrl+Shift+P`（Mac: `Cmd+Shift+P`）
   - 選擇 "Python: Select Interpreter"
   - 選擇虛擬環境的 Python

3. **設置工作區**：
   - 打開專案根目錄
   - VS Code 會自動識別 Python 專案

#### PyCharm

1. **打開專案**：File → Open → 選擇專案目錄
2. **設置 Python 解釋器**：File → Settings → Project → Python Interpreter
3. **選擇虛擬環境**：選擇 `venv/bin/python`

### 除錯設置

#### VS Code launch.json

創建 `.vscode/launch.json`：

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: nano agent",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/nano/src/main.py",
      "args": ["--config", "nano/configs/nano.yaml"],
      "console": "integratedTerminal",
      "justMyCode": true
    },
    {
      "name": "Python: edge-gateway",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/thor/edge-gateway/main.py",
      "console": "integratedTerminal",
      "justMyCode": true,
      "env": {
        "CONFIG_PATH": "thor/configs/thor.yaml"
      }
    }
  ]
}
```

### 程式碼格式化

#### 安裝 Black

```bash
pip install black
```

#### 格式化程式碼

```bash
# 格式化 nano 程式碼
black nano/src/

# 格式化 thor 程式碼
black thor/
```

### 程式碼檢查

#### 安裝 pylint

```bash
pip install pylint
```

#### 執行檢查

```bash
# 檢查 nano 程式碼
pylint nano/src/

# 檢查 thor 程式碼
pylint thor/
```

## 常見操作

### 查看日誌

#### nano 節點（systemd）

```bash
# 查看即時日誌
journalctl -u nano-agent -f

# 查看最近 100 行
journalctl -u nano-agent -n 100

# 查看今天的日誌
journalctl -u nano-agent --since today
```

#### thor 節點（Docker）

```bash
cd thor/docker

# 查看所有服務日誌
docker compose logs -f

# 查看特定服務日誌
docker compose logs -f edge-gateway
docker compose logs -f brain-core
docker compose logs -f event-exporter

# 查看最近 100 行
docker compose logs --tail=100 edge-gateway
```

### 重啟服務

#### nano 節點

```bash
# 如果使用 systemd
sudo systemctl restart nano-agent

# 如果手動執行
# 按 Ctrl+C 停止，然後重新執行啟動命令
```

#### thor 節點

```bash
cd thor/docker

# 重啟所有服務
docker compose restart

# 重啟特定服務
docker compose restart edge-gateway
```

### 停止服務

#### nano 節點

```bash
# systemd
sudo systemctl stop nano-agent

# 手動執行：按 Ctrl+C
```

#### thor 節點

```bash
cd thor/docker

# 停止所有服務
docker compose down

# 停止並刪除 volumes
docker compose down -v
```

### 更新配置

#### nano 節點

1. 編輯 `nano/configs/nano.yaml`
2. 重啟服務：
   ```bash
   sudo systemctl restart nano-agent
   ```

#### thor 節點

1. 編輯 `thor/configs/thor.yaml`
2. 重啟服務：
   ```bash
   cd thor/docker
   docker compose restart
   ```

### 查看裝置狀態

#### 查看註冊的裝置

```bash
# 查看 registry JSON 檔案
cat /var/lib/thor-agent/registry.json

# 或在 Docker 容器中
docker compose exec edge-gateway cat /var/lib/thor-agent/registry.json
```

### 測試連線

#### 測試 gRPC 連線

```bash
# 使用 grpcurl（需要安裝）
grpcurl -insecure localhost:50051 list

# 或使用 Python 腳本
python -c "
import grpc
import edge_pb2_grpc
channel = grpc.insecure_channel('localhost:50051')
stub = edge_pb2_grpc.EdgeBridgeStub(channel)
print('Connected!')
"
```

#### 測試 MQTT 連線

```bash
# 訂閱測試
mosquitto_sub -h localhost -p 8883 \
    -t "nano/+/event" \
    --cafile thor/certs/dev-ca/ca.crt \
    -u thor -P change_me

# 發布測試
mosquitto_pub -h localhost -p 8883 \
    -t "nano/test/event" \
    -m '{"test": "message"}' \
    --cafile thor/certs/dev-ca/ca.crt \
    -u thor -P change_me
```

## 下一步學習

### 理解程式碼流程

1. **從 nano 啟動開始**：
   - 閱讀 `nano/src/main.py`
   - 理解 `agent.py` 如何協調各模組
   - 追蹤註冊流程

2. **理解串流機制**：
   - 閱讀 `nano/src/streamer.py`
   - 理解雙向串流如何工作
   - 追蹤 frame 如何從 capture 到 thor

3. **理解決策流程**：
   - 閱讀 `thor/brain-core/policy.py`
   - 理解規則式策略如何產生指令
   - 追蹤指令如何從 brain-core 到 nano

### 實驗與修改

1. **修改策略**：
   - 編輯 `thor/brain-core/policy.py`
   - 改變指令產生頻率
   - 添加新的指令類型

2. **添加新的感測器**：
   - 在 `nano/src/capture/` 添加新的 source
   - 修改 `streamer.py` 使用新的 source

3. **添加新的安全檢查**：
   - 編輯 `nano/src/safety_gate.py`
   - 添加新的驗證規則

### 閱讀進階文檔

1. **架構文檔**：`docs/ARCHITECTURE.md`
2. **API 文檔**：`docs/API.md`（如已建立）
3. **故障排除**：`docs/TROUBLESHOOTING.md`
4. **後端契約**：`backend-contract/event_spec.md`

### 參與開發

1. **執行測試**：
   ```bash
   make test-nano
   make test-thor
   make test-e2e
   ```

2. **提交問題**：如發現 bug 或需要新功能

3. **貢獻程式碼**：提交 Pull Request

## 常見問題

### Q: nano 無法連線到 thor

**檢查項目**：
1. thor 服務是否啟動：`docker compose ps`
2. 網路是否通暢：`ping <thor_ip>`
3. 防火牆是否阻擋：檢查端口 50051
4. 憑證是否正確：檢查憑證檔案是否存在

### Q: 編譯 Protobuf 失敗

**解決方法**：
1. 確保已安裝 `grpcio-tools`：`pip install grpcio-tools`
2. 檢查 Python 版本：需要 3.8+
3. 檢查 proto 檔案語法

### Q: Docker 服務無法啟動

**檢查項目**：
1. Docker 是否運行：`docker ps`
2. 端口是否被占用：`netstat -tuln | grep -E '50051|8883'`
3. 查看錯誤日誌：`docker compose logs`

### Q: 憑證生成失敗

**解決方法**：
1. 確保已安裝 OpenSSL
2. 檢查腳本權限：`chmod +x thor/certs/gen_dev_certs.sh`
3. 手動執行 openssl 命令（見上方）

## 取得幫助

- **查看日誌**：通常日誌會顯示錯誤原因
- **閱讀文檔**：`README.md`、`docs/` 目錄
- **檢查 Issue**：查看是否有類似問題
- **聯繫團隊**：向團隊成員尋求幫助
