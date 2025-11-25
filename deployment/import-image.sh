#!/bin/bash

# Script để import Docker image từ file tar và chạy container
# Usage: ./import-image.sh [tar-file] [container-name]

set -e

# Màu sắc cho output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Tên file tar mặc định
TAR_FILE="${1:-semantic-image-retrieval-api.tar}"
CONTAINER_NAME="${2:-semantic-image-retrieval-api}"
IMAGE_NAME="semantic-image-retrieval-api:latest"

echo -e "${BLUE}🐳 Docker Image Import Script${NC}"
echo ""

# Kiểm tra Docker có chạy không
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Kiểm tra file tar có tồn tại không
if [ ! -f "$TAR_FILE" ]; then
    # Thử tìm file .gz nếu file .tar không tồn tại
    if [ -f "${TAR_FILE}.gz" ]; then
        echo -e "${YELLOW}📦 Found compressed file: ${TAR_FILE}.gz${NC}"
        echo -e "${BLUE}🔓 Decompressing...${NC}"
        gunzip "${TAR_FILE}.gz"
        echo -e "${GREEN}✅ Decompressed successfully!${NC}"
        echo ""
    else
        echo -e "${RED}❌ File '$TAR_FILE' not found!${NC}"
        echo ""
        echo "Usage: ./import-image.sh [tar-file] [container-name]"
        echo "Example: ./import-image.sh semantic-image-retrieval-api.tar"
        exit 1
    fi
fi

# Kiểm tra container cũ có đang chạy không
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo -e "${YELLOW}⚠️  Container '$CONTAINER_NAME' already exists.${NC}"
    read -p "Do you want to remove it? (y/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${BLUE}🛑 Stopping and removing old container...${NC}"
        docker stop "$CONTAINER_NAME" 2>/dev/null || true
        docker rm "$CONTAINER_NAME" 2>/dev/null || true
        echo -e "${GREEN}✅ Old container removed.${NC}"
        echo ""
    else
        echo -e "${YELLOW}⚠️  Keeping old container. Please choose a different name.${NC}"
        exit 1
    fi
fi

# Import image
echo -e "${BLUE}📥 Importing image from '$TAR_FILE'...${NC}"
docker load -i "$TAR_FILE"
echo -e "${GREEN}✅ Image imported successfully!${NC}"
echo ""

# Tạo folder __vector_db nếu chưa tồn tại (ở thư mục root của project)
# Tính đường dẫn: từ thư mục chứa tar file, lên 1 cấp để đến root project
SCRIPT_DIR="$(cd "$(dirname "$TAR_FILE")" && pwd)"
TAR_FILE_ABS="$(readlink -f "$TAR_FILE" 2>/dev/null || echo "$SCRIPT_DIR/$(basename "$TAR_FILE")")"
PROJECT_ROOT="$(cd "$(dirname "$TAR_FILE_ABS")/.." && pwd)"
VECTOR_DB_DIR="$PROJECT_ROOT/__vector_db"

if [ ! -d "$VECTOR_DB_DIR" ]; then
    echo -e "${BLUE}📁 Creating vector database directory...${NC}"
    mkdir -p "$VECTOR_DB_DIR"
    echo -e "${GREEN}✅ Directory created: $VECTOR_DB_DIR${NC}"
    echo ""
fi

# Chạy container
echo -e "${BLUE}🚀 Starting container '$CONTAINER_NAME'...${NC}"
docker run -d \
  --name "$CONTAINER_NAME" \
  -p 8386:8386 \
  -e MODEL_NAME=google/siglip-base-patch16-224 \
  -e DEVICE=cpu \
  -e VECTOR_DB_PATH=__vector_db \
  -e HOST=0.0.0.0 \
  -e PORT=8386 \
  -e MAX_IMAGE_SIZE_MB=10 \
  -v "$VECTOR_DB_DIR:/app/__vector_db" \
  --restart unless-stopped \
  "$IMAGE_NAME"

echo ""
echo -e "${GREEN}✅ Container started successfully!${NC}"
echo ""
echo -e "${BLUE}📊 Container Information:${NC}"
echo "   Container name: $CONTAINER_NAME"
echo "   Image: $IMAGE_NAME"
echo "   Port: 8386"
echo "   Vector DB: $VECTOR_DB_DIR (mounted to /app/__vector_db)"
echo ""
echo -e "${BLUE}🔍 Useful commands:${NC}"
echo "   View logs:     ${GREEN}docker logs -f $CONTAINER_NAME${NC}"
echo "   Stop:          ${GREEN}docker stop $CONTAINER_NAME${NC}"
echo "   Start:         ${GREEN}docker start $CONTAINER_NAME${NC}"
echo "   Remove:        ${GREEN}docker rm -f $CONTAINER_NAME${NC}"
echo ""
echo -e "${BLUE}🌐 API Endpoints:${NC}"
echo "   Health check:  ${GREEN}http://localhost:8386/health${NC}"
echo "   API docs:      ${GREEN}http://localhost:8386/docs${NC}"
echo ""
echo -e "${GREEN}🎉 Setup completed! Your API is running at http://localhost:8386${NC}"

