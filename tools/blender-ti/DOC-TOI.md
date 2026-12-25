# Dựng lại nhân vật Tí bằng Blender 5.2
1. Tải Human Base Meshes v1.2.0 (CC0, Blender Studio), giải nén vào `<thư mục cha>/hbm/x/`.
2. Hai ảnh mẫu (`mau/r2.png` = trước, `mau/r1.png` = sau, 1024x1536) chép ra cạnh các file .py; `ref.py` nắn dáng và chiếu màu từ hai ảnh này.
   Chạy lần lượt trong thư mục này, mỗi lệnh dạng `blender --disable-autoexec -b -P <file>`:
   `a.py` (dáng; tự gọi `head.py` + `fit.py` để đặt đầu tả thực và khớp mặt theo ảnh) -> `sim.py` với WHAT=pants -> `sim.py` với WHAT=shirt -> `props.py`, `hair.py` -> `final.py` (SZ=2048).
3. Chép `out/*` vào `assets/ti/`, rồi `node build.mjs`.

## Biểu cảm (24/12/2026)
- `lmk.py`: mốc mày/mắt/mũi/miệng của 6 biểu cảm đo trên `mau/e.png` (cắt thành e0..e5.png, mỗi ô 512). `mau/r3.png` = ảnh nhìn ngang.
- `fit.py` nắn mặt thản nhiên, `exp.py` tạo 5 biểu cảm + chớp mắt (thuộc tính `e_1..e_5`, `e_b`), tách môi trên/dưới, khoang miệng `sac`.
- `final.py` thêm răng, lưỡi, quai nón và xuất độ lệch từng biểu cảm; `tools/pack-actor.mjs` nén; `src/actor.js` (`express`, `feel`) điều khiển.
- `ce.py` chụp nhanh 7 nét mặt (CLR=1 F=final.blend: có màu).
- Mồ hôi: `sweat()` trong final.py đo đường lăn, `Actor.sweat` trong actor.js vẽ. Lọn tóc bồng hai bên: vòng cuối của hair.py.
- Mí mắt: `eyelids()` trong final.py dựng vỏ mí riêng (part `lid`) theo `lidcurve` trong lmk.py; da cũ quanh khe mắt bị cắt bỏ.
- Thứ tự khi đổi nón: props.py (ghi non.json, quai.json) -> hair.py (ép tóc trong lòng nón) -> final.py bản đầy đủ.

## Đầu mới, mượt (25/12/2026): thay phần đầu ở trên
`a.py` (cùng `head.py`, `fit.py`, `exp.py`) giờ chỉ còn dùng để dựng thân; chép kết quả `a.blend` thành `a0.blend`. Sau đó:
`nh.py` (đầu GEO-body_male_realistic uốn một lần theo mốc `moc.py`, mí, biểu cảm; ra `h.blend`) -> `gop.py` (ghép vào thân, ra `a.blend`) -> `hair.py` -> `final.py` (HO=1: chỉ đầu và tóc) -> chép `out/*` vào `assets/ti/` -> `node build.mjs`.
- Xem khối đất sét: `CLAY=1` hoặc `SEE=1` với `nh.py`. Da tô sạch trong `headtex`, không dán bóng đổ từ ảnh.
- `cu/final.py`: bản cũ, dùng với đầu cũ.

## Tóc, nón, dáng đứng (25/12/2026)
- Đổi nón/khăn: chạy `props.py` trước (đọc `a0.blend`, ghi `non.json`), rồi `hair.py`, rồi `final.py` ĐẦY ĐỦ (không `HO=1`, vì phải nướng lại màu phụ kiện).
- `hair.py`: lọn to nhiều lớp; tự ép tóc nằm trong nón và vén lọn khỏi vành tai. Bản cũ: `cu/hair.py`.
- Dáng đứng chờ của Tí: `Actor.prototype.stand` trong `src/actor.js`.

## Tỉ lệ và nhịp chạy (25/12/2026)
- `fitBody`, `stride`, `GAIT` trong `src/actor.js`: co chân/bàn tay/bàn chân/ba lô, nới vai, nhịp chạy theo người thật, hông tính để chân trụ chạm đất. Chỉ áp dụng cho Tí; Lan và Hùng còn dùng nhịp gốc trong `src/hero.js`, nơi gối gập ngược pha.
- Đổi `GAIT` hoặc tỉ lệ chân: chạy `do-nhip-chay.mjs` (cần puppeteer-core, ghi ra bob.json) rồi `do-nhip-chay.py`, chép kết quả vào `BOB`.

## Đầu, tay, răng, mi từ Humanoit (25/12/2026)
Thư mục `humanoit/`: `doc.py` đọc file GLB xuất từ Humanoit → `hd.py` giảm lưới, nướng ảnh → `hx.py` ghép với áo quần, ba lô của gói cũ ra `ti.bin` → `ghep.sh` đưa vào `assets/ti` và build. `warp.py` chỉnh nét mặt lúc nghỉ và cỡ mắt, bảng `C` trong `hd.py` là sáu biểu cảm, `toc.py` là các lọn tóc trước và hai bên, `loi.json` là đường lọn sau gáy.
Các script còn dùng đường dẫn thư mục tạm và cần file GLB (72 MB) không lưu ở đây. Bộ mặt theo điều khoản Epic, chỉ dùng cho game cá nhân này.
