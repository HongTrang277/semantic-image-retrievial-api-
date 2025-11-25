#!/bin/bash

# Script để export Docker image thành file tar để chia sẻ
# Usage: ./export-image.sh [image-name] [output-file]

set -e

# Màu sắc cho output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Tên image mặc định
IMAGE_NAME="${1:-semantic-image-retrieval-api:latest}"
OUTPUT_FILE="${2:-semantic-image-retrieval-api.tar}"

echo -e "${BLUE}🐳 Docker Image Export Script${NC}"
echo ""

# Kiểm tra Docker có chạy không
if ! docker info > /dev/null 2>&1; then
    echo -e "${YELLOW}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Kiểm tra image có tồn tại không
if ! docker image inspect "$IMAGE_NAME" > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Image '$IMAGE_NAME' not found. Building it first...${NC}"
    echo ""
    cd ..
    docker build -f deployment/Dockerfile -t "$IMAGE_NAME" .
    cd deployment
    echo ""
fi

# Export image
echo -e "${BLUE}📦 Exporting image '$IMAGE_NAME' to '$OUTPUT_FILE'...${NC}"
docker save "$IMAGE_NAME" -o "$OUTPUT_FILE"

# Kiểm tra file đã được tạo
if [ -f "$OUTPUT_FILE" ]; then
    FILE_SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
    echo -e "${GREEN}✅ Export completed successfully!${NC}"
    echo ""
    echo -e "📁 Output file: ${BLUE}$(pwd)/$OUTPUT_FILE${NC}"
    echo -e "📊 File size: ${BLUE}$FILE_SIZE${NC}"
    echo ""
    echo -e "${YELLOW}💡 Next steps:${NC}"
    echo "   1. Compress the file (optional but recommended):"
    echo "      ${BLUE}gzip $OUTPUT_FILE${NC}"
    echo "      This will create: ${BLUE}$OUTPUT_FILE.gz${NC}"
    echo ""
    echo "   2. Share the file with your friend"
    echo ""
    echo "   3. Your friend can import and run using:"
    echo "      ${BLUE}./deployment/import-image.sh $OUTPUT_FILE${NC}"
else
    echo -e "${YELLOW}❌ Export failed!${NC}"
    exit 1
fi

