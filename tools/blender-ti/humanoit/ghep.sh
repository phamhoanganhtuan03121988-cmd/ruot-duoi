cd "C:/Users/KUMHO SAMCO/AppData/Local/Temp/claude/s/046931833700/scratchpad"
cp ti/out/ti.bin ti/out/{head_c,handL_c,handR_c}.jpg gg/assets/ti/; cp ti/hn/{head_n,handL_n,handR_n}.jpg gg/assets/ti/
ffmpeg -v error -y -loglevel error -i ti/hn/teeth_c.jpg -vf scale=512:512:flags=area -q:v 3 gg/assets/ti/teeth_c.jpg
python -c "from PIL import Image; Image.open('hw/tx/3.png').convert('RGB').resize((512,512),1).save('gg/assets/ti/eye_c.jpg',quality=92)"
python rang.py; (cd gg; node build.mjs | tail -4); ls -la gg/RuotDuoi.html
