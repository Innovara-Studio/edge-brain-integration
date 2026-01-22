# Edge-Brain Integration

邊緣計算系統：nano（前端節點）與 thor（大腦節點）的整合平台。

## 系統架構

- **nano**（前端節點）：感測資料擷取、前處理、可靠傳輸、接收並執行 thor 指令、安全保護（Fail-safe）
- **thor**（大腦節點）：接收資料、推論/融合/決策、下發指令、事件/稽核輸出到後端（MQTT 事件匯出）

## 通訊協定

- **nano ↔ thor**：gRPC（雙向串流），使用 mTLS
- **狀態/事件**：MQTT over TLS（端口 8883）
- **gRPC 端口**：50051/tcp

## 專案結構

```
edge-brain-integration/
  proto/              # Protobuf 定義
  nano/               # nano 端 agent
    src/
    configs/
    systemd/
    tests/
  thor/               # thor 端服務
    edge-gateway/     # gRPC server
    brain-core/       # 決策引擎
    event-exporter/   # MQTT 事件匯出
    configs/
    docker/
  backend-contract/   # 後端資料契約
```

## 本機開發

### 前置需求

- Python 3.8+
- Docker & Docker Compose
- Make（或使用 `just`）

### 快速開始

1. **生成開發用憑證**（首次執行）：
   ```bash
   make certs
   ```

2. **啟動 thor 服務**：
   ```bash
   cd thor/docker
   docker compose up -d
   ```

3. **啟動 nano agent**：
   ```bash
   # 編輯 nano/configs/nano.yaml，設定 THOR_HOST
   python -m nano.src.main --config nano/configs/nano.yaml
   ```

4. **執行 E2E 測試**：
   ```bash
   make test-e2e
   ```

### 常用指令

```bash
make help          # 顯示所有可用指令
make proto         # 編譯 Protobuf
make certs         # 生成開發用憑證
make test-nano     # 執行 nano 端測試
make test-thor     # 執行 thor 端測試
make test-e2e      # 執行端到端測試
make clean         # 清理編譯產物
```

## 部署

### nano 端部署

1. **安裝依賴**：
   ```bash
   pip install -r nano/requirements.txt
   ```

2. **配置憑證**：
   - 將 CA、client cert、client key 放置到 `/etc/nano/certs/`
   - 設定權限：`chmod 600 /etc/nano/certs/*.key`

3. **配置設定檔**：
   - 編輯 `nano/configs/nano.yaml`，設定 `THOR_HOST` 等參數

4. **安裝 systemd 服務**：
   ```bash
   sudo cp nano/systemd/nano-agent.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now nano-agent
   ```

### thor 端部署

1. **配置憑證與 MQTT**：
   - 編輯 `thor/docker/mosquitto/mosquitto.conf`
   - 配置 `thor/docker/mosquitto/passwd`（MQTT 帳密）

2. **啟動服務**：
   ```bash
   cd thor/docker
   docker compose up -d
   ```

3. **查看日誌**：
   ```bash
   docker compose logs -f
   ```

## 文檔

詳細文檔請參考 `docs/` 目錄：

- **[新人上手指南](docs/GETTING_STARTED.md)** - 完整的環境設置與第一次啟動步驟
- **[系統架構](docs/ARCHITECTURE.md)** - 詳細的架構設計與技術說明
- **[API 文檔](docs/API.md)** - gRPC 與 MQTT API 完整說明
- **[開發指南](docs/DEVELOPMENT.md)** - 開發環境設置與程式碼規範
- **[故障排除](docs/TROUBLESHOOTING.md)** - 常見問題與解決方案

## 測試

### 單元測試

```bash
# nano 端
cd nano && python -m pytest tests/

# thor 端
cd thor/edge-gateway && python -m pytest tests/
```

### 端到端測試

```bash
make test-e2e
```

測試項目：
- A：register/heartbeat 成功
- B：stream frame 可達、command 可回
- C：斷線 safe mode + spool 補送

## 設定檔說明

### nano/configs/nano.yaml

- `node.device_id`：裝置 ID（例如 `nano-001`）
- `network.thor_host`：thor 節點的 IP 或主機名
- `security.grpc_mtls_enabled`：是否啟用 mTLS
- `runtime.safe_mode_on_disconnect`：斷線時是否進入安全模式

### thor/configs/thor.yaml

- `edge_gateway.grpc_port`：gRPC 服務端口
- `brain_core.policy_version`：策略版本
- `event_exporter.mqtt_host`：MQTT broker 主機

## 安全注意事項

- **開發環境**：使用 `make certs` 生成的測試憑證
- **生產環境**：必須使用正式 CA 簽發的憑證
- 憑證權限：key 檔必須 `chmod 600`，目錄由 root 擁有

## 故障排除

### nano 無法連線 thor

1. 檢查 `THOR_HOST` 設定是否正確
2. 檢查防火牆規則（50051、8883 端口）
3. 檢查憑證路徑與權限
4. 查看 nano 日誌：`journalctl -u nano-agent -f`

### thor 服務無法啟動

1. 檢查 Docker 容器狀態：`docker compose ps`
2. 查看容器日誌：`docker compose logs <service_name>`
3. 檢查端口占用：`netstat -tuln | grep -E '50051|8883'`

## 授權

[待補充]
