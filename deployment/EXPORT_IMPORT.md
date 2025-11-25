# 📦 Hướng dẫn Đóng gói và Chia sẻ Docker Image

Hướng dẫn chi tiết để đóng gói Docker image thành file và chia sẻ với người khác.

## 🎯 Mục đích

Khi bạn muốn chia sẻ ứng dụng Semantic Image Retrieval API với bạn bè hoặc deploy mà không cần:
- Chia sẻ source code
- Yêu cầu người nhận build lại image
- Cần internet để pull image từ Docker Hub

## 📋 Yêu cầu

- Docker đã được cài đặt và đang chạy
- Đã build Docker image thành công (hoặc script sẽ tự động build)

## 🚀 Cách 1: Sử dụng Script (Khuyên dùng)

### Bước 1: Export Image thành file tar

Từ thư mục root của project:

```bash
# Sử dụng Makefile (khuyên dùng)
make export-image

# Hoặc chạy script trực tiếp
chmod +x deployment/export-image.sh
./deployment/export-image.sh
```

Script sẽ:
1. Kiểm tra image có tồn tại không (nếu không sẽ tự động build)
2. Export image thành file `semantic-image-retrieval-api.tar`
3. Hiển thị kích thước file và hướng dẫn tiếp theo

### Bước 2: Nén file (Tùy chọn nhưng khuyên dùng)

File tar thường khá lớn (có thể vài GB). Nên nén lại để dễ chia sẻ:

```bash
gzip semantic-image-retrieval-api.tar
```

File sau khi nén sẽ là: `semantic-image-retrieval-api.tar.gz` (thường nhỏ hơn 50-70%)

### Bước 3: Chia sẻ file

Bạn có thể chia sẻ file `.tar` hoặc `.tar.gz` qua:
- USB drive
- Cloud storage (Google Drive, Dropbox, OneDrive)
- File sharing service
- Email (nếu file nhỏ)

## 📥 Cách Import và Chạy (Dành cho người nhận)

### Bước 1: Nhận file tar từ bạn

Đảm bảo bạn có file `semantic-image-retrieval-api.tar` hoặc `semantic-image-retrieval-api.tar.gz`

### Bước 2: Giải nén (nếu file đã được nén)

```bash
gunzip semantic-image-retrieval-api.tar.gz
```

### Bước 3: Import và chạy

**Sử dụng Makefile:**

```bash
# Copy file vào thư mục deployment
cp semantic-image-retrieval-api.tar deployment/

# Import và chạy
cd deployment
make import-image FILE=../semantic-image-retrieval-api.tar
```

**Hoặc sử dụng script trực tiếp:**

```bash
chmod +x deployment/import-image.sh
./deployment/import-image.sh semantic-image-retrieval-api.tar
```

Script sẽ:
1. Import image vào Docker
2. Tự động chạy container với cấu hình mặc định
3. Hiển thị thông tin container và cách sử dụng

### Bước 4: Kiểm tra API đang chạy

```bash
# Health check
curl http://localhost:8386/health

# Hoặc mở trình duyệt
# API docs: http://localhost:8386/docs
```

## 🔧 Cách 2: Sử dụng Docker Commands trực tiếp

### Export Image

```bash
# Build image (nếu chưa build)
docker build -f deployment/Dockerfile -t semantic-image-retrieval-api:latest .

# Export image
docker save semantic-image-retrieval-api:latest -o semantic-image-retrieval-api.tar

# Nén (tùy chọn)
gzip semantic-image-retrieval-api.tar
```

### Import và Chạy

```bash
# Giải nén (nếu đã nén)
gunzip semantic-image-retrieval-api.tar.gz

# Tạo folder __vector_db nếu chưa tồn tại
mkdir -p __vector_db

# Import image
docker load -i semantic-image-retrieval-api.tar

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
  --restart unless-stopped \
  semantic-image-retrieval-api:latest
```

## 📊 Kích thước File

- **Image gốc**: Thường 2-4 GB (tùy thuộc vào model và dependencies)
- **Sau khi nén**: Thường 1-2 GB (giảm 50-70%)

## ⚙️ Tùy chỉnh

### Export với tên image và file tùy chỉnh

```bash
# Sử dụng Makefile
make export-image-custom IMAGE=my-image:v1.0 OUTPUT=my-api.tar

# Hoặc script trực tiếp
./deployment/export-image.sh my-image:v1.0 my-api.tar
```

### Import với tên container tùy chỉnh

```bash
./deployment/import-image.sh semantic-image-retrieval-api.tar my-custom-container-name
```

## 🔍 Kiểm tra và Debug

### Xem logs container

```bash
docker logs -f semantic-image-retrieval-api
```

### Vào trong container

```bash
docker exec -it semantic-image-retrieval-api bash
```

### Kiểm tra image đã import

```bash
docker images | grep semantic-image-retrieval-api
```

### Kiểm tra container đang chạy

```bash
docker ps | grep semantic-image-retrieval-api
```

## 🐛 Troubleshooting

### Lỗi: "Docker is not running"

**Giải pháp**: Khởi động Docker Desktop hoặc Docker daemon

### Lỗi: "Image not found" khi export

**Giải pháp**: Script sẽ tự động build image. Hoặc build thủ công:
```bash
docker build -f deployment/Dockerfile -t semantic-image-retrieval-api:latest .
```

### Lỗi: "Container already exists" khi import

**Giải pháp**: Script sẽ hỏi bạn có muốn xóa container cũ không. Hoặc xóa thủ công:
```bash
docker stop semantic-image-retrieval-api
docker rm semantic-image-retrieval-api
```

### File quá lớn để chia sẻ

**Giải pháp**: 
1. Nén file bằng gzip (giảm 50-70%)
2. Chia nhỏ file bằng `split`:
   ```bash
   split -b 500M semantic-image-retrieval-api.tar.gz semantic-image-retrieval-api.tar.gz.part
   ```
3. Ghép lại:
   ```bash
   cat semantic-image-retrieval-api.tar.gz.part* > semantic-image-retrieval-api.tar.gz
   ```

### Port 8386 đã được sử dụng

**Giải pháp**: Thay đổi port khi chạy container:
```bash
docker run -d \
  --name semantic-image-retrieval-api \
  -p 8387:8386 \  # Đổi port host thành 8387
  ...
```

## 📝 Lưu ý quan trọng

1. **Vector data**: Vector data được lưu tại folder `__vector_db` ở thư mục root của project (được mount từ host vào container). Data sẽ được persist ngay cả khi container bị xóa.

2. **Model weights**: Model sẽ tự động download lần đầu tiên khi container chạy (nếu chưa có trong image).

3. **Environment variables**: Có thể thay đổi các biến môi trường khi chạy container (DEVICE, PORT, etc.)

4. **Volume mount**: Folder `__vector_db` được mount tự động để bạn có thể dễ dàng quản lý vector data từ host machine.

## 🎯 Workflow Hoàn chỉnh

### Người gửi (Bạn):

```bash
# 1. Build và export
make export-image

# 2. Nén file
gzip semantic-image-retrieval-api.tar

# 3. Chia sẻ file semantic-image-retrieval-api.tar.gz
```

### Người nhận (Bạn của bạn):

```bash
# 1. Nhận file và giải nén
gunzip semantic-image-retrieval-api.tar.gz

# 2. Import và chạy
make import-image FILE=semantic-image-retrieval-api.tar

# 3. Kiểm tra
curl http://localhost:8386/health
```

## 📚 Tài liệu tham khảo

- [Docker save documentation](https://docs.docker.com/engine/reference/commandline/save/)
- [Docker load documentation](https://docs.docker.com/engine/reference/commandline/load/)
- [Docker export/import best practices](https://docs.docker.com/engine/reference/commandline/save/)

