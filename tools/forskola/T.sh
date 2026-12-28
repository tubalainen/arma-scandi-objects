# bash tools/forskola/T.sh <bild> <kol> <avstånd> <vinkel,höjd> namn...
.tmp/blender/blender-4.5.18-windows-x64/blender.exe -b --python tools/forskola/titta.py -- "Q:/Claude/skandinaviska objekt/.tmp/forskola/$1.png" "${@:2}" 2>&1 | grep -E "Error|  File"
python -c "
from PIL import Image; Image.open('.tmp/forskola/$1.png').convert('RGB').save('.tmp/forskola/$1.jpg',quality=88)"
