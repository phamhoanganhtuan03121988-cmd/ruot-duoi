# An Rừng: dựng bằng Blender 5.2 (chạy nền)
Cùng cách với `tools/blender-lan`. Thứ tự: `nh.py` (đầu) → `lb.py` (áo, đồ, có gọi `curl.py` để khum tay) → `hair.py` (tóc, bím, khăn) → `final.py` (màu, xương, xuất) → chép `out/*` vào `assets/an/` → `node build.mjs`.
`b.sh` cần sửa đường dẫn; cần bộ người mẫu CC0 `human_base_meshes_bundle.blend` và ảnh mẫu của Lan.
