# 🏛️ HỆ THỐNG MÔ PHỎNG QUY HOẠCH KHÍ HẬU HÀ NỘI (VNU CLIMATE INTELLIGENCE)

Hệ thống đánh giá thực chứng quy hoạch đô thị sinh thái kết hợp Học máy (ML), Hệ chuyên gia (VNU Expert Engine) và các chỉ số vệ tinh khí hậu toàn cầu theo tiêu chuẩn Liên Hợp Quốc (UN SDGs) và IPCC.

---

## 📂 CẤU TRÚC THƯ MỤC DỰ ÁN

```text
Hanoi Climate Intelligence/
├── .vscode/
│   └── launch.json            # Cấu hình khởi chạy Debug F5 trong VS Code
├── .venv/                     # Môi trường ảo Python chứa thư viện (tự động tạo)
├── hanoi_ai/                  # Phân hệ AI & Cấu phần Khoa học ĐHQGHN
│   ├── data/
│   │   └── zones.json         # Cơ sở dữ liệu các phân vùng quy hoạch con
│   ├── assessor.py            # Đánh giá phủ xanh
│   ├── global_connectors.py   # Kết nối Copernicus, Landsat, WMO
│   ├── optimizer.py           # Thuật toán tối ưu hóa (kết hợp Python/C++)
│   ├── registry.py            # Quản lý & tra cứu vùng
│   ├── spatial_repo.py        # Thư viện mô phỏng không gian địa lý (PostGIS)
│   ├── standards.py           # Định mức kinh tế sinh thái & loại cây
│   └── verifier.py            # Thẩm định khoa học kết quả (Refinement loop)
├── static/                    # Giao diện người dùng (Frontend Web Assets)
│   ├── leaflet/               # Thư viện bản đồ Leaflet.js ngoại tuyến
│   ├── chart.js               # Biểu đồ SDGs
│   ├── index.html             # Trang giao diện chính của hệ thống
│   ├── main.js                # Logic tương tác và đọc luồng chat SSE
│   └── style.css              # Giao diện và hiệu ứng kính mờ (Glassmorphism)
├── server.py                  # FastAPI Backend Server (Cổng 8501)
├── app.py                     # Streamlit Dashboard (Ứng dụng phụ)
├── setup_and_run.bat          # Tập lệnh 1-Click tự động hóa cấu hình & khởi chạy
└── requirements.txt           # Danh sách các thư viện cần thiết
```

---

## 🚀 HƯỚNG DẪN KHỞI CHẠY NHANH CHÓNG

### Phương án 1: Chạy 1-Click bằng Tệp Batch (Khuyên dùng)
1. Mở thư mục dự án `c:\APP AI` trên máy tính.
2. Nhấp đúp chuột vào tệp **`setup_and_run.bat`**.
3. Hệ thống sẽ tự động thực hiện:
   - Tạo môi trường ảo `.venv` (nếu chưa có).
   - Cài đặt các thư viện từ `requirements.txt`.
   - Thực hiện kiểm tra chẩn đoán hệ thống (Preflight checks).
   - Khởi động máy chủ API tại `http://localhost:8501` và **tự động mở trình duyệt web hiển thị giao diện**.

---

## 💻 HƯỚNG DẪN CẤU HÌNH & CHẠY TRÊN VS CODE

Để làm việc hoặc gỡ lỗi dự án một cách chính xác trong môi trường VS Code, hãy làm theo các bước sau:

### Bước 1: Mở dự án trong VS Code
* Mở VS Code, nhấn `Ctrl + O` (hoặc vào **File > Open Folder**) và chọn thư mục **`c:\APP AI`**.

### Bước 2: Chạy máy chủ bằng Phím tắt (F5)
* Nhấn phím **`F5`** trên bàn phím (hoặc chọn tab **Run and Debug** ở thanh bên trái và nhấp nút màu xanh **"Khởi chạy Đô thị Xanh VNU"**).
* Dự án sẽ tự động khởi động máy chủ FastAPI qua môi trường ảo Python trong thiết bị.
* Trình duyệt web mặc định sẽ **tự động mở trang `http://localhost:8501`** ngay khi máy chủ sẵn sàng.

---

## 🔑 HƯỚNG DẪN SỬ DỤNG AI & CHẾ ĐỘ NGOẠI TUYẾN (OFFLINE)

* **Không cần Tài khoản/Mật khẩu đăng nhập**: Ứng dụng chạy hoàn toàn nội bộ. Bạn không cần tài khoản hay mật khẩu nào để truy cập giao diện.
* **Chế độ Ngoại tuyến (Local Fallback AI)**: Nếu bạn không nhập API Key, hệ thống sẽ tự động sử dụng **Bộ máy AI Fallback thực chứng**. AI sẽ trả về các báo cáo khoa học (VNU Policy Brief) sinh động dựa theo đúng số liệu trượt slider và tên các vùng con thuộc quận bạn chọn trên bản đồ.
* **Chế độ Trực tuyến (Gemini API Key)**: 
  * Nếu bạn muốn trải nghiệm AI tạo sinh thực tế từ Google, hãy dán API Key của bạn vào ô **🔑 Gemini API Key** ở góc trên cùng bên phải giao diện.
  * *Chú ý:* Ô này có dạng ẩn ký tự (password) để bảo vệ khóa của bạn không bị lộ trên màn hình, **đây không phải là ô mật khẩu đăng nhập của ứng dụng**.

---

## 🏆 CÁC TÍNH NĂNG CHÍNH ĐÃ ĐỒNG BỘ
1. **Bản đồ GIS & Sliders**: Liên kết chặt chẽ với các chỉ số thích ứng khí hậu (CRI), kiểm toán SDGs và ma trận rủi ro IPCC 5x5.
2. **Hành lang sinh thái & Đô thị bọt biển**: Khả năng phân bổ chỉ tiêu xanh xuống các vùng con tự động và lưu trữ dữ liệu thời gian thực.
3. **Cố vấn sức khỏe cá nhân & Nhà ống**: Gợi ý các quận phù hợp với 4 hồ sơ sức khỏe và chỉ dẫn cải tiến thông gió nhà ống đặc thù Hà Nội.
