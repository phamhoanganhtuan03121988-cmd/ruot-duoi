# CATCH: Bí mật cố đô

Mở `RuotDuoi.html` bằng Chrome hoặc Edge là chơi được, không cần mạng.

- Phím: ← → đổi làn và rẽ, ↑ hoặc Space nhảy, ↓ trượt, Esc tạm dừng. Điện thoại: vuốt.
- Sửa code trong `src/`, rồi chạy `npm install` (lần đầu) và `node build.mjs` để đóng gói lại.
- `src/testbot.js`: bot chơi thử, không nằm trong bản đóng gói.
- Luồng vào game (26/12/2026): màn tải có thanh tiến độ (`src/index.js`, khung HTML trong `build.mjs`) → menu chính → chọn nhân vật → cảnh mở đầu quái đá trồi lên (`introStep`, bảng góc máy `IK` trong `src/main.js`) → chạy. Giao diện nằm trong `src/ui.js` và `src/style.css` (kiểu game chạy: nút to, chữ viền dày, thanh tab dưới đáy). "Chạy lại" sau khi thua thì vào thẳng, không chiếu lại cảnh mở đầu.
- Nhiệm vụ hằng ngày: `src/quest.js` (3 nhiệm vụ mỗi ngày, cộng dồn, bấm nhận xu); game đếm qua hàm `qa` trong `src/main.js`. Thua còn đủ ngọc thì có 5 giây mời hồi sinh trước bảng điểm.
- Vòng chơi: `src/levels.js` có 6 vòng, mỗi vòng một kiểu đường (`TH[..].mode`): `run` chạy đường đá (Cố đô, Hoàng thành, có khúc leo bậc lên mặt tường thành), `raft` đứng bè tre trượt xuống suối (Suối ngàn, quái là thuồng luồng `src/serpent.js` thay nghê đá), `alley` hẻm phố nhà ống có mái tôn để leo lên chạy (Hẻm phố, Phố cổ đêm hội), `snow` đèo tuyết trơn (Đèo tuyết). `mod` chỉnh độ khó: dens mật độ, fire lửa, tee ngã ba, idle khoảng cách quái 1, mover vật trượt ngang, topple cây/cột đổ, drop vật rơi, crush búa/cửa sập theo nhịp, collapse nền sập, moto xe máy chạy ngược, roll cầu tuyết lăn, ice băng trơn, combo2 chuỗi chướng ngại có một lối thoát, ambT/ambS quái 2, b2 tốc độ quái 2. `mod.d0` cộng vào quãng đường khi tính tốc độ. Tiến độ lưu ở `save.lv[id]` dạng 3 bit sao. Chạy vô tận vẫn còn, nút ở màn Hành trình. Giữa hai cụm chướng ngại luôn chừa ít nhất khoảng 1,1 giây chạy (`s += len + max(v * 1.1 + 3, ...)` trong `obstacles()`).
- Địa hình có cao độ: mỗi `Segment` có `tk` (mốc dốc, thác, đồi), `bu` (khúc nâng lên mặt tường), `surf` (mái tôn, dốc thùng), `ice`. `world()` đã cộng cao độ; trong game `S.y` là độ cao so với nền, `S.gl` là mặt đang đứng (0 là đất, 4.2 là mái tôn). Đồ dựng cho các kiểu đường mới nằm ở `src/scene2.js`. Cảnh quái xuất hiện đổi theo kiểu vòng trong `introStep`.
- Chướng ngại chuyển động: tạo trong `obstacles` và chạy trong `dynStep` của `src/world.js`: tượng đá trượt qua lại giữa các làn, cột rung rồi đổ ngang đường (phải nhảy), đá rơi có bóng đen báo trước (phải đổi làn).
- Quái thứ hai và bản đồ nhỏ: `stepB2` trong `src/main.js` lo quái 2 (báo trước bằng tiếng gầm lệch tai và chữ, bám theo làn người chơi tới sát mới thôi, né bằng đổi làn vào phút cuối); `src/minimap.js` vẽ bản đồ tròn góc phải: đường phía trước, nhánh có quái tô đỏ, chấm đỏ là quái 2, cờ vàng là cổng đích.
- Hiệu ứng khi chơi: chớp màn hình (`flash`), chậm lại khi va chạm (`slow`), máy quay nhún khi tiếp đất, vệt gió khi chạy nhanh (uniform `lines` trong `src/fx.js`).

Âm thanh: Download hiệu ứng âm thanh miễn phí: https://TiengDong.com

Nhạc nền, tiếng nhặt xu, nhặt ngọc, bùa và nút bấm được soạn riêng cho game bằng `tools/nhac/soan.py`, có dùng mẫu trống lễ hội, trống đồng và tiếng xu của TiengDong.com.
Phông chữ: Phudu, Be Vietnam Pro (SIL OFL). Thư viện 3D: three.js (MIT).
- Nhân vật (29/12/2026): cả bốn nhân vật đều dựng bằng Blender (`src/actor.js`, dữ liệu trong `assets/ti`, `lan`, `an`, `hung`). An Rừng là `guide`, Hùng Hổ là `hung`. Mã dựng ở `tools/blender-an`, `tools/blender-hung`, `tools/blender-lan`.
