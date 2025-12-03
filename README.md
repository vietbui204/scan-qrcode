# Ứng Dụng Phát Hiện và Giải Mã QR Code

Ứng dụng Desktop cho Windows để phát hiện, cắt và giải mã QR code từ ảnh hoặc camera sử dụng các kỹ thuật xử lý ảnh (Sobel, Hough Transform).

## Tính Năng

- ✅ Nhập ảnh từ file hoặc chụp từ camera
- ✅ Tiền xử lý ảnh tự động
- ✅ Phát hiện biên sử dụng Sobel operator
- ✅ Phát hiện vùng QR code bằng Hough Transform
- ✅ Cắt và hiệu chỉnh vùng QR code
- ✅ Giải mã nội dung QR code
- ✅ Hiển thị từng bước xử lý trên giao diện
- ✅ Lưu kết quả (ảnh + text)

## Yêu Cầu Hệ Thống

- Windows 10/11
- Python 3.8 trở lên
- Webcam (nếu sử dụng chức năng camera)

## Cài Đặt

### 1. Clone hoặc tải dự án

```bash
cd Desktop/Scan-qrCode
```

### 2. Tạo môi trường ảo (khuyến nghị)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Cài đặt thư viện

```bash
pip install -r requirements.txt
```

## Sử Dụng

### Chạy ứng dụng

```bash
python main.py
```

### Hướng dẫn sử dụng

1. **Mở ảnh**: Click nút "Mở Ảnh" để chọn file ảnh chứa QR code
2. **Chụp từ camera**: Click nút "Camera" để chụp ảnh từ webcam
3. **Xử lý**: Click nút "Xử Lý" để bắt đầu phát hiện và giải mã QR code
4. **Xem kết quả**: 
   - Ảnh tiền xử lý (grayscale, blur, threshold)
   - Ảnh phát hiện biên (Sobel)
   - Vùng QR đã cắt
   - Nội dung QR đã giải mã
5. **Lưu kết quả**: Click nút "Lưu Kết Quả" để lưu ảnh và text vào thư mục `output/`

## Cấu Trúc Dự Án

```
Scan-qrCode/
├── main.py                 # Entry point
├── main_window.py          # GUI chính
├── camera_dialog.py        # Dialog camera
├── qr_processor.py         # Xử lý ảnh và QR
├── file_handler.py         # Xử lý file I/O
├── requirements.txt        # Dependencies
├── README.md              # Documentation
└── output/                # Kết quả (tự động tạo)
```

## Troubleshooting

### Lỗi: "No module named 'cv2'"
```bash
pip install opencv-python opencv-contrib-python
```

### Lỗi: "No module named 'PyQt5'"
```bash
pip install PyQt5
```

### Camera không hoạt động
- Kiểm tra webcam đã được kết nối
- Đảm bảo không có ứng dụng nào khác đang sử dụng camera
- Thử khởi động lại ứng dụng

### Không phát hiện được QR code
- Đảm bảo QR code rõ nét, không bị mờ
- QR code nên chiếm ít nhất 20% diện tích ảnh
- Thử với ảnh có độ tương phản cao hơn

## Công Nghệ Sử Dụng

- **PyQt5**: Framework GUI
- **OpenCV**: Xử lý ảnh và phát hiện QR
- **NumPy**: Xử lý mảng số
- **Pillow**: Xử lý ảnh bổ sung

## Tác Giả

người phát triển: Duck Việt
hỗ trợ: claude 4.5 sonnet, antigravity ai assistant
