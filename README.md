# 🔍 Semantic Image Retrieval API

API tìm kiếm ảnh theo ngữ nghĩa sử dụng **SigLIP model** từ Google.

## ✨ Tính năng

- **Extract**: Trích xuất đặc trưng từ ảnh và lưu thành vector
- **Search**: Tìm kiếm ảnh tương đồng bằng text query
- **Fast**: Sử dụng cosine similarity với normalized vectors
- **Simple**: Không cần database phức tạp, chỉ lưu file `.npy`

## 🚀 Cài đặt và chạy

### Cách 1: Sử dụng Makefile (Khuyên dùng) ⭐

Makefile cung cấp các lệnh tiện lợi để quản lý ứng dụng:

```bash
# Xem tất cả các lệnh có sẵn
make help

# Quick start: build, start và check health
make quick-start

# Hoặc từng bước:
make build      # Build Docker image
make start      # Khởi động containers (background - detached mode)
make up         # Khởi động containers (foreground - xem logs trực tiếp)
make logs       # Xem logs (chỉ dùng khi chạy với make start)
make health     # Kiểm tra health
make test       # Test API endpoints
make stop       # Dừng containers
make restart    # Restart containers
make shell      # Vào trong container
make clean      # Dọn dẹp containers và volumes
```

**Xem tất cả lệnh:** `make help`

### Cách 2: Chạy trực tiếp với Python

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Tạo folder lưu vectors
mkdir __vector_db

# 3. Chạy API
uvicorn app.main:app --host 0.0.0.0 --port 8386 --reload

# Hoặc chạy với 4 workers (production)
uvicorn app.main:app --host 0.0.0.0 --port 8386 --workers 1
```

### Cách 3: Chạy với Docker

Xem hướng dẫn chi tiết tại [deployment/DOCKER.md](deployment/DOCKER.md)

**Quick start:**

```bash
# Di chuyển vào thư mục deployment
cd deployment

# Build và chạy với docker-compose
docker-compose up --build

# API sẽ chạy tại http://localhost:8386 với 4 workers
```

**Hoặc chạy trực tiếp với Docker:**

```bash
cd deployment
docker build -t semantic-image-api .
# Tạo folder __vector_db nếu chưa tồn tại
mkdir -p ../__vector_db
docker run -d -p 8386:8386 \
  -v $(pwd)/../__vector_db:/app/__vector_db \
  semantic-image-api
```

### Cách 4: Đóng gói và Chia sẻ Docker Image 📦

Để đóng gói toàn bộ ứng dụng thành file Docker image và chia sẻ với người khác:

**Export image thành file tar:**

```bash
# Sử dụng Makefile (khuyên dùng)
make export-image

# File sẽ được tạo: semantic-image-retrieval-api.tar
# Nén file để giảm kích thước (khuyên dùng):
gzip semantic-image-retrieval-api.tar
```

**Người nhận import và chạy:**

```bash
# Giải nén (nếu đã nén)
gunzip semantic-image-retrieval-api.tar.gz

# Import và chạy
make import-image FILE=semantic-image-retrieval-api.tar
```

**Xem hướng dẫn chi tiết:** [deployment/EXPORT_IMPORT.md](deployment/EXPORT_IMPORT.md)

## 📡 API Endpoints

### 1. **Extract Features** - `/extract`

Trích xuất đặc trưng từ ảnh và lưu vào vector database.

**Request:**
```bash
curl -X POST "http://localhost:8386/extract" \
  -F "user_id=user123" \
  -F "image_id=img001" \
  -F "file=@path/to/your/image.jpg"
```

**Response:**
```json
{
  "success": true,
  "message": "Features extracted successfully",
  "data": {
    "vector_filename": "user123_img001_uuid123.npy",
    "user_id": "user123",
    "image_id": "img001",
    "vector_dimension": 768,
    "processing_time_ms": 123.45
  }
}
```

### 2. **Search Images** - `/search`

Tìm kiếm ảnh tương đồng bằng text query.

**Request:**
```bash
curl -X POST "http://localhost:8386/search" \
  -F "user_id=user123" \
  -F "query=a cute cat sitting on a chair" \
  -F "top_k=5"
```

**Response:**
```json
{
  "success": true,
  "message": "Search completed successfully",
  "data": {
    "query": "a cute cat sitting on a chair",
    "user_id": "user123",
    "total_images": 50,
    "returned_results": 5,
    "results": [
      {
        "image_id": "img001",
        "vector_filename": "user123_img001_uuid123.npy",
        "similarity_score": 0.8954
      },
      {
        "image_id": "img025",
        "vector_filename": "user123_img025_uuid456.npy",
        "similarity_score": 0.8123
      }
    ],
    "processing_time_ms": 45.67
  }
}
```

### 3. **List User Vectors** - `/vectors/{user_id}`

Liệt kê tất cả vectors của một user.

**Request:**
```bash
curl -X GET "http://localhost:8386/vectors/user123"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "user_id": "user123",
    "total_vectors": 50,
    "vectors": [
      {
        "vector_filename": "user123_img001_uuid123.npy",
        "image_id": "img001",
        "uuid": "uuid123"
      }
    ]
  }
}
```

### 4. **Health Check** - `/health`

Kiểm tra trạng thái API.

**Request:**
```bash
curl -X GET "http://localhost:8386/health"
```

**Response:**
```json
{
  "status": "healthy",
  "model_device": "cuda",
  "embedding_dim": 768,
  "vector_db_path": "__vector_db"
}
```

## 🧪 Test thử API

### Python example:

```python
import requests

# 1. Extract features từ ảnh
with open('cat.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8386/extract',
        data={
            'user_id': 'user123',
            'image_id': 'cat001'
        },
        files={'file': f}
    )
    print(response.json())

# 2. Search với text query
response = requests.post(
    'http://localhost:8386/search',
    data={
        'user_id': 'user123',
        'query': 'a cute cat',
        'top_k': 5
    }
)
print(response.json())
```

## 🛠️ Configuration

Chỉnh sửa file `.env`:

```env
# Model Configuration
MODEL_NAME=google/siglip-base-patch16-224
DEVICE=cuda  # or cpu

# Storage
VECTOR_DB_PATH=__vector_db

# API Configuration
HOST=0.0.0.0
PORT=8386
MAX_IMAGE_SIZE_MB=10
```

## 📊 Cấu trúc lưu trữ

```
__vector_db/
├── user123_img001_abc123.npy
├── user123_img002_def456.npy
├── user456_img001_ghi789.npy
└── ...
```

- Format tên file: `{user_id}_{image_id}_{uuid}.npy`
- Mỗi file chứa 1 vector embedding (768 dimensions với SigLIP base)
- Vectors đã được normalized để tính cosine similarity nhanh

## 🎯 Cách hoạt động

1. **Extract**: 
   - Upload ảnh → SigLIP encoder → Vector 768D → Lưu file `.npy`

2. **Search**:
   - Text query → SigLIP encoder → Query vector
   - Load tất cả vectors của user
   - Tính cosine similarity với mỗi vector
   - Sắp xếp và trả về top K kết quả

## 📝 Yêu cầu hệ thống

- Python 3.10+
- RAM: 4GB+ (CPU mode), 8GB+ (GPU mode)
- Disk: 2GB+ (cho model weights)
- GPU (optional): CUDA compatible GPU for faster inference

## 🔧 Troubleshooting

**Lỗi: Out of memory**
- Giảm batch size hoặc chuyển sang CPU mode
- Set `DEVICE=cpu` trong `.env`

**Lỗi: Model download chậm**
- Sử dụng HuggingFace mirror hoặc download model trước
- Set HF_ENDPOINT environment variable

**Lỗi: CUDA not available**
- Install PyTorch with CUDA support
- Hoặc set `DEVICE=cpu`

## 📚 Tech Stack

- **FastAPI**: Web framework
- **SigLIP**: Vision-language model từ Google
- **PyTorch**: Deep learning framework
- **NumPy**: Vector operations
- **Pillow**: Image processing

## 🚀 Next Steps (Optional)

Nếu muốn nâng cấp:
- [ ] Thêm vector database (Qdrant, ChromaDB)
- [ ] Thêm authentication (API key, JWT)
- [ ] Thêm image storage (lưu ảnh gốc)
- [ ] Thêm caching (Redis)
- [ ] Thêm metadata filtering
- [ ] Thêm batch upload
- [ ] Thêm monitoring & logging

## 📄 License

MIT License

## 👨‍💻 Author

Built with ❤️ for fast semantic image retrieval

