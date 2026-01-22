# 專案狀態總結

## 已完成工單

✅ **T-001**: Repo 結構與基礎設定
- 目錄結構已建立
- `.gitignore`、`README.md`、`Makefile` 已建立

✅ **T-002**: gRPC Protobuf 定義
- `proto/edge.proto` 已定義所有必要的訊息和服務

✅ **T-003**: nano 設定與啟動骨架
- `nano/configs/nano.yaml` 設定檔
- `nano/src/main.py` 入口點
- `nano/src/config.py` 配置載入器

✅ **T-004**: nano → thor 註冊與心跳
- `nano/src/grpc_client.py` 實作 Register/Heartbeat
- `nano/src/state.py` 裝置狀態收集

✅ **T-005**: nano ↔ thor 雙向串流
- `nano/src/streamer.py` 雙向串流處理
- `nano/src/capture/dummy_source.py` 假資料源
- `nano/src/preprocess/basic_encoder.py` 編碼器

✅ **T-006**: nano 安全閘門與斷線保護
- `nano/src/safety_gate.py` 安全檢查
- `nano/src/spooler.py` 離線事件儲存

✅ **T-007**: thor 基礎 docker-compose
- `thor/docker/docker-compose.yml` 已建立
- Mosquitto MQTT broker 配置
- 所有服務的 Dockerfile

✅ **T-008**: thor edge-gateway
- `thor/edge-gateway/main.py` 主程式
- `thor/edge-gateway/server.py` gRPC server
- `thor/edge-gateway/registry.py` 裝置註冊表
- `thor/edge-gateway/auth.py` mTLS 驗證
- `thor/edge-gateway/command_queue.py` 命令佇列管理

✅ **T-009**: thor brain-core
- `thor/brain-core/main.py` 主程式
- `thor/brain-core/router.py` 路由處理
- `thor/brain-core/policy.py` 規則式策略

✅ **T-010**: thor event-exporter
- `thor/event-exporter/main.py` 主程式
- `thor/event-exporter/exporter.py` MQTT 匯出
- `thor/event-exporter/event_schema.py` 事件格式

✅ **T-011**: 憑證與安全
- `thor/certs/gen_dev_certs.sh` 憑證生成腳本
- `nano/README-security.md` 安全文檔

✅ **T-012**: nano systemd 服務化
- `nano/systemd/nano-agent.service` systemd 服務檔

✅ **T-013**: 測試與驗收腳本
- `nano/tests/test_smoke.py` nano 端測試
- `thor/edge-gateway/tests/test_smoke.py` thor 端測試
- `scripts/e2e_run.sh` E2E 測試腳本

✅ **T-014**: 後端契約
- `backend-contract/event_spec.md` 事件規格
- `backend-contract/db_schema.sql` 資料庫 schema

## 已知限制與後續改進

### 架構限制

1. **服務間通信**：目前使用 Python `queue.Queue`，在 Docker 環境中無法跨容器共享
   - **改進**：使用 Redis 或 RabbitMQ 作為消息佇列

2. **命令分發**：brain-core 和 edge-gateway 之間的命令傳遞需要共享 `CommandQueueManager`
   - **改進**：使用 Redis pub/sub 或 RabbitMQ 實現

3. **狀態同步**：各服務的狀態未持久化
   - **改進**：使用資料庫或 Redis 持久化狀態

### 功能改進

1. **真實感測器**：目前使用 dummy source
   - **改進**：整合真實攝影機（OpenCV、Picamera 等）

2. **模型推理**：目前使用規則式策略
   - **改進**：整合 ML 模型（TensorFlow Lite、ONNX Runtime 等）

3. **監控與可觀測性**：缺少詳細的 metrics 和 tracing
   - **改進**：整合 Prometheus、Grafana、Jaeger

4. **配置管理**：配置檔分散在各處
   - **改進**：使用配置管理服務（Consul、etcd）

## 下一步行動

1. **測試環境設置**
   - 生成憑證：`bash thor/certs/gen_dev_certs.sh`
   - 啟動 thor：`cd thor/docker && docker compose up -d`
   - 啟動 nano：`python -m nano.src.main --config nano/configs/nano.yaml`

2. **驗證基本功能**
   - 檢查註冊是否成功
   - 檢查心跳是否正常
   - 檢查 frame 串流是否工作
   - 檢查命令下發與確認

3. **生產環境準備**
   - 使用正式 CA 簽發的憑證
   - 設定強密碼
   - 配置防火牆規則
   - 設定日誌輪轉
   - 配置監控告警

## 文檔

- `README.md` - 主要文檔
- `QUICKSTART.md` - 快速啟動指南
- `nano/README-security.md` - 安全設定指南
- `backend-contract/event_spec.md` - 事件規格
- `backend-contract/db_schema.sql` - 資料庫 schema

## 聯絡與支援

如有問題，請查看：
1. 日誌檔案
2. 測試腳本輸出
3. Docker 容器日誌
