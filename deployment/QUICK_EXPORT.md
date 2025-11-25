# ⚡ Quick Guide: Export và Import Docker Image

## 🚀 Export Image (Người gửi)

```bash
# Từ thư mục root của project
make export-image

# Nén file (khuyên dùng - giảm 50-70% kích thước)
gzip semantic-image-retrieval-api.tar

# Chia sẻ file: semantic-image-retrieval-api.tar.gz
```

## 📥 Import và Chạy (Người nhận)

```bash
# Giải nén (nếu đã nén)
gunzip semantic-image-retrieval-api.tar.gz

# Import và chạy
make import-image FILE=semantic-image-retrieval-api.tar

# Kiểm tra
curl http://localhost:8386/health
```

## 📋 Checklist

### Trước khi export:
- [ ] Đã build image thành công
- [ ] Đã test API hoạt động đúng
- [ ] Đã kiểm tra kích thước file (có thể rất lớn)

### Sau khi export:
- [ ] Đã nén file bằng gzip
- [ ] Đã kiểm tra file có thể giải nén được
- [ ] Đã chia sẻ file với người nhận

### Người nhận:
- [ ] Đã cài đặt Docker
- [ ] Đã giải nén file (nếu cần)
- [ ] Đã import và chạy thành công
- [ ] Đã test API hoạt động

## 💡 Tips

1. **File quá lớn?** Nén bằng gzip sẽ giảm 50-70% kích thước
2. **Chia sẻ qua đâu?** USB, Google Drive, Dropbox, hoặc chia nhỏ file
3. **Port conflict?** Đổi port trong lệnh docker run: `-p 8387:8386`

Xem hướng dẫn chi tiết tại: [EXPORT_IMPORT.md](EXPORT_IMPORT.md)

