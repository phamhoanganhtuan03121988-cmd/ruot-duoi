# Lan Gió: dựng bằng Blender 5.2 (chạy nền)
Thứ tự: `nh.py` (đầu, mí, biểu cảm, viền mắt) → `lb.py` (áo, váy, phụ kiện) → `hair.py` (tóc) → `final.py` (màu, xương, răng, xuất) → chép `out/*` vào `assets/lan/` → `node build.mjs`. `all.sh` làm lại đầu và tóc một lượt.
- Đầu: người mẫu nữ tả thực GEO-body_female_realistic (CC0). Uốn MỘT lần bằng trường r^3 theo mốc trong `moc.py`; mắt phóng to rồi giải song điều hoà để da tự nối mượt. KHÔNG kéo từng điểm: cách cũ (thư mục `cu/`) làm mặt gập ghềnh.
- Mí mắt xoay quanh nhãn cầu, hàm xoay quanh khớp thái dương (`bc.py`). Xem khối đất sét: `CLAY=1` hoặc `SEE=1` với `nh.py`.
- Da tô màu sạch theo khối mặt, chỉ lấy lông mày từ ảnh, không dán bóng đổ của ảnh.
- `b.sh`, `all.sh` cần sửa đường dẫn; cần ảnh trong `mau/` và bộ người mẫu `hbm/x/human_base_meshes_bundle.blend`.
