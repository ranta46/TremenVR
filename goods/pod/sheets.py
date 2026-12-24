"""contact_sheet_pod.jpg = the 3 IPs' check_pod.jpg stacked (made by build.py after a standard build)"""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ims = [Image.open(os.path.join(HERE, ip, "check_pod.jpg")) for ip in ("ranta", "plink", "gloamrun")]
W = max(i.width for i in ims); out = Image.new("RGB", (W, sum(i.height for i in ims)), "white"); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height
out.thumbnail((2400, 99999)); out.save(os.path.join(HERE, "contact_sheet_pod.jpg"), quality=86)
print("contact_sheet_pod.jpg", out.size)
