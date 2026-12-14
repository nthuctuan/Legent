# Složí snímky OUT-*.png do jednoho přehledu OUT-sheet.png (potřebuje Pillow).
# python3 tools/koncept/montage.py OUT sloupců měřítko   např. OUT 6 0.25
import sys,glob
from PIL import Image
pre, cols, scale = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
fs=sorted(glob.glob(pre+'-*.png')); ims=[Image.open(f) for f in fs]
w,h=ims[0].size; tw,th=int(w*scale),int(h*scale); rows=(len(ims)+cols-1)//cols
M=Image.new('RGB',(cols*tw+(cols-1)*6, rows*th+(rows-1)*6),'red')
for k,im in enumerate(ims): M.paste(im.resize((tw,th)),((k%cols)*(tw+6),(k//cols)*(th+6)))
M.save(pre+'-sheet.png')
