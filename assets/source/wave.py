"""Make the living chart: a slow swell rolls across cover-map, as if the chart lay on moving water.

Input:  a lossless render of cover_map.py (rsvg-convert -w 2400 cover-map.svg -o cover-map.png)
Output: ../cover-map.webp, a seamless 40 frame loop (3.2 s), 1400 px wide.
Run:    python3 wave.py cover-map.png
"""
import sys
import cv2
import numpy as np
from PIL import Image

src = cv2.imread(sys.argv[1] if len(sys.argv) > 1 else "cover-map.png")
W = 1400
H = round(src.shape[0] * W / src.shape[1])
base = cv2.resize(src, (W, H), interpolation=cv2.INTER_AREA)
N = 40  # frames; every term below repeats once per loop, so the last frame meets the first
xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
frames = []
for i in range(N):
    t = i / N
    phase = 2 * np.pi * (xs / 700.0 - t) + 0.6 * np.sin(2 * np.pi * (ys / 900.0 + t))
    dy = 2.6 * np.sin(phase)                          # the swell lifts and drops the chart a few pixels
    dx = 1.2 * np.sin(2 * np.pi * (ys / 520.0 - t))   # a slower sideways sway
    f = cv2.remap(base, xs + dx, ys + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    light = (1.0 + 0.035 * np.cos(phase)).astype(np.float32)  # a faint band of light on the crest
    f = np.clip(f.astype(np.float32) * light[..., None], 0, 255).astype(np.uint8)
    frames.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
frames[0].save("../cover-map.webp", save_all=True, append_images=frames[1:], duration=80, loop=0, quality=78, method=5)
print("wrote ../cover-map.webp")
