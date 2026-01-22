.PHONY: help proto certs test-nano test-thor test-e2e clean install-nano install-thor

help:
	@echo "Edge-Brain Integration - 可用指令："
	@echo ""
	@echo "   make proto         - 編譯 Protobuf 定義"
	@echo "   make certs         - 生成開發用憑證"
	@echo "   make install-nano  - 安裝 nano 端依賴"
	@echo "   make install-thor  - 安裝 thor 端依賴"
	@echo "   make test-nano     - 執行 nano 端測試"
	@echo "   make test-thor     - 執行 thor 端測試"
	@echo "   make test-e2e      - 執行端到端測試"
	@echo "   make clean         - 清理編譯產物"
	@echo "   make thor-up       - 啟動 thor 服務（docker compose）"
	@echo "   make thor-down     - 停止 thor 服務"
	@echo "   make thor-logs     - 查看 thor 服務日誌"

# Protobuf 編譯
proto:
	@echo "編譯 Protobuf..."
	python -m grpc_tools.protoc -I proto --python_out=. --grpc_python_out=. proto/edge.proto
	@echo "Protobuf 編譯完成"

# 生成開發用憑證
certs:
	@echo "生成開發用憑證..."
	@bash thor/certs/gen_dev_certs.sh
	@echo "憑證生成完成"

# 安裝依賴
install-nano:
	@echo "安裝 nano 端依賴..."
	pip install -r nano/requirements.txt

install-thor:
	@echo "安裝 thor 端依賴..."
	pip install -r thor/requirements.txt

# 測試
test-nano:
	@echo "執行 nano 端測試..."
	cd nano && python -m pytest tests/ -v

test-thor:
	@echo "執行 thor 端測試..."
	cd thor/edge-gateway && python -m pytest tests/ -v

test-e2e:
	@echo "執行端到端測試..."
	@bash scripts/e2e_run.sh

# Docker Compose 操作
thor-up:
	@echo "啟動 thor 服務..."
	cd thor/docker && docker compose up -d

thor-down:
	@echo "停止 thor 服務..."
	cd thor/docker && docker compose down

thor-logs:
	@echo "查看 thor 服務日誌..."
	cd thor/docker && docker compose logs -f

# 清理
clean:
	@echo "清理編譯產物..."
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	@echo "清理完成"
