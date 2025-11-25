# 🚀 QUICKSTART - Bắt đầu trong 5 phút

Hướng dẫn nhanh để chạy API và test ngay.

## ⚡ Cách 1: Chạy nhanh với script (Khuyên dùng)

```bash
# Chạy script này sẽ tự động setup và start API
./run.sh
```

Script sẽ tự động:
- ✅ Tạo virtual environment
- ✅ Cài đặt dependencies
- ✅ Tạo folder __vector_db
- ✅ Tạo file .env
- ✅ Khởi động API

## 🔧 Cách 2: Setup thủ công

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Tạo folder lưu vectors
mkdir -p __vector_db

# 3. Chạy API
uvicorn app.main:app --reload
```

## 🧪 Test API

### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

### Test 2: Extract features từ ảnh

```bash
curl -X POST "http://localhost:8000/extract" \
  -F "user_id=user123" \
  -F "image_id=img001" \
  -F "file=@path/to/your/image.jpg"
```

**Hoặc với Python:**

```python
import requests

with open('your_image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/extract',
        data={'user_id': 'user123', 'image_id': 'img001'},
        files={'file': f}
    )
print(response.json())
```

### Test 3: Search ảnh

```bash
curl -X POST "http://localhost:8000/search" \
  -F "user_id=user123" \
  -F "query=a cute cat" \
  -F "top_k=5"
```

**Hoặc với Python:**

```python
import requests

response = requests.post(
    'http://localhost:8000/search',
    data={
        'user_id': 'user123',
        'query': 'a cute cat',
        'top_k': 5
    }
)
print(response.json())
```

## 🎯 Test với Script có sẵn

### Option 1: Script test đơn giản

```bash
python test_api.py path/to/your/image.jpg
```

### Option 2: Script examples tương tác

```bash
python example_usage.py
```

Script này có menu tương tác với nhiều ví dụ:
- Extract single image
- Extract multiple images
- Search với queries
- List vectors
- Multiple searches

## 📚 API Documentation

Sau khi start API, truy cập:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Đây là interactive documentation, bạn có thể test trực tiếp trên web.

## 🐳 Chạy với Docker

```bash
# Build và chạy
docker-compose up --build

# Hoặc build riêng
docker build -t semantic-api .
docker run -p 8000:8000 semantic-api
```

## 🔍 Workflow thực tế

### 1. Upload nhiều ảnh của bạn

```bash
# Upload từng ảnh
for img in my_photos/*.jpg; do
    curl -X POST "http://localhost:8000/extract" \
      -F "user_id=my_user" \
      -F "image_id=$(basename $img .jpg)" \
      -F "file=@$img"
done
```

### 2. Tìm kiếm ảnh

```bash
# Tìm ảnh về mèo
curl -X POST "http://localhost:8000/search" \
  -F "user_id=my_user" \
  -F "query=cat" \
  -F "top_k=10"

# Tìm ảnh phong cảnh
curl -X POST "http://localhost:8000/search" \
  -F "user_id=my_user" \
  -F "query=beautiful landscape" \
  -F "top_k=10"

# Tìm ảnh đồ ăn
curl -X POST "http://localhost:8000/search" \
  -F "user_id=my_user" \
  -F "query=delicious food" \
  -F "top_k=10"
```

### 3. Kiểm tra vectors đã lưu

```bash
curl http://localhost:8000/vectors/my_user
```

## ⚙️ Configuration

Chỉnh sửa file `.env`:

```env
# Sử dụng GPU (nếu có)
DEVICE=cuda

# Hoặc chỉ dùng CPU
DEVICE=cpu

# Thay đổi port
PORT=8080

# Tăng max file size
MAX_IMAGE_SIZE_MB=20
```

## 🐛 Troubleshooting

### Lỗi: Cannot import app.main

```bash
# Đảm bảo đang ở thư mục gốc của project
cd /path/to/semantic-image-retrieval-api
```

### Lỗi: Model download chậm

- Model SigLIP (~400MB) sẽ tự động download lần đầu
- Đợi khoảng 2-5 phút tùy tốc độ mạng
- Model sẽ cache tại `~/.cache/huggingface/`

### Lỗi: Out of memory

```bash
# Chuyển sang CPU mode trong .env
DEVICE=cpu
```

### Lỗi: Port 8000 already in use

```bash
# Thay đổi port trong .env
PORT=8080

# Hoặc chạy trực tiếp với port khác
uvicorn app.main:app --port 8080
```

## 📊 Hiệu năng

**Với CPU (Intel i5/i7):**
- Extract: ~200-500ms per image
- Search: ~50-200ms (depends on số lượng images)

**Với GPU (NVIDIA RTX):**
- Extract: ~50-100ms per image
- Search: ~20-50ms

## 🎉 Next Steps

Sau khi chạy thành công:

1. ✅ Đọc [README.md](README.md) để hiểu chi tiết API
2. ✅ Xem [API docs](http://localhost:8000/docs) để explore endpoints
3. ✅ Chạy [example_usage.py](example_usage.py) để xem các use cases
4. ✅ Tích hợp vào ứng dụng của bạn

## 💡 Tips

- **Multi-user**: Mỗi user có namespace riêng (user_id)
- **Image ID**: Nên dùng tên file hoặc unique ID
- **Query tiếng Việt**: SigLIP support tiếng Việt! Thử "con mèo dễ thương"
- **Best queries**: Mô tả cụ thể, rõ ràng (good: "orange cat sitting on sofa", bad: "thing")

## 🆘 Cần trợ giúp?

- Kiểm tra logs khi chạy API
- Test với `/health` endpoint trước
- Đọc error messages trong response JSON
- Kiểm tra file size không quá 10MB (mặc định)

---

**Happy searching! 🎯**

