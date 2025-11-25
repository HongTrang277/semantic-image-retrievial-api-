# 🐳 Hướng dẫn dựng và chạy ứng dụng với Docker

Hướng dẫn chi tiết để build và chạy Semantic Image Retrieval API bằng Docker.

## 📋 Yêu cầu

- Docker Engine 20.10+
- Docker Compose 2.0+ (nếu dùng docker-compose)
- Make (optional, nhưng khuyên dùng)

## ⚡ Quick Start với Makefile (Khuyên dùng)

Nếu bạn có Makefile, sử dụng các lệnh sau:

```bash
# Xem tất cả lệnh có sẵn
make help

# Quick start: build, start và check health
make quick-start

# Các lệnh thường dùng:
make build      # Build Docker image
make start      # Khởi động containers
make logs       # Xem logs
make health     # Kiểm tra health
make stop       # Dừng containers
```

Xem thêm tại [Makefile](../Makefile) hoặc chạy `make help`.

## 🚀 Cách 1: Sử dụng Docker Compose (Khuyên dùng)

### Bước 1: Di chuyển vào thư mục deployment

```bash
cd deployment
```

### Bước 2: Build và chạy container

```bash
# Build và chạy container
docker-compose up --build

# Hoặc chạy ở background (detached mode)
docker-compose up -d --build
```

### Bước 3: Kiểm tra container đang chạy

```bash
# Xem logs
docker-compose logs -f

# Kiểm tra trạng thái
docker-compose ps
```

### Bước 4: Test API

```bash
# Health check
curl http://localhost:8386/health

# Xem API documentation
# Mở trình duyệt: http://localhost:8386/docs
```

### Dừng container

```bash
# Dừng container
docker-compose down

# Dừng và xóa volumes (xóa dữ liệu vectors)
docker-compose down -v
```

## 🔧 Cách 2: Sử dụng Docker trực tiếp

### Bước 1: Build Docker image

```bash
# Từ thư mục root của project
docker build -f deployment/Dockerfile -t semantic-image-retrieval-api:latest .
```

### Bước 2: Chạy container

```bash
# Tạo folder __vector_db nếu chưa tồn tại
mkdir -p __vector_db

# Chạy container với volume mount
docker run -d \
  --name semantic-image-retrieval-api \
  -p 8386:8386 \
  -e MODEL_NAME=google/siglip-base-patch16-224 \
  -e DEVICE=cpu \
  -e VECTOR_DB_PATH=__vector_db \
  -e HOST=0.0.0.0 \
  -e PORT=8386 \
  -e MAX_IMAGE_SIZE_MB=10 \
  -v $(pwd)/__vector_db:/app/__vector_db \
  semantic-image-retrieval-api:latest
```

### Bước 3: Kiểm tra container

```bash
# Xem logs
docker logs -f semantic-image-retrieval-api

# Kiểm tra trạng thái
docker ps | grep semantic-image-retrieval-api
```

### Dừng và xóa container

```bash
# Dừng container
docker stop semantic-image-retrieval-api

# Xóa container
docker rm semantic-image-retrieval-api

# Xóa image (nếu cần)
docker rmi semantic-image-retrieval-api:latest
```

## ⚙️ Cấu hình

### Environment Variables

Các biến môi trường có thể cấu hình trong `docker-compose.yml` hoặc khi chạy `docker run`:

| Biến | Mô tả | Mặc định |
|------|-------|----------|
| `MODEL_NAME` | Tên model SigLIP | `google/siglip-base-patch16-224` |
| `DEVICE` | Device để chạy model (`cpu` hoặc `cuda`) | `cpu` |
| `VECTOR_DB_PATH` | Đường dẫn lưu vector database | `__vector_db` |
| `HOST` | Host để bind API | `0.0.0.0` |
| `PORT` | Port để chạy API | `8386` |
| `MAX_IMAGE_SIZE_MB` | Kích thước ảnh tối đa (MB) | `10` |

### Volumes

- `../app:/app/app`: Mount source code (chỉ khi development, không khuyên dùng cho production)
- `../__vector_db:/app/__vector_db`: Mount thư mục vector database từ host vào container để dễ quản lý và persist data
  - Vector data được lưu tại folder `__vector_db` ở thư mục root của project
  - Folder này sẽ tự động được tạo nếu chưa tồn tại

## 🔍 Kiểm tra và Debug

### Xem logs real-time

```bash
# Với docker-compose
docker-compose logs -f api

# Với docker
docker logs -f semantic-image-retrieval-api
```

### Vào trong container

```bash
# Với docker-compose
docker-compose exec api bash

# Với docker
docker exec -it semantic-image-retrieval-api bash
```

### Kiểm tra API đang chạy

```bash
# Health check
curl http://localhost:8386/health

# Test extract endpoint
curl -X POST "http://localhost:8386/extract" \
  -F "user_id=test_user" \
  -F "image_id=test_img" \
  -F "file=@path/to/image.jpg"
```

## 📊 Thông tin về Workers

API được cấu hình chạy với **4 workers** để xử lý nhiều request đồng thời:

- Mỗi worker là một process độc lập
- Model được load trong mỗi worker (sử dụng singleton pattern)
- Port: **8386**
- Workers: **4**

### Tối ưu số lượng workers

Số lượng workers tối ưu phụ thuộc vào:
- Số CPU cores: Thường là `(2 * CPU cores) + 1`
- RAM available: Mỗi worker cần ~2-4GB RAM (tùy model)
- GPU: Nếu dùng GPU, có thể giảm số workers

Để thay đổi số workers, sửa trong `Dockerfile`:

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8386", "--workers", "4"]
```

## 🐛 Troubleshooting

### Container không start

```bash
# Kiểm tra logs
docker-compose logs api

# Kiểm tra port đã được sử dụng chưa
netstat -tulpn | grep 8386
# hoặc
lsof -i :8386
```

### Out of memory

```bash
# Giảm số workers trong Dockerfile
# Hoặc tăng memory limit cho Docker
```

### Model download chậm

Model sẽ tự động download lần đầu tiên. Để tăng tốc:
- Sử dụng HuggingFace mirror
- Pre-download model vào image

### Port conflict

Nếu port 8386 đã được sử dụng, thay đổi trong `docker-compose.yml`:

```yaml
ports:
  - "8387:8386"  # Host port:Container port
```

## 📝 Production Deployment

### Khuyến nghị cho production:

1. **Sử dụng reverse proxy** (Nginx, Traefik) phía trước
2. **Health checks** đã được tích hợp sẵn tại `/health`
3. **Resource limits**: Thêm limits trong docker-compose.yml:

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
        reservations:
          cpus: '2'
          memory: 4G
```

4. **Logging**: Cấu hình logging driver
5. **Monitoring**: Thêm monitoring tools (Prometheus, Grafana)

## 🔄 Update và Rebuild

### Khi nào cần rebuild?

**❌ KHÔNG CẦN rebuild** khi chỉ update code logic trong `app/`:
- Code được mount trực tiếp qua volume: `../app:/app/app`
- Chỉ cần **restart** container để load code mới

```bash
# Chỉ restart (nhanh hơn)
make restart
# hoặc
cd deployment && docker-compose restart
```

**✅ CẦN rebuild** khi:
- Thay đổi `requirements.txt` (thêm/xóa dependencies)
- Thay đổi `Dockerfile`
- Thay đổi cấu hình build

```bash
# Rebuild và restart
make rebuild
# hoặc
cd deployment && docker-compose up -d --build
```

### Workflow update code

```bash
# 1. Update code trong app/
# 2. Restart container (không cần rebuild)
make restart

# 3. Kiểm tra logs
make logs

# 4. Test API
make health
```

### Workflow update dependencies

```bash
# 1. Update requirements.txt
# 2. Rebuild image (cần rebuild)
make rebuild

# 3. Kiểm tra
make health
```

## 📚 Tài liệu tham khảo

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn Workers](https://www.uvicorn.org/deployment/)
- [Docker Documentation](https://docs.docker.com/)

