# 文檔目錄

本目錄包含 Edge-Brain Integration 專案的完整技術文檔。

## 文檔列表

### 入門文檔

- **[GETTING_STARTED.md](./GETTING_STARTED.md)** - 新人快速上手指南
  - 環境準備
  - 第一次啟動
  - 驗證系統運作
  - 常見操作

### 技術文檔

- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - 系統架構技術文檔
  - 系統概述
  - 架構設計
  - 通訊協定
  - 資料流程
  - 安全機制
  - 部署架構

- **[API.md](./API.md)** - API 文檔
  - gRPC API
  - MQTT API
  - 配置 API
  - 事件格式

- **[DEVELOPMENT.md](./DEVELOPMENT.md)** - 開發指南
  - 開發環境設置
  - 程式碼結構
  - 開發流程
  - 測試
  - 程式碼規範

### 操作文檔

- **[TROUBLESHOOTING.md](./TROUBLESHOOTING.md)** - 故障排除指南
  - 常見問題
  - 連線問題
  - 憑證問題
  - 服務啟動問題
  - 效能問題

## 快速導航

### 我是新人，想快速上手

1. 閱讀 [GETTING_STARTED.md](./GETTING_STARTED.md)
2. 按照步驟設置環境
3. 啟動系統並驗證

### 我想了解系統架構

1. 閱讀 [ARCHITECTURE.md](./ARCHITECTURE.md)
2. 理解各模組職責
3. 了解資料流程

### 我想開發新功能

1. 閱讀 [DEVELOPMENT.md](./DEVELOPMENT.md)
2. 了解程式碼結構
3. 遵循開發流程

### 我遇到問題

1. 查看 [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
2. 檢查日誌
3. 聯繫團隊

### 我想了解 API

1. 閱讀 [API.md](./API.md)
2. 查看範例程式碼
3. 參考後端契約文檔

## 其他文檔

### 專案根目錄

- `README.md` - 專案主要文檔
- `QUICKSTART.md` - 快速啟動指南
- `PROJECT_STATUS.md` - 專案狀態總結

### 配置文檔

- `nano/README-security.md` - nano 安全設定指南
- `backend-contract/event_spec.md` - 事件規格
- `backend-contract/db_schema.sql` - 資料庫 schema

## 文檔維護

### 更新文檔

當修改程式碼時，請同步更新相關文檔：

- 新增功能 → 更新 API.md、ARCHITECTURE.md
- 修改配置 → 更新 GETTING_STARTED.md
- 修復問題 → 更新 TROUBLESHOOTING.md
- 變更流程 → 更新 DEVELOPMENT.md

### 文檔格式

- 使用 Markdown 格式
- 保持結構清晰
- 提供範例程式碼
- 包含截圖（如適用）

## 意見回饋

如有文檔問題或建議，請：

1. 提交 Issue
2. 或聯繫文檔維護者
