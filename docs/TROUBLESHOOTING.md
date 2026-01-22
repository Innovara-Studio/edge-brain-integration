# 故障排除指南

## 目錄

1. [常見問題](#常見問題)
2. [連線問題](#連線問題)
3. [憑證問題](#憑證問題)
4. [服務啟動問題](#服務啟動問題)
5. [效能問題](#效能問題)
6. [日誌分析](#日誌分析)

## 常見問題

### Q1: nano 無法連線到 thor

#### 症狀
- nano 啟動後顯示 "Failed to register with thor"
- 持續重試連線

#### 診斷步驟

1. **檢查 thor 服務狀態**：
   ```bash
   cd thor/docker
   docker compose ps
   ```
   所有服務應該顯示 "Up"

2. **檢查網路連線**：
   ```bash
   # 從 nano 節點 ping thor
   ping <thor_ip>
   
   # 檢查端口是否開放
   telnet <thor_ip> 50051
   # 或使用 nc
   nc -zv <thor_ip> 50051
   ```

3. **檢查防火牆**：
   ```bash
   # thor 節點
   sudo ufw status
   sudo iptables -L -n | grep 50051
   
   # 允許端口（如需要）
   sudo ufw allow 50051/tcp
   sudo ufw allow 8883/tcp
   ```

4. **檢查配置檔**：
   ```bash
   # 確認 nano.yaml 中的 thor_host 正確
   cat nano/configs/nano.yaml | grep thor_host
   ```

5. **查看詳細錯誤**：
   ```bash
   # nano 節點
   python -m nano.src.main --config nano/configs/nano.yaml
   # 查看完整錯誤訊息
   ```

#### 解決方案

- **網路不通**：檢查網路設定、路由表
- **防火牆阻擋**：開放端口 50051 和 8883
- **配置錯誤**：確認 `thor_host` 為正確的 IP 地址
- **服務未啟動**：啟動 thor 服務

### Q2: 憑證驗證失敗

#### 症狀
- 錯誤訊息包含 "certificate"、"TLS"、"SSL"
- 連線被拒絕

#### 診斷步驟

1. **檢查憑證檔案是否存在**：
   ```bash
   # nano 節點
   ls -la nano/certs/
   # 應該看到 ca.crt, nano.crt, nano.key
   
   # thor 節點
   ls -la thor/docker/mosquitto/certs/
   # 應該看到 ca.crt, thor.crt, thor.key, mosquitto.crt, mosquitto.key
   ```

2. **檢查憑證權限**：
   ```bash
   # key 檔案應該是 600
   ls -l nano/certs/*.key
   ls -l thor/docker/mosquitto/certs/*.key
   ```

3. **驗證憑證有效性**：
   ```bash
   # 檢查 CA 憑證
   openssl x509 -in nano/certs/ca.crt -text -noout
   
   # 檢查 client 憑證
   openssl x509 -in nano/certs/nano.crt -text -noout
   
   # 驗證憑證鏈
   openssl verify -CAfile nano/certs/ca.crt nano/certs/nano.crt
   ```

4. **檢查憑證是否過期**：
   ```bash
   openssl x509 -in nano/certs/nano.crt -noout -dates
   ```

#### 解決方案

- **憑證不存在**：重新生成憑證
  ```bash
  bash thor/certs/gen_dev_certs.sh
  ```

- **權限錯誤**：
  ```bash
  chmod 600 nano/certs/*.key
  chmod 644 nano/certs/*.crt
  ```

- **憑證路徑錯誤**：檢查配置檔中的路徑

- **憑證不匹配**：確保使用相同的 CA 簽發的憑證

### Q3: 註冊成功但串流失敗

#### 症狀
- 註冊成功訊息出現
- 但沒有 frame 傳輸
- 沒有指令接收

#### 診斷步驟

1. **檢查串流是否啟動**：
   ```bash
   # nano 節點日誌應該顯示
   # "Streaming started"
   ```

2. **檢查 frame 產生**：
   ```bash
   # 查看 capture source 是否正常運作
   # 檢查 dummy_source 是否有輸出
   ```

3. **檢查 thor 端日誌**：
   ```bash
   docker compose logs edge-gateway | grep "frame"
   ```

4. **檢查網路延遲**：
   ```bash
   # 測試網路品質
   ping -c 10 <thor_ip>
   ```

#### 解決方案

- **串流未啟動**：檢查 `streamer.py` 是否正常初始化
- **網路問題**：檢查網路穩定性
- **配置問題**：檢查 frame rate 等配置

### Q4: 指令未執行

#### 症狀
- thor 下發指令
- nano 收到但未執行
- 或執行失敗

#### 診斷步驟

1. **檢查安全閘門日誌**：
   ```bash
   # nano 節點日誌應該顯示安全檢查結果
   # "Command rejected by safety gate" 或 "Executing command"
   ```

2. **檢查指令格式**：
   - 確認 `ttl_ms` 是否過期
   - 確認 `command_type` 是否在白名單中
   - 確認參數是否在允許範圍內

3. **檢查安全模式**：
   ```bash
   # 檢查是否進入安全模式
   # 日誌中應該有 "Entered safe mode" 或 "Exited safe mode"
   ```

#### 解決方案

- **TTL 過期**：增加 `ttl_ms` 或減少網路延遲
- **指令類型不在白名單**：添加新的指令類型到 `ALLOWED_COMMAND_TYPES`
- **安全模式**：檢查連線狀態，確保心跳正常

### Q5: MQTT 事件未收到

#### 症狀
- 系統運作正常
- 但 MQTT 訂閱者收不到事件

#### 診斷步驟

1. **檢查 MQTT broker 狀態**：
   ```bash
   docker compose ps mosquitto
   docker compose logs mosquitto
   ```

2. **測試 MQTT 連線**：
   ```bash
   mosquitto_sub -h localhost -p 8883 \
       -t "nano/+/event" \
       --cafile thor/certs/dev-ca/ca.crt \
       -u thor -P change_me -v
   ```

3. **檢查 event-exporter 日誌**：
   ```bash
   docker compose logs event-exporter
   ```

4. **檢查認證**：
   ```bash
   # 確認 MQTT 帳密正確
   cat thor/docker/mosquitto/passwd
   ```

#### 解決方案

- **MQTT broker 未啟動**：重啟 mosquitto
- **認證失敗**：檢查帳密配置
- **TLS 問題**：檢查憑證配置
- **Topic 錯誤**：確認訂閱的 topic 格式正確

## 連線問題

### 連線超時

#### 原因
- 網路延遲過高
- 防火牆阻擋
- 服務未啟動

#### 解決方法

1. **增加超時時間**（在配置檔中）
2. **檢查網路品質**：`ping`, `traceroute`
3. **檢查防火牆規則**
4. **確認服務狀態**

### 連線中斷

#### 原因
- 網路不穩定
- 服務重啟
- 資源不足

#### 解決方法

1. **檢查自動重連機制**：nano 應該自動重連
2. **檢查網路穩定性**
3. **檢查系統資源**：CPU、記憶體
4. **查看日誌**：找出中斷原因

### 連線被拒絕

#### 原因
- 端口未開放
- 服務未監聽正確的地址
- 憑證問題

#### 解決方法

1. **檢查端口監聽**：
   ```bash
   netstat -tuln | grep 50051
   ss -tuln | grep 50051
   ```

2. **檢查服務配置**：
   ```yaml
   # thor/configs/thor.yaml
   edge_gateway:
     grpc_host: "0.0.0.0"  # 應該監聽所有介面
   ```

3. **檢查憑證**：見憑證問題章節

## 憑證問題

### 憑證生成失敗

#### 錯誤訊息
```
openssl: command not found
```

#### 解決方法

1. **安裝 OpenSSL**：
   ```bash
   # Ubuntu/Debian
   sudo apt install openssl
   
   # macOS
   brew install openssl
   ```

2. **檢查腳本權限**：
   ```bash
   chmod +x thor/certs/gen_dev_certs.sh
   ```

### 憑證驗證失敗

#### 錯誤訊息
```
SSL handshake failed
Certificate verification failed
```

#### 解決方法

1. **確認使用相同的 CA**：
   - nano 和 thor 必須使用同一個 CA 簽發的憑證

2. **檢查憑證路徑**：
   - 確認配置檔中的路徑正確
   - 確認檔案存在且有讀取權限

3. **重新生成憑證**：
   ```bash
   bash thor/certs/gen_dev_certs.sh
   ```

### 憑證過期

#### 檢查方法
```bash
openssl x509 -in nano/certs/nano.crt -noout -dates
```

#### 解決方法
重新生成憑證（開發環境）或更新憑證（生產環境）

## 服務啟動問題

### Docker 服務無法啟動

#### 錯誤：端口已被占用

```bash
# 檢查端口占用
sudo lsof -i :50051
sudo lsof -i :8883

# 或使用
netstat -tuln | grep -E '50051|8883'
```

**解決方法**：
- 停止占用端口的程序
- 或修改配置使用其他端口

#### 錯誤：權限不足

```bash
# 檢查 Docker 權限
docker ps

# 如果失敗，將用戶加入 docker 群組
sudo usermod -aG docker $USER
# 重新登入或執行
newgrp docker
```

#### 錯誤：映像檔不存在

```bash
# 構建映像檔
cd thor/docker
docker compose build
```

### Python 服務無法啟動

#### 錯誤：模組未找到

```bash
# 確認已安裝依賴
pip install -r nano/requirements.txt

# 確認在正確的目錄
pwd

# 確認 Python 路徑
which python
python --version
```

#### 錯誤：配置檔未找到

```bash
# 確認配置檔路徑
ls -la nano/configs/nano.yaml

# 使用絕對路徑
python -m nano.src.main --config $(pwd)/nano/configs/nano.yaml
```

## 效能問題

### Frame 傳輸延遲過高

#### 原因
- 網路頻寬不足
- 處理速度慢
- 編碼效率低

#### 解決方法

1. **降低 frame rate**：
   ```yaml
   # 在 capture source 中調整
   fps: 15.0  # 從 30 降到 15
   ```

2. **優化編碼**：
   - 使用更高效的編碼格式
   - 降低解析度

3. **檢查網路**：
   - 使用有線網路
   - 檢查頻寬使用

### CPU 使用率過高

#### 原因
- Frame 處理負載過重
- 編碼運算量大
- 多執行緒競爭

#### 解決方法

1. **降低處理頻率**
2. **優化演算法**
3. **使用硬體加速**（如可用）

### 記憶體使用過高

#### 原因
- 緩衝區過大
- 記憶體洩漏
- 事件累積過多

#### 解決方法

1. **清理 spool**：
   ```bash
   # 清理舊事件
   rm /var/lib/nano-agent/spool/*.json
   ```

2. **調整緩衝區大小**
3. **檢查記憶體洩漏**：使用工具如 `memory_profiler`

## 日誌分析

### nano 節點日誌

#### 查看日誌

```bash
# systemd
journalctl -u nano-agent -f

# 手動執行
python -m nano.src.main --config nano/configs/nano.yaml
```

#### 關鍵訊息

- `Device registered`：註冊成功
- `Heartbeat started`：心跳啟動
- `Streaming started`：串流啟動
- `Entered safe mode`：進入安全模式
- `Command rejected`：指令被拒絕

### thor 節點日誌

#### 查看日誌

```bash
cd thor/docker

# 所有服務
docker compose logs -f

# 特定服務
docker compose logs -f edge-gateway
docker compose logs -f brain-core
docker compose logs -f event-exporter
```

#### 關鍵訊息

- `Device registered`：裝置註冊
- `Received X frames`：收到幀
- `Generated command`：產生指令
- `MQTT exporter connected`：MQTT 連線成功

### 日誌級別

#### 設定日誌級別

```yaml
# thor/configs/thor.yaml
logging:
  level: "DEBUG"  # DEBUG, INFO, WARNING, ERROR
```

#### 過濾日誌

```bash
# 只顯示錯誤
docker compose logs | grep -i error

# 只顯示特定裝置
docker compose logs | grep "nano-001"
```

## 除錯技巧

### 啟用詳細日誌

1. **設定環境變數**：
   ```bash
   export PYTHONUNBUFFERED=1
   export GRPC_VERBOSITY=DEBUG
   ```

2. **修改配置檔**：
   ```yaml
   logging:
     level: "DEBUG"
   ```

### 使用除錯器

1. **Python 除錯器**：
   ```python
   import pdb
   pdb.set_trace()
   ```

2. **VS Code 除錯**：使用 `.vscode/launch.json`

### 網路抓包

```bash
# 使用 tcpdump
sudo tcpdump -i any -n port 50051

# 使用 Wireshark
# 過濾：grpc
```

### 效能分析

```bash
# CPU 分析
python -m cProfile -o profile.stats nano/src/main.py

# 記憶體分析
pip install memory_profiler
python -m memory_profiler nano/src/main.py
```

## 取得幫助

如果以上方法都無法解決問題：

1. **收集資訊**：
   - 錯誤訊息
   - 日誌檔案
   - 配置檔
   - 系統資訊

2. **檢查 Issue**：查看是否有類似問題

3. **聯繫團隊**：提供詳細資訊尋求幫助
