from PIL import Image
import os

# Trusted local engineering scans can exceed Pillow's default decompression-bomb
# pixel limit (large high-res TIFFs); raise it for this known, local dataset only.
Image.MAX_IMAGE_PIXELS = 400_000_000

src_dir = r"c:\Users\nazme\AI project\dih\data\training data\extracted"
out_dir = r"c:\Users\nazme\AI project\dih\data\training data\preview"
os.makedirs(out_dir, exist_ok=True)

for fname in os.listdir(src_dir):
    if fname.lower().endswith(('.tif', '.tiff')):
        path = os.path.join(src_dir, fname)
        im = Image.open(path)
        n_frames = getattr(im, 'n_frames', 1)
        print(f"{fname}: frames={n_frames}, size={im.size}, mode={im.mode}")
        for i in range(n_frames):
            im.seek(i)
            frame = im.convert('RGB')
            max_dim = 2000
            w, h = frame.size
            if max(w, h) > max_dim:
                scale = max_dim / max(w, h)
                frame = frame.resize((int(w * scale), int(h * scale)))
            out_name = f"{os.path.splitext(fname)[0]}_p{i}.png"
            frame.save(os.path.join(out_dir, out_name))
            print(f"  saved {out_name}")
