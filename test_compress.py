#!/usr/bin/env python3
"""Verify the exact-KB compression ALGORITHM with a real image (PIL mirrors
the JS binary search: quality 0.05-0.95, 10 iterations, then shrink dims 10%).
The JS uses canvas.toBlob JPEG; PIL JPEG quality is the same scale.
"""
import io, random
from PIL import Image

random.seed(7)
# Realistic detailed photo: 1600x1200, noisy gradient (hard to compress)
w, h = 1600, 1200
img = Image.new("RGB", (w, h))
px = img.load()
for y in range(h):
    for x in range(w):
        px[x, y] = ((x * 7 + random.randint(0, 60)) % 256,
                    (y * 5 + random.randint(0, 60)) % 256,
                    ((x + y) % 256))

def jpeg_bytes(im, q):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=int(q * 100))
    return len(buf.getvalue())

orig = jpeg_bytes(img, 0.92)
print(f"original 1600x1200 @q92: {orig/1024:.1f} KB")

def search(im, target):
    def measure(q):
        return jpeg_bytes(im, q)
    if measure(0.05) > target:
        return None
    lo, hi, best = 0.05, 0.95, None
    for _ in range(10):
        mid = (lo + hi) / 2
        if measure(mid) <= target:
            best, lo = mid, mid
        else:
            hi = mid
        if hi - lo < 0.01:
            break
    return best

def compress_to_target(im, target):
    # mirrors JS planScales: absolute scales 1.0, 0.9, ... 0.1
    for step in range(10):
        scale = round(1.0 - step * 0.1, 2)
        nw, nh = max(1, int(im.size[0] * scale)), max(1, int(im.size[1] * scale))
        cur = im.resize((nw, nh), Image.LANCZOS) if scale < 1.0 else im
        q = search(cur, target)
        if q is not None:
            return jpeg_bytes(cur, q), q, cur.size
    return None, None, cur.size

for target_kb in (100, 50, 200):
    size, q, dims = compress_to_target(img, target_kb * 1024)
    assert size is not None and size <= target_kb * 1024, f"FAILED {target_kb}KB: {size}"
    print(f"target {target_kb}KB -> {size/1024:.1f} KB at q={q:.2f}, {dims[0]}x{dims[1]} px  OK (<= target)")

# tiny target forces dimension shrink path
size, q, dims = compress_to_target(img, 5 * 1024)
print(f"target 5KB -> {size/1024:.1f} KB at q={q:.2f}, {dims[0]}x{dims[1]} px (shrink path used: {dims[0] < 1600})")
assert size <= 5 * 1024
print("ALL IMAGE CHECKS PASSED")
