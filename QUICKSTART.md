# 快速啟動指南

## 前置需求

- Python 3.8+
- Docker & Docker Compose
- OpenSSL (用於生成憑證)
- Make (可選，可用直接命令替代)

## 快速開始

### 1. 生成開發用憑證

```bash
# Linux/macOS
bash thor/certs/gen_dev_certs.sh

# Windows (需要 Git Bash 或 WSL)
# 或手動執行 openssl 命令
```

### 2. 配置設定檔

編輯 `nano/configs/nano.yaml`，設定 `THOR_HOST`：

```yaml
network:
  thor_host: "localhost"  # 改為實際的 thor IP 或主機名
```

編輯 `thor/configs/thor.yaml`（如需要）。

### 3. 啟動 thor 服務

```bash
cd thor/docker
docker compose up -d
```

檢查服務狀態：
```bash
docker compose ps
docker compose logs -f
```

### 4. 安裝 nano 依賴

```bash
pip install -r nano/requirements.txt
```

### 5. 編譯 Protobuf

```bash
# 使用 Make
make proto

# 或手動執行
python -m grpc_tools.protoc -I proto --python_out=. --grpc_python_out=. proto/edge.proto
```

### 6. 啟動 nano agent

```bash
python -m nano.src.main --config nano/configs/nano.yaml
```

## 驗證

### 檢查註冊

查看 thor edge-gateway 日誌：
```bash
cd thor/docker
docker compose logs edge-gateway | grep "Device registered"
```

### 檢查串流

查看 frame 接收：
```bash
docker compose logs edge-gateway | grep "Received.*frames"
```

### 檢查 MQTT 事件

訂閱 MQTT topic（需要 MQTT 客戶端）：
```bash
mosquitto_sub -h localhost -p 8883 -t "nano/+/event" --cafile thor/certs/dev-ca/ca.crt -u thor -P change_me
```

## 故障排除

### nano 無法連線

1. 檢查 `THOR_HOST` 設定
2. 檢查防火牆（端口 50051）
3. 檢查憑證路徑和權限
4. 查看 nano 日誌

### thor 服務無法啟動

1. 檢查 Docker 容器狀態
2. 查看容器日誌：`docker compose logs <service_name>`
3. 檢查端口占用：`netstat -tuln | grep -E '50051|8883'`

### 憑證錯誤

1. 確認憑證已生成
2. 檢查憑證路徑
3. 檢查憑證權限（key 檔應為 600）

## 下一步

- 查看 `README.md` 了解完整文檔
- 執行 E2E 測試：`make test-e2e`
- 查看 `backend-contract/` 了解後端資料格式
