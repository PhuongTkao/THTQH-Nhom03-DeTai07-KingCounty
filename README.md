# King County · Market Atlas — phiên bản 5
Bất động sản & Định giá tài sản | Đề tài 7 — Thực hành trực quan hóa dữ liệu

Dashboard Streamlit 2 tab. Dữ liệu giao dịch lịch sử từ 02/05/2014 đến 27/05/2015, không phải mức định giá thị trường hiện tại. Phiên bản 5 tinh chỉnh đầu trang, bộ lọc và KPI trên V4, không thay đổi nội dung phân tích của Notebook bản chốt.

## Chạy trên VS Code
1. Giải nén ZIP vào thư mục riêng. Mở thư mục `KingCounty_Dashboard` chứa `app.py` bằng File > Open Folder.
2. Mở Terminal > New Terminal. Khuyến nghị Python 3.10–3.12.
3. `python -m pip install -r requirements.txt`
4. `python -m streamlit run app.py`
5. Mở Local URL trong Terminal, thường là http://localhost:8501. Dừng bằng Ctrl+C.

Trên macOS/Linux có thể thay `python` bằng `python3`. Không cần tải thêm dữ liệu, chạy lại Notebook hoặc sửa đường dẫn. Bản đồ nền Carto cần Internet; chọn Tọa độ dự phòng khi mạng không ổn định.

## Tổ chức mã nguồn
- `app.py`: hai tab, bốn KPI riêng biệt, bộ lọc chung, đặt lại, tra cứu và lịch sử giao dịch.
- `assets/atlas.css`: typography, bố cục, màu sắc, trạng thái hover/focus và bố cục thích ứng.
- `visualization.py`: 12 hàm dựng biểu đồ Plotly, tính từ dữ liệu sau lọc.
- `analysis.py`: đọc dữ liệu, tính KPI, lọc, tra cứu; giữ nguyên bản trước.
- `preprocessing.py`: tái lập CSV sạch; giữ nguyên bản trước. Chỉ chạy `python preprocessing.py` khi cần tái lập dữ liệu.
- `ui_state.py`: giữ trạng thái 5 bộ lọc độc lập với vòng đời widget khi mở/đóng.
- `test_dashboard.py`: kiểm thử độc lập bằng `python test_dashboard.py`.
- `test_ui_state.py`: kiểm thử trạng thái bằng `python test_ui_state.py`.
- `.streamlit/config.toml`: theme Streamlit.
- `data/`: CSV gốc và CSV sạch, không thay đổi.
- `DESIGN_NOTES.md`: thay đổi thiết kế, ánh xạ biểu đồ và kết quả kiểm thử thực tế.

## Kịch bản demo
- Tab 1: kiểm tra 21.613 giao dịch; trung bình 540.088 USD; trung vị 450.000 USD; đơn giá trung vị 244,64 USD/ft².
- Mở Bộ lọc thị trường, chọn giá 300.000–600.000 USD, diện tích 1.500–2.500 ft², số phòng ngủ 3 và 4. Kết quả dự kiến 5.196 giao dịch. Chuyển Tab 2: cùng dữ liệu sau lọc.
- Dùng nút Vùng phổ biến / Toàn bộ dữ liệu trên histogram và scatter. Chọn chú giải scatter đa biến để ẩn/hiện nhóm.
- Tab 2: nhập ID hoặc dùng ID ví dụ. Chọn lần giao dịch, kiểm tra hồ sơ và mở bảng lịch sử đầy đủ. Tra cứu trên toàn bộ lịch sử, có ghi số giao dịch thuộc phạm vi lọc.
- Đặt lại bộ lọc: 21.613 giao dịch trở lại, mã tra cứu được xóa. Thử ID không tồn tại và bộ lọc không có kết quả.
- Chọn chế độ bản đồ dự phòng nếu nền bản đồ trực tuyến không tải được.

## Quy ước
Dữ liệu và phương pháp thống kê không đổi. k = nghìn, M = triệu; giá dùng USD; diện tích dùng ft². Số trong nội dung và biểu đồ dùng dấu chấm ngăn hàng nghìn, dấu phẩy thập phân. Giá trị hai thanh trượt được trình bày bằng dấu phân cách Việt Nam ở phía trên slider. Bảng lịch sử sử dụng Pandas Styler để định dạng số và DateColumn cho ngày. Một số định dạng native vẫn phụ thuộc phiên bản trình duyệt/Streamlit.
- ZIP, cấp chất lượng và ô diện tích × chất lượng phải có ít nhất 30 giao dịch để hiển thị giá trong biểu đồ tương ứng; vẫn giữ mọi giao dịch trong KPI.
- Thang màu bản đồ giới hạn P5–P95, tooltip giữ giá thực. Tọa độ dự phòng không giữ tỷ lệ địa lý.
- Boxplot ẩn điểm ngoại lệ, không loại dữ liệu. Tương quan không chứng minh nhân quả.

## Trạng thái kiểm thử V5
- `python test_dashboard.py`: 60 lượt dựng biểu đồ, KPI, tái lập dữ liệu, lọc, tra cứu và phạm vi hình học bản đồ trên 5 tập dữ liệu đều đạt.
- `python test_ui_state.py`: giữ lựa chọn khi đóng/mở và mô phỏng dọn widget, Reset mở/đóng, lọc rỗng và tra cứu độc lập đều đạt. Đây là kiểm thử logic Python, không phải thao tác widget native.
- Đối chiếu dữ liệu trace (x, y, z, lat, lon, customdata) và loại trace trên 5 tập dữ liệu: cả 12 hàm biểu đồ khớp V4. Hai file CSV và hai module tính toán giống từng byte.
- Chromium: bản thử nghiệm HTML/CSS + 11 biểu đồ Plotly thật (dùng tọa độ dự phòng thay bản đồ nền), 1366×768 và 1920×1080, devicePixelRatio 1. Cả hai tab ở hai trạng thái mở/đóng đều không tràn ngang; KPI đồng nhất nền/viền/chiều cao, tiêu đề không tràn chiều ngang, vị trí nút ổn định trong fixture. Widget trong fixture là HTML mô phỏng, không phải Streamlit.
- Không cài được Streamlit trong môi trường kiểm thử; chưa xác nhận chạy native, chuyển tab, click widget, bảng Styler thực tế, Carto hoặc hiệu năng. Cần chạy thử trên máy có Streamlit trước demo.

Gói mã nguồn không chứa Notebook. Khi nộp bài, đặt tên ZIP theo số nhóm và quy chuẩn giảng viên.
