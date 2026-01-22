# 文檔索引

本文檔提供 Edge-Brain Integration 專案所有文檔的完整索引與導航。

## 📚 文檔分類

### 🚀 快速開始

1. **[README.md](./README.md)** - 專案主要文檔
   - 系統概述
   - 快速開始
   - 基本操作

2. **[QUICKSTART.md](./QUICKSTART.md)** - 快速啟動指南
   - 5 分鐘快速啟動
   - 基本驗證步驟

3. **[docs/GETTING_STARTED.md](./docs/GETTING_STARTED.md)** - 新人完整上手指南 ⭐
   - 詳細的環境準備步驟
   - 第一次啟動完整流程
   - 驗證系統運作方法
   - 開發環境設置
   - 常見操作說明

### 🏗️ 架構與設計

1. **[docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md)** - 系統架構技術文檔 ⭐
   - 系統概述與目標
   - 完整架構圖
   - 各模組詳細說明
   - 通訊協定詳解
   - 資料流程圖
   - 安全機制
   - 部署架構
   - 擴展性設計

2. **[PROJECT_STATUS.md](./PROJECT_STATUS.md)** - 專案狀態總結
   - 已完成工單列表
   - 已知限制
   - 後續改進方向

### 🔌 API 與介面

1. **[docs/API.md](./docs/API.md)** - API 完整文檔 ⭐
   - gRPC API 詳細說明
   - MQTT API 使用指南
   - 配置 API
   - 事件格式
   - 程式碼範例

2. **[backend-contract/event_spec.md](./backend-contract/event_spec.md)** - 事件規格
   - MQTT 事件格式
   - 事件類型說明
   - 範例 JSON

3. **[backend-contract/db_schema.sql](./backend-contract/db_schema.sql)** - 資料庫 Schema
   - PostgreSQL 表結構
   - 索引設計
   - 視圖定義

### 💻 開發指南

1. **[docs/DEVELOPMENT.md](./docs/DEVELOPMENT.md)** - 開發指南 ⭐
   - 開發環境設置
   - 程式碼結構說明
   - 開發流程
   - 測試方法
   - 程式碼規範
   - 除錯技巧
   - 最佳實踐

### 🔧 操作與維護

1. **[docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md)** - 故障排除指南 ⭐
   - 常見問題與解決方案
   - 連線問題診斷
   - 憑證問題處理
   - 服務啟動問題
   - 效能問題分析
   - 日誌分析技巧

2. **[nano/README-security.md](./nano/README-security.md)** - 安全設定指南
   - 憑證部署
   - 權限設定
   - 安全建議

## 📖 閱讀路徑建議

### 對於新人

1. **第一天**：
   - 閱讀 [README.md](./README.md) 了解專案概況
   - 閱讀 [docs/GETTING_STARTED.md](./docs/GETTING_STARTED.md) 設置環境
   - 完成第一次啟動

2. **第二週**：
   - 閱讀 [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) 理解架構
   - 閱讀 [docs/API.md](./docs/API.md) 了解 API
   - 嘗試修改簡單功能

3. **第一個月**：
   - 閱讀 [docs/DEVELOPMENT.md](./docs/DEVELOPMENT.md) 學習開發流程
   - 參與實際開發任務
   - 遇到問題時參考 [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md)

### 對於開發者

1. **開始新功能前**：
   - 閱讀 [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) 相關章節
   - 查看 [docs/API.md](./docs/API.md) 了解介面
   - 閱讀 [docs/DEVELOPMENT.md](./docs/DEVELOPMENT.md) 開發流程

2. **開發過程中**：
   - 參考 [docs/DEVELOPMENT.md](./docs/DEVELOPMENT.md) 程式碼規範
   - 編寫測試（見開發指南）
   - 更新相關文檔

3. **遇到問題時**：
   - 查看 [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md)
   - 檢查日誌
   - 查看 Issue

### 對於運維人員

1. **部署前**：
   - 閱讀 [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) 部署章節
   - 閱讀 [nano/README-security.md](./nano/README-security.md) 安全設定
   - 準備憑證與配置

2. **運維過程中**：
   - 參考 [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md) 故障排除
   - 監控日誌
   - 定期檢查系統狀態

## 🔍 快速查找

### 我想...

- **快速啟動系統** → [QUICKSTART.md](./QUICKSTART.md)
- **了解如何設置環境** → [docs/GETTING_STARTED.md](./docs/GETTING_STARTED.md)
- **理解系統架構** → [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md)
- **查看 API 說明** → [docs/API.md](./docs/API.md)
- **開始開發** → [docs/DEVELOPMENT.md](./docs/DEVELOPMENT.md)
- **解決問題** → [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md)
- **了解事件格式** → [backend-contract/event_spec.md](./backend-contract/event_spec.md)
- **設置安全憑證** → [nano/README-security.md](./nano/README-security.md)

## 📝 文檔維護

### 文檔更新原則

1. **程式碼變更時同步更新文檔**
2. **保持文檔與實際行為一致**
3. **提供清晰的範例**
4. **包含截圖或圖表（如適用）**

### 文檔格式

- 使用 Markdown 格式
- 保持結構清晰
- 使用適當的標題層級
- 提供程式碼範例
- 包含必要的警告或注意事項

### 貢獻文檔

1. Fork 專案
2. 創建文檔分支
3. 編寫或更新文檔
4. 提交 Pull Request
5. 回應 Review 意見

## 📞 取得幫助

如果文檔無法解決您的問題：

1. **檢查日誌**：查看系統日誌找出錯誤
2. **搜尋 Issue**：查看是否有類似問題
3. **聯繫團隊**：提供詳細資訊尋求幫助

## 🎯 文檔品質目標

- ✅ 完整性：涵蓋所有重要主題
- ✅ 準確性：與實際行為一致
- ✅ 清晰性：易於理解
- ✅ 實用性：提供實際範例
- ✅ 可維護性：易於更新

---

**最後更新**：2024-01-01

**維護者**：Edge-Brain Integration Team
