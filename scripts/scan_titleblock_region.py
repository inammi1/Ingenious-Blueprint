from PIL import Image
import os

Image.MAX_IMAGE_PIXELS = 400_000_000

src_dir = r"c:\Users\nazme\AI project\dih\data\drawings\raw"
out_dir = r"c:\Users\nazme\AI project\dih\data\drawings\processed\region_scan"
os.makedirs(out_dir, exist_ok=True)

# crop bottom-right corner (typical title block location) at full resolution
for fname in os.listdir(src_dir):
    if not fname.lower().endswith(('.tif', '.tiff')):
        continue
    path = os.path.join(src_dir, fname)
    im = Image.open(path).convert('RGB')
    w, h = im.size
    # bottom-right quadrant, roughly bottom 20% height, right 35% width
    crop = im.crop((int(w * 0.60), int(h * 0.78), w, h))
    out_name = f"{os.path.splitext(fname)[0]}_titleblock_scan.png"
    crop.save(os.path.join(out_dir, out_name))
    print(f"{fname}: full={w}x{h} crop_saved={out_name} crop_size={crop.size}")
