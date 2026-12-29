#!/bin/bash
# tools/sheet.sh dir out.jpg cols name... : contact sheet
python3 - "$@" <<'P'
import sys; from PIL import Image
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]); n=sys.argv[4:]; w,h=(960,540); s=Image.new('RGB',(w*c,h*((len(n)+c-1)//c)))
for i,k in enumerate(n): s.paste(Image.open(f'{d}/{k}.jpg').resize((w,h)),((i%c)*w,(i//c)*h))
s.save(o,quality=90)
P
