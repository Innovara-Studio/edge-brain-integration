# 開發指南

## 目錄

1. [開發環境設置](#開發環境設置)
2. [程式碼結構](#程式碼結構)
3. [開發流程](#開發流程)
4. [測試](#測試)
5. [程式碼規範](#程式碼規範)
6. [除錯技巧](#除錯技巧)

## 開發環境設置

### 必要工具

- Python 3.8+
- Git
- Docker & Docker Compose（thor 開發）
- VS Code 或 PyCharm（推薦）
- OpenSSL（憑證生成）

### 開發環境安裝

#### 1. 克隆專案

```bash
git clone <repository-url>
cd edge-brain-integration
```

#### 2. 創建虛擬環境

```bash
# nano 開發
cd nano
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# thor 開發
cd thor
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 3. 安裝開發工具

```bash
pip install black pylint pytest pytest-cov
```

#### 4. 設置 Git Hooks（可選）

```bash
# 安裝 pre-commit
pip install pre-commit
pre-commit install
```

## 程式碼結構

### nano 節點

```
nano/
├── src/
│   ├── main.py              # 入口點
│   ├── agent.py             # 主代理
│   ├── config.py            # 配置載入
│   ├── grpc_client.py       # gRPC 客戶端
│   ├── streamer.py          # 串流處理
│   ├── state.py             # 狀態收集
│   ├── safety_gate.py       # 安全閘門
│   ├── spooler.py           # 事件儲存
│   ├── capture/             # 感測器擷取
│   │   └── dummy_source.py
│   └── preprocess/          # 資料前處理
│       └── basic_encoder.py
├── configs/
│   └── nano.yaml
├── tests/
│   └── test_smoke.py
└── requirements.txt
```

### thor 節點

```
thor/
├── edge-gateway/
│   ├── main.py
│   ├── server.py            # gRPC server
│   ├── registry.py          # 裝置註冊表
│   ├── auth.py              # 認證
│   ├── command_queue.py     # 命令佇列
│   └── tests/
├── brain-core/
│   ├── main.py
│   ├── router.py            # 路由處理
│   └── policy.py            # 策略引擎
├── event-exporter/
│   ├── main.py
│   ├── exporter.py          # MQTT 匯出
│   └── event_schema.py      # 事件格式
├── configs/
│   └── thor.yaml
└── requirements.txt
```

## 開發流程

### 1. 創建功能分支

```bash
git checkout -b feature/your-feature-name
```

### 2. 開發新功能

#### 添加新的感測器 Source

1. 在 `nano/src/capture/` 創建新檔案
2. 實現 `get_frame()` 和 `iter_frames()` 方法
3. 在 `streamer.py` 中使用新的 source

#### 添加新的指令類型

1. 在 `nano/src/safety_gate.py` 的 `ALLOWED_COMMAND_TYPES` 添加
2. 在 `nano/src/streamer.py` 的 `_execute_command()` 處理新指令
3. 在 `thor/brain-core/policy.py` 產生新指令

#### 添加新的事件類型

1. 在 `thor/event-exporter/event_schema.py` 定義事件格式
2. 在相關模組中發送事件
3. 更新 `backend-contract/event_spec.md`

### 3. 編寫測試

```bash
# 執行測試
pytest nano/tests/
pytest thor/edge-gateway/tests/

# 查看覆蓋率
pytest --cov=nano/src nano/tests/
```

### 4. 程式碼檢查

```bash
# 格式化
black nano/src/ thor/

# 檢查
pylint nano/src/
pylint thor/
```

### 5. 提交變更

```bash
git add .
git commit -m "feat: add new feature"
git push origin feature/your-feature-name
```

## 測試

### 單元測試

#### 編寫測試

```python
# nano/tests/test_safety_gate.py
import unittest
from nano.src.safety_gate import SafetyGate
from nano.src.config import Config

class TestSafetyGate(unittest.TestCase):
    def setUp(self):
        config = Config("nano/configs/nano.yaml")
        self.safety_gate = SafetyGate(config)
    
    def test_ttl_check(self):
        # 測試 TTL 檢查
        pass
```

#### 執行測試

```bash
# 所有測試
pytest

# 特定測試
pytest nano/tests/test_safety_gate.py

# 詳細輸出
pytest -v

# 覆蓋率
pytest --cov=nano/src --cov-report=html
```

### 整合測試

#### 本地測試

```bash
# 啟動 thor
cd thor/docker
docker compose up -d

# 啟動 nano
python -m nano.src.main --config nano/configs/nano.yaml

# 驗證功能
```

#### E2E 測試

```bash
bash scripts/e2e_run.sh
```

### 模擬測試

#### 模擬 thor 服務

```python
# 創建模擬 gRPC server
from unittest.mock import Mock
mock_stub = Mock()
```

#### 模擬感測器

使用 `DummySource` 進行測試。

## 程式碼規範

### Python 風格

遵循 PEP 8，使用 Black 格式化。

#### 命名規範

- **類別**：`PascalCase`
- **函數/變數**：`snake_case`
- **常數**：`UPPER_SNAKE_CASE`
- **私有**：`_leading_underscore`

#### 文件字串

```python
def function_name(param1: str, param2: int) -> bool:
    """函數說明。
    
    Args:
        param1: 參數1說明
        param2: 參數2說明
    
    Returns:
        返回值說明
    
    Raises:
        ValueError: 錯誤情況說明
    """
    pass
```

#### 類型提示

```python
from typing import Optional, List, Dict

def process_data(data: List[Dict[str, str]]) -> Optional[str]:
    pass
```

### 提交訊息規範

使用 Conventional Commits：

- `feat:` 新功能
- `fix:` 修復 bug
- `docs:` 文檔變更
- `style:` 格式變更
- `refactor:` 重構
- `test:` 測試
- `chore:` 其他

範例：
```
feat: add support for depth camera
fix: resolve connection timeout issue
docs: update API documentation
```

## 除錯技巧

### 使用日誌

```python
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

### 使用除錯器

#### pdb

```python
import pdb
pdb.set_trace()
```

#### VS Code 除錯

使用 `.vscode/launch.json` 配置。

### 效能分析

#### cProfile

```bash
python -m cProfile -o profile.stats nano/src/main.py
python -m pstats profile.stats
```

#### memory_profiler

```python
from memory_profiler import profile

@profile
def my_function():
    pass
```

### 網路除錯

#### 使用 tcpdump

```bash
sudo tcpdump -i any -n port 50051 -w capture.pcap
```

#### 使用 Wireshark

開啟 `capture.pcap`，過濾 `grpc`。

## 最佳實踐

### 錯誤處理

```python
try:
    result = risky_operation()
except SpecificError as e:
    logger.error(f"Operation failed: {e}")
    # 處理錯誤
    return None
except Exception as e:
    logger.exception("Unexpected error")
    raise
```

### 資源管理

```python
# 使用 context manager
with open('file.txt') as f:
    content = f.read()

# 確保清理
try:
    resource = acquire_resource()
    use_resource(resource)
finally:
    cleanup_resource(resource)
```

### 非同步處理

```python
import threading
import queue

def worker(queue):
    while True:
        item = queue.get()
        if item is None:
            break
        process(item)
        queue.task_done()
```

### 配置管理

- 使用環境變數覆寫配置
- 提供預設值
- 驗證配置有效性

### 測試覆蓋率

目標：至少 80% 的程式碼覆蓋率。

```bash
pytest --cov=nano/src --cov-report=term-missing
```

## 常見開發任務

### 添加新的感測器模態

1. 在 `proto/edge.proto` 定義新的訊息類型（如需要）
2. 重新編譯 Protobuf
3. 在 `nano/src/capture/` 實現新的 source
4. 更新 `streamer.py` 使用新 source
5. 編寫測試

### 修改策略邏輯

1. 編輯 `thor/brain-core/policy.py`
2. 修改 `process_frame()` 方法
3. 測試新策略
4. 更新配置檔

### 添加新的安全檢查

1. 編輯 `nano/src/safety_gate.py`
2. 在 `check_command()` 添加新檢查
3. 編寫測試
4. 更新文檔

## 貢獻指南

1. Fork 專案
2. 創建功能分支
3. 編寫程式碼和測試
4. 確保所有測試通過
5. 提交 Pull Request
6. 回應 Code Review 意見
