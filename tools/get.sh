#!/bin/bash
cd /home/claude/pdf; curl -sSL -m 120 -o $1.pdf "$2"; if file $1.pdf | grep -qiE "webp|image|PNG|JPEG"; then python3 -c "
from PIL import Image;import sys
i=Image.open('$1.pdf').convert('L');k=max(1,1800/i.width);i.resize((int(i.width*k),int(i.height*k))).save('$1.png')"; tesseract $1.png $1 -l eng+hin --psm 6 >/dev/null 2>&1; echo "$1 IMG $(wc -w <$1.txt)"; exit; fi
pdftotext -layout $1.pdf $1.txt 2>/dev/null; w=$(wc -w <$1.txt); if [ "$w" -lt 150 ]; then rm -f o_$1-*; pdftoppm -r 170 -gray -png -l 14 $1.pdf o_$1; ls o_$1-*.png | xargs -P 6 -I{} sh -c 'tesseract {} {} -l eng+hin --psm 6 >/dev/null 2>&1'; cat o_$1-*.png.txt > $1.txt; echo "$1 OCR $(wc -w <$1.txt)"; else echo "$1 $w"; fi
