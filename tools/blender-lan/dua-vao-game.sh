cd "C:/Users/KUMHO SAMCO/AppData/Local/Temp/claude/s/046931833700/scratchpad/lan"; rm -f out/*; T=200 N=80 bash b.sh final.py | grep "rror:\|line \|MIDsk\|export"
for f in head_n pants_n pants_c shirt_n props_n props_r; do [ -f out/$f.jpg ] && ffmpeg -v error -y -i out/$f.jpg -vf scale=1024:1024:flags=area -q:v 3 out/_t.jpg && mv out/_t.jpg out/$f.jpg; done
[ -f out/lan.bin ] || { echo HONG; exit 1; }; mkdir -p "/i/Game Rượt Đuổi/assets/lan"; cp out/* "/i/Game Rượt Đuổi/assets/lan/"; cd "/i/Game Rượt Đuổi"; node build.mjs
