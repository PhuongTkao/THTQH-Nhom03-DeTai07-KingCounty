# Market Atlas V4 — Tinh chỉnh trên V3

## Thay đổi V4
- Giữ concept, nền xanh sage, xanh rừng, hai tab và thứ tự biểu đồ của V3. Bốn card KPI vẫn độc lập ngay đầu Tab 1.
- Dành khoảng đệm phía trên cho toolbar Streamlit, tiêu đề có thể xuống dòng; bỏ ép chiều cao header. Tăng line-height, kích cỡ số KPI, độ tương phản chữ phụ và khoảng cách card.
- Bộ lọc chung vẫn là expander, Reset cùng hàng; trạng thái lọc tách số giao dịch, tỷ lệ và nhãn điều kiện có thể xuống dòng.
- Bản đồ và xếp hạng cùng chiều cao 440 px; công thức zoom Web Mercator mới căn theo biên tọa độ, với khung bảo thủ 330×360 và đệm 42 px. Không thay đổi nhóm ZIP, giá trung vị, số giao dịch hoặc phân vị màu. Tọa độ dự phòng giữ nguyên.
- Histogram 460 px, heatmap đa biến 460 px, scatter đa biến 530 px, scatter hai biến 490 px, tương quan 600 px. Giữ nguyên loại trace, nội dung, phương pháp thống kê, trục mặc định và nút chuyển phạm vi.
- Tăng tương phản xanh sage, xanh thép và bốn nhóm chất lượng; dành lề cho colorbar, nút Plotly, chú giải; thống nhất font, số, USD và ft². Bảng và widget native vẫn có thể dùng định dạng riêng của thư viện.

## Kiểm thử V4
- Đối chiếu byte bốn file dữ liệu/logic với V3. Đối chiếu 4 KPI và 12 figure với V3 và Notebook bản chốt. Kiểm thử 60 lượt dựng biểu đồ trên năm tập dữ liệu, gồm lọc 5.196 giao dịch, một giao dịch, nhóm ven mặt nước và cấp 13; kiểm tra hình học phạm vi bản đồ trên cả năm tập. Kiểm tra cú pháp Python.
- Chromium: render markup HTML/CSS và 11 biểu đồ Plotly thực tế ở 1366×768, 1920×1080, device pixel ratio 1. Header và KPI không tràn trong fixture; không có cuộn ngang hoặc lỗi JavaScript trên các trang thử nghiệm. Các nút đổi phạm vi trên histogram/hai scatter và chú giải scatter đa biến hoạt động. Đã quan sát ảnh kết quả.
- Giới hạn: không cài được Streamlit. Các điều khiển trong fixture chỉ mô phỏng vị trí, không phải widget native. Bản đồ địa lý không render được vì Chromium lỗi khởi tạo WebGL, kể cả thử với nền trắng; chỉ kiểm tra phạm vi bằng tính toán và render biểu đồ tọa độ dự phòng. Chưa đo hiệu năng, kiểm thử widget native hay xác nhận toàn bộ giao diện Streamlit ở 100%. Cần chạy trực tiếp trên máy có Streamlit và WebGL trước demo.

---

## Ghi chú thiết kế V3 (lưu để đối chiếu)
# Market Atlas v3 — thay đổi UI/UX và kiểm thử

## Thay đổi so với phiên bản Market Atlas trước
- Từ bố cục sổ chỉ tiêu editorial sang workspace phân tích: bốn KPI độc lập ngay đầu Tab 1, trung vị nhấn bằng nền sage nhẹ. Đơn vị đặt dòng riêng, chữ số tabular và không giãn chữ.
- Bỏ Georgia/Times khỏi giao diện, dùng Arial và fallback Noto Sans/DejaVu Sans. Không áp font chung lên các icon native. Tiêu đề có thể xuống dòng, khoảng cách có hệ thống.
- Bộ lọc chung dạng expander rộng thay cho popover; giữ đúng 5 điều kiện. Nút Đặt lại ngay đầu trang. Trạng thái lọc hiển thị riêng dưới điều khiển.
- Bản đồ và xếp hạng ZIP có chiều cao 405 px, tỷ lệ cột 1,2:1; chuyển bản đồ dự phòng bằng radio. Histogram toàn chiều rộng để đủ chỗ cho hai mốc và các nút phạm vi. Hai biểu đồ tháng cạnh nhau.
- Tab 2 có vùng tra cứu độc lập ở đầu: nhập ID và dùng ví dụ cùng hàng; khi có dữ liệu mới mở hồ sơ/lịch sử. Không còn khoảng trống do ép ma trận cạnh hồ sơ.
- Ma trận, scatter đa biến và tương quan được dành toàn chiều rộng. Boxplot và giá ven mặt nước cạnh nhau, đủ chỗ cho nhãn dài.
- Màu nền #F3F6F3, bề mặt #FFFFFF, chữ #233B35, xanh rừng #235949, sage #E5EEE7, đường phân cách #D5DED8. Biểu đồ định lượng dùng các thang tuần tự/phân kỳ; nhóm scatter dùng tím xám, xanh thép, xanh lục và nâu cam đủ khác biệt. Không đổi biến hoặc nhóm dữ liệu.
- Tiêu đề biểu đồ tách khỏi canvas để dễ xuống dòng; tăng cỡ chữ trục, chú giải và tooltip; căn lề colorbar. Hai mốc histogram nằm ngoài vùng cột. Nhãn trục ven mặt nước xuống dòng. Biểu đồ tháng dùng tooltip cho số giao dịch thay vì chen 13 nhãn số lên đầu cột; dữ liệu và tooltip còn nguyên.
- Thống nhất định dạng số tiếng Việt trong phần HTML, chú thích và Plotly; đơn vị USD, ft²; k/M là nghìn/triệu. Widget và bảng native Streamlit có thể vẫn dùng định dạng của thư viện.
- Các trường hợp lọc rỗng và không đủ mẫu hiển thị thông báo gọn, không dựng khung biểu đồ trống cao. Cache hàm dựng figure và dữ liệu; chưa đo tốc độ thực tế.

## Ánh xạ số biểu đồ hiển thị với Notebook
Số hiển thị theo thứ tự đọc, không phải thay đổi loại biểu đồ. Số 01B là phương án dự phòng của 01, không tạo tab hoặc biểu đồ phân tích mới.

| Số hiển thị | Số Notebook | Hàm |
|---|---|---|
| 01 | 05 | geographic_map |
| 01B | 05B | coordinates |
| 02 | 02 | zipcode_ranking |
| 03 | 01 | price_distribution |
| 04 | 03 | monthly_price |
| 05 | 04 | monthly_volume |
| 06 | 11 | multivariate_heatmap |
| 07 | 10 | multivariate_scatter |
| 08 | 07 | grade_boxplot |
| 09 | 08 | waterfront |
| 10 | 06 | area_price |
| 11 | 09 | correlation_chart |

## Kiểm thử đã thực hiện
- Đối chiếu byte: `analysis.py`, `preprocessing.py`, `data/kc_house_data.csv`, `data/house_data_clean.csv` trùng bản Market Atlas trước.
- Thực thi các cell tính toán và dựng biểu đồ từ Notebook bản chốt với archive.zip. 4 KPI khớp (sai số dấu phẩy động không đáng kể). 12/12 biểu đồ khớp loại trace và các mảng x, y, z, lat, lon, customdata khi có; kích thước điểm theo số giao dịch vẫn giữ nguyên mảng dữ liệu. Riêng customdata histogram là chuỗi khoảng giá, đổi dấu phân tách hàng nghìn từ phẩy thành chấm, không đổi giá trị. Kích thước hiển thị marker, màu, tiêu đề, text, trục và các thuộc tính trình bày được chỉnh.
- `python test_dashboard.py`: 60/60 lượt dựng biểu đồ (21.613; 5.196; 1; 163; 13 giao dịch), KPI, tái lập CSV, lọc kết hợp, reset logic, lọc rỗng, tra cứu ID hợp lệ/không tồn tại. `py_compile` thành công.
- Chromium: 11 biểu đồ Plotly thực tế trong bản HTML/CSS thử nghiệm cùng markup tiêu đề/KPI của app. Đã kiểm tra 2 kích thước 1366×768, 1920×1080 cho cả hai nhóm biểu đồ: không cuộn ngang và không tràn card KPI ở fixture, không có lỗi JavaScript ghi nhận. Đã xem ảnh render 1366×768. Các thành phần native Streamlit không xuất hiện trong fixture; đây không phải kết quả kiểm thử toàn trang Streamlit.
- Chromium: thao tác nút Vùng phổ biến / Toàn bộ dữ liệu thực sự làm thay đổi phạm vi ở histogram và hai scatter; quay lại phạm vi mặc định thành công. Click chú giải scatter đa biến chuyển trạng thái nhóm thành legendonly.

## Giới hạn
Đã thử cài Streamlit (cả chỉ định PyPI) nhưng môi trường không tìm thấy bản phân phối phù hợp. Chưa kiểm thử trực tiếp khởi chạy ứng dụng, widget bộ lọc/đặt lại, tra cứu trên trình duyệt, chuyển tab, tải nền Carto hoặc đo hiệu năng. Các tính năng đó được kiểm tra logic Python và cần chạy thử native trước buổi demo. Không khẳng định mọi lỗi hiển thị trên máy người dùng đã được loại bỏ. Tọa độ dự phòng đã render trong Chromium.


## V5 — bản tinh chỉnh theo bố cục được yêu cầu
- Giữ nguyên màu chủ đạo V4, hai tab, bố cục các nhóm biểu đồ và bản đồ dự phòng. 11 biểu đồ phân tích chính + 1 phương án tọa độ dự phòng; không thêm biểu đồ.
- Header 2 khối: logo, nhận diện, tiêu đề, mô tả bên trái; địa danh, dữ liệu lịch sử và thời gian tính từ CSV bên phải.
- Thanh điều khiển gồm hai nút và tóm tắt phạm vi trong cùng hàng. Tóm tắt danh sách phân loại hiển thị tối đa 3 giá trị mỗi nhóm và số lượng bổ sung; hover xem đầy đủ.
- Panel bộ lọc dùng container toàn chiều ngang với 3 multiselect và 2 range slider; chỉ render khi mở. `ui_state.py` lưu giá trị chính, widget có khóa theo thế hệ (epoch) để không mất giá trị do vòng đời widget, Reset tạo widget mới từ mặc định. Reset vẫn xóa mã tra cứu như V4. Giá trị khoảng được định dạng Việt Nam ngoài widget.
- Hai tab có icon Material và nền phân biệt; 4 KPI nền trắng, viền trên forest, kích thước và typography đồng nhất. Heatmap tăng 50 px ở app, số trong ô tăng nhẹ; Scatter giảm kích thước và opacity, không bỏ điểm. Bảng lịch sử giữ kiểu số để sắp xếp và định dạng qua Styler.
- Giữ nguyên map_view bảo thủ từ V4. Test phạm vi trên 5 tập dữ liệu tiếp tục đạt; chưa xác nhận hiển thị Carto native.
- Kiểm thử V5: 60 lượt dựng biểu đồ, 60 lượt so sánh dữ liệu trace với V4 trên 5 tập; 4 file dữ liệu/logic giống từng byte; kiểm thử trạng thái đóng/mở, reset, lọc rỗng, tra cứu độc lập bằng Python đạt. Chromium fixture ở 1366×768/1920×1080 và DPR 1: 8 tổ hợp tab/kích thước/mở-đóng đạt kiểm tra không cuộn ngang, KPI đồng nhất, tiêu đề không tràn ngang, vị trí 2 nút ổn định. 11 figure Plotly thực tế, widget HTML mô phỏng. Không cài được Streamlit nên chưa chạy được ứng dụng native và chưa xác minh các tương tác widget hoặc nền Carto. Không coi fixture là ảnh chụp ứng dụng thật.
