.PHONY: help build up down restart logs shell health test clean ps rebuild stop start

# Variables
COMPOSE_FILE = deployment/docker-compose.yml
SERVICE_NAME = api
CONTAINER_NAME = semantic-image-retrieval-api
API_URL = http://localhost:8386

# Default target
help: ## Hiển thị hướng dẫn sử dụng
	@echo "🚀 Semantic Image Retrieval API - Makefile Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
	@echo ""

# Docker Compose commands
build: ## Build Docker image
	@echo "🔨 Building Docker image..."
	cd deployment && docker-compose build

up: ## Khởi động containers (foreground)
	@echo "🚀 Starting containers..."
	cd deployment && docker-compose up

start: ## Khởi động containers (background)
	@echo "🚀 Starting containers in background..."
	cd deployment && docker-compose up -d
	@echo "✅ Containers started. Use 'make logs' to view logs."

down: ## Dừng và xóa containers
	@echo "🛑 Stopping containers..."
	cd deployment && docker-compose down

stop: down ## Alias cho down

restart: ## Restart containers (dùng khi chỉ update code, không cần rebuild)
	@echo "🔄 Restarting containers..."
	cd deployment && docker-compose restart
	@echo "✅ Containers restarted. Code changes will be loaded."

rebuild: ## Rebuild và restart containers (dùng khi update requirements.txt hoặc Dockerfile)
	@echo "🔨 Rebuilding and restarting containers..."
	cd deployment && docker-compose up -d --build
	@echo "✅ Containers rebuilt and restarted."

# Logs and monitoring
logs: ## Xem logs (real-time)
	@echo "📋 Viewing logs (Ctrl+C to exit)..."
	cd deployment && docker-compose logs -f $(SERVICE_NAME)

logs-tail: ## Xem 100 dòng logs cuối
	cd deployment && docker-compose logs --tail=100 $(SERVICE_NAME)

ps: ## Xem trạng thái containers
	@echo "📊 Container status:"
	cd deployment && docker-compose ps

# Container management
shell: ## Vào trong container (bash)
	@echo "🐚 Opening shell in container..."
	docker exec -it $(CONTAINER_NAME) bash

# Health check
health: ## Kiểm tra health của API
	@echo "🏥 Checking API health..."
	@curl -s $(API_URL)/health | python3 -m json.tool || echo "❌ API is not responding"

# Testing
test: ## Test API endpoints
	@echo "🧪 Testing API..."
	@echo "1. Health check..."
	@curl -s $(API_URL)/health | python3 -m json.tool || echo "❌ Health check failed"
	@echo ""
	@echo "2. Root endpoint..."
	@curl -s $(API_URL)/ | python3 -m json.tool || echo "❌ Root endpoint failed"

test-extract: ## Test extract endpoint (cần file image)
	@echo "🧪 Testing extract endpoint..."
	@echo "Usage: make test-extract IMAGE=path/to/image.jpg"
	@if [ -z "$(IMAGE)" ]; then \
		echo "❌ Please provide IMAGE path: make test-extract IMAGE=path/to/image.jpg"; \
	else \
		curl -X POST "$(API_URL)/extract" \
			-F "user_id=test_user" \
			-F "image_id=test_img" \
			-F "file=@$(IMAGE)" | python3 -m json.tool; \
	fi

test-search: ## Test search endpoint
	@echo "🧪 Testing search endpoint..."
	@echo "Usage: make test-search QUERY='your query'"
	@if [ -z "$(QUERY)" ]; then \
		echo "❌ Please provide QUERY: make test-search QUERY='a cute cat'"; \
	else \
		curl -X POST "$(API_URL)/search" \
			-F "user_id=test_user" \
			-F "query=$(QUERY)" \
			-F "top_k=5" | python3 -m json.tool; \
	fi

# Cleanup
clean: ## Dừng và xóa containers, volumes
	@echo "🧹 Cleaning up containers and volumes..."
	cd deployment && docker-compose down -v
	@echo "✅ Cleanup completed."

clean-all: clean ## Dừng, xóa containers, volumes và images
	@echo "🧹 Cleaning up everything including images..."
	cd deployment && docker-compose down -v --rmi all
	@echo "✅ All cleanup completed."

# Development
dev: ## Chạy ở development mode (với reload)
	@echo "🔧 Starting in development mode..."
	cd deployment && docker-compose up --build

install: ## Cài đặt dependencies (local Python)
	@echo "📦 Installing Python dependencies..."
	pip install -r requirements.txt

setup: ## Setup môi trường (tạo venv, install deps)
	@echo "⚙️  Setting up development environment..."
	@if [ ! -d "venv" ]; then \
		echo "Creating virtual environment..."; \
		python3 -m venv venv; \
	fi
	@echo "Installing dependencies..."
	./venv/bin/pip install -r requirements.txt
	@echo "✅ Setup completed. Activate with: source venv/bin/activate"

# Production
prod: ## Chạy ở production mode
	@echo "🚀 Starting in production mode..."
	cd deployment && docker-compose up -d --build
	@echo "✅ API running at $(API_URL) with 4 workers"

# Quick commands
quick-start: build start health ## Quick start: build, start và check health
	@echo ""
	@echo "✅ Quick start completed!"
	@echo "📚 API Documentation: $(API_URL)/docs"
	@echo "🏥 Health check: $(API_URL)/health"

status: ps health ## Xem status và health check

# Information
info: ## Hiển thị thông tin về API
	@echo "📊 API Information:"
	@echo "  URL: $(API_URL)"
	@echo "  Docs: $(API_URL)/docs"
	@echo "  Health: $(API_URL)/health"
	@echo "  Container: $(CONTAINER_NAME)"
	@echo "  Workers: 4"
	@echo "  Port: 8386"

# Export/Import Docker image
export-image: ## Export Docker image thành file tar để chia sẻ
	@echo "📦 Exporting Docker image..."
	@chmod +x deployment/export-image.sh
	@./deployment/export-image.sh

export-image-custom: ## Export với tên image và file tùy chỉnh (usage: make export-image-custom IMAGE=name:tag OUTPUT=file.tar)
	@chmod +x deployment/export-image.sh
	@./deployment/export-image.sh $(IMAGE) $(OUTPUT)

import-image: ## Import và chạy Docker image từ file tar (usage: make import-image FILE=image.tar)
	@echo "📥 Importing Docker image..."
	@chmod +x deployment/import-image.sh
	@./deployment/import-image.sh $(FILE)

