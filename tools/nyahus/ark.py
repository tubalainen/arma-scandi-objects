"""python tools\nyahus\ark.py <ut.jpg> <kolumner> <bredd> bild...   Kontaktark."""
import sys
from PIL import Image
ut, k, w, *f = sys.argv[1:]; k, w = int(k), int(w); I = [Image.open(x).convert("RGB") for x in f]; I = [i.resize((w, round(i.height * w / i.width))) for i in I]
h = max(i.height for i in I); A = Image.new("RGB", (w * k, h * -(-len(I) // k)))
for n, i in enumerate(I): A.paste(i, (n % k * w, n // k * h))
A.save(ut, quality=88)
