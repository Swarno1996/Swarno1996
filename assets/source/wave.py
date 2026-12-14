"""Make the living chart: one fold travels across cover-map from the top left corner to the bottom right,
as if the sheet were rolled from one edge to the other. Only the paper under the fold moves.

Input:  a lossless render of cover_map.py (rsvg-convert -w 2400 cover-map.svg -o cover-map.png)
Output: ../cover-map.webp, a loop of one pass (4 s) and a still pause (1.6 s), 1400 px wide.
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
xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

# distance along the diagonal from the top left corner (0) to the bottom right corner (1)
d = (xs / W + ys / H) / 2.0
nx = ny = np.float32(1.0 / np.sqrt(2.0))  # direction the fold travels

PASS, PAUSE, MS = 50, 20, 80  # frames for the pass, frames held still, ms per frame
SIGMA = 0.06                  # half width of the fold, as a share of the diagonal
LIFT = 7.0                    # pixels the paper is pushed under the fold

frames = []
for i in range(PASS):
    p = -3 * SIGMA + (1 + 6 * SIGMA) * i / (PASS - 1)  # the fold enters off one corner and leaves off the far one
    u = (d - p) / SIGMA
    g = np.exp(-u * u)                 # the raised fold
    slope = -2 * u * g                 # its front and back faces
    shift = LIFT * g                   # paper under the fold is carried along with it
    mx = (xs - shift * nx).astype(np.float32)
    my = (ys - shift * ny - 0.5 * LIFT * g).astype(np.float32)  # and lifted slightly toward the viewer
    f = cv2.remap(base, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    light = 1.0 + 0.22 * np.clip(slope, 0, None) - 0.26 * np.clip(-slope, 0, None)  # lit leading face, shaded trailing face
    f = np.clip(f * light[..., None], 0, 255).astype(np.uint8)
    frames.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
still = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB))
frames += [still] * PAUSE
frames[0] = still  # the loop starts and ends on the flat chart
frames[0].save("../cover-map.webp", save_all=True, append_images=frames[1:], duration=MS, loop=0,
               quality=80, method=5, minimize_size=True)
frames[25].save("/tmp/fold_check.png")
print("wrote ../cover-map.webp")
