# Nano Agent 安全設定指南

## 憑證部署

### 開發環境

使用 `make certs` 或 `thor/certs/gen_dev_certs.sh` 生成的開發用憑證會自動複製到 `nano/certs/` 目錄。

### 生產環境

生產環境必須使用正式 CA 簽發的憑證。憑證應放置於以下路徑：

```
/etc/nano/certs/
├── ca.crt          # CA 憑證
├── nano.crt        # nano client 憑證
└── nano.key        # nano client 私鑰
```

### 權限設定

憑證檔案必須設定正確的權限：

```bash
# 設定目錄權限
sudo chown root:root /etc/nano/certs
sudo chmod 755 /etc/nano/certs

# 設定憑證檔案權限
sudo chmod 644 /etc/nano/certs/*.crt
sudo chmod 600 /etc/nano/certs/*.key
```

### 憑證更新

當憑證需要更新時：

1. 將新憑證放置到臨時目錄
2. 驗證憑證有效性
3. 更新權限
4. 移動到正式位置
5. 重啟 nano-agent 服務

```bash
# 範例腳本
sudo cp new_certs/* /etc/nano/certs/
sudo chmod 644 /etc/nano/certs/*.crt
sudo chmod 600 /etc/nano/certs/*.key
sudo systemctl restart nano-agent
```

## mTLS 設定

在 `nano/configs/nano.yaml` 中設定：

```yaml
security:
  grpc_mtls_enabled: true
  ca_cert_path: "/etc/nano/certs/ca.crt"
  client_cert_path: "/etc/nano/certs/nano.crt"
  client_key_path: "/etc/nano/certs/nano.key"
```

## MQTT TLS 設定

MQTT 連線使用 TLS，但可選擇使用憑證或帳密認證。目前使用帳密 + TLS：

```yaml
mqtt:
  username: "nano"
  password: "change_me"  # 生產環境請使用強密碼
```

## 安全建議

1. **不要將私鑰提交到版本控制系統**
2. **定期輪換憑證**（建議每 90 天）
3. **使用強密碼**（MQTT 帳密）
4. **限制憑證檔案存取權限**（僅 root 可讀）
5. **監控憑證到期時間**
6. **生產環境使用正式 CA**（不要使用開發用憑證）

## 故障排除

### 憑證驗證失敗

檢查：
- 憑證路徑是否正確
- 憑證檔案權限是否正確
- 憑證是否過期
- CA 憑證是否匹配

### 連線被拒絕

檢查：
- thor 端是否啟用 mTLS
- 憑證是否由相同 CA 簽發
- 防火牆規則是否允許連線
