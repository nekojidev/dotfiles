"""
Catppuccin Mocha — Ultra Aurora Wallpaper
- Organic multi-octave aurora curtains
- Milky Way band
- Star field with proper PSF halos + lens spikes
- Nebula wisps
- Subtle vignette + chromatic edge glow
"""
from PIL import Image, ImageFilter
import numpy as np, math, random

W, H = 1920, 1080
rng = np.random.default_rng(42)
srng = random.Random(42)

# ── Catppuccin Mocha ─────────────────────────────────────────────────────────
CRUST   = np.array([17,  17,  27 ], float)
MANTLE  = np.array([24,  24,  37 ], float)
BASE    = np.array([30,  30,  46 ], float)
SURF0   = np.array([49,  50,  68 ], float)
BLUE    = np.array([137, 180, 250], float)
SAPPH   = np.array([116, 199, 236], float)
SKY     = np.array([137, 220, 235], float)
LAVEND  = np.array([180, 190, 254], float)
MAUVE   = np.array([203, 166, 247], float)
PINK    = np.array([245, 194, 231], float)
ROSE    = np.array([235, 160, 172], float)
TEXT    = np.array([205, 214, 244], float)
SUBTEXT = np.array([166, 173, 200], float)

xs_g = np.arange(W, dtype=np.float32)
ys_g = np.arange(H, dtype=np.float32)
XX, YY = np.meshgrid(xs_g, ys_g)

# ═══════════════════════════════════════════════════════════════════════════
# 1. BACKGROUND  — vertical gradient + very faint radial nebula base
# ═══════════════════════════════════════════════════════════════════════════
t_y = (YY / H)[:, :, None]
canvas = CRUST * (1 - t_y * 0.5) + MANTLE * t_y * 0.5

# Faint warm nebula cloud center-right
cx_neb, cy_neb = W * 0.65, H * 0.42
r_neb = np.sqrt(((XX - cx_neb) / (W * 0.45))**2 + ((YY - cy_neb) / (H * 0.40))**2)
neb_weight = np.exp(-r_neb * 2.2)[:, :, None]
canvas += MAUVE * 0.045 * neb_weight + BLUE * 0.03 * neb_weight

# Faint cold nebula left
cx_neb2, cy_neb2 = W * 0.22, H * 0.55
r_neb2 = np.sqrt(((XX - cx_neb2) / (W * 0.35))**2 + ((YY - cy_neb2) / (H * 0.35))**2)
neb2_weight = np.exp(-r_neb2 * 2.8)[:, :, None]
canvas += SAPPH * 0.035 * neb2_weight

# ═══════════════════════════════════════════════════════════════════════════
# 2. MILKY WAY — faint dusty band
# ═══════════════════════════════════════════════════════════════════════════
band_angle = 18   # degrees
rad = math.radians(band_angle)
# rotated coordinate along the band
band_proj = (XX - W * 0.5) * math.sin(rad) + (YY - H * 0.35) * math.cos(rad)
band_width = H * 0.28
mw = np.exp(-0.5 * (band_proj / band_width) ** 2)

# Noise along the band: sum of sine harmonics for variation
mw_noise = (
    0.5 + 0.25 * np.sin(XX / W * math.pi * 6.1 + 0.3)
        + 0.15 * np.sin(XX / W * math.pi * 13.7 + 1.1)
        + 0.10 * np.sin(YY / H * math.pi * 9.3 + 2.2)
)
mw = mw * mw_noise * 0.55
canvas += (SURF0 * 0.35 + BLUE * 0.15 + MAUVE * 0.10) * mw[:, :, None]

# ═══════════════════════════════════════════════════════════════════════════
# 3. AURORA CURTAINS — multi-octave organic waves
# ═══════════════════════════════════════════════════════════════════════════
def wave(cx_frac: float, amps: list, freqs: list, phases: list) -> np.ndarray:
    """Return per-column y-center using sum of harmonics."""
    y = np.full(W, cx_frac * H, dtype=float)
    for a, f, p in zip(amps, freqs, phases):
        y += a * np.sin(f * xs_g / W * 2 * math.pi + p)
    return y

def aurora_curtain(canvas, color1, color2, cy_fn, thick, bright, shimmer_freq):
    """Paint a curtain that blends color1→color2 from top to bottom of band."""
    for x in range(W):
        cx = cy_fn[x]
        col_t = (x / W)                     # horizontal colour mix
        color = color1 * (1 - col_t * 0.55) + color2 * col_t * 0.55
        # vertical soft column
        dy = ys_g - cx
        g = np.exp(-0.5 * (dy / thick) ** 2)
        # shimmer: brightness varies along x AND slightly along y
        shim = 0.65 + 0.35 * math.sin(shimmer_freq * x / W * 2 * math.pi + 1.3)
        # taper: fade toward left and right edges
        edge = 0.35 + 0.65 * math.sin(math.pi * x / W) ** 0.4
        contrib = g[:, None] * color * bright * shim * edge
        canvas[:, x] += contrib

curtains = [
    # color1  color2   center_frac  amps             freqs           phases         thick  bright  shimmer_f
    (BLUE,   SAPPH,   0.23,  [60,28,14,8],  [1.3,2.7,5.1,9.3],  [0.0,1.2,2.4,4.1],  52, 0.40, 2.1),
    (MAUVE,  LAVEND,  0.38,  [75,35,18,9],  [1.1,2.3,4.7,8.1],  [0.7,2.1,3.5,5.2],  62, 0.46, 1.7),
    (SAPPH,  BLUE,    0.30,  [45,22,11,6],  [1.8,3.3,6.2,11.0], [1.5,0.8,4.2,2.7],  38, 0.30, 2.8),
    (PINK,   MAUVE,   0.53,  [65,32,16,8],  [1.4,2.6,5.3,8.9],  [2.1,3.4,1.8,6.0],  56, 0.38, 1.5),
    (LAVEND, PINK,    0.62,  [50,25,12,7],  [1.6,3.1,5.8,10.2], [3.2,1.7,5.1,0.9],  44, 0.28, 2.3),
    (BLUE,   LAVEND,  0.15,  [38,18,9,5],   [2.1,4.0,7.3,12.1], [4.1,2.9,6.2,1.3],  30, 0.22, 3.1),
    (ROSE,   PINK,    0.72,  [42,21,10,6],  [1.7,3.4,6.6,11.5], [5.3,0.6,3.3,7.1],  34, 0.20, 1.9),
    (MAUVE,  SAPPH,   0.44,  [55,27,13,7],  [1.2,2.5,4.9,8.5],  [1.9,4.6,2.8,5.8],  48, 0.24, 2.5),
]

for c1, c2, cf, amps, freqs, phases, thick, bright, sf in curtains:
    cy = wave(cf, amps, freqs, phases)
    aurora_curtain(canvas, c1, c2, cy, thick, bright, sf)

# ═══════════════════════════════════════════════════════════════════════════
# 4. STAR FIELD  — proper PSF + diffraction spikes
# ═══════════════════════════════════════════════════════════════════════════
arr = np.clip(canvas, 0, 255).astype(np.uint8)
img = Image.fromarray(arr, "RGB")
img = img.filter(ImageFilter.GaussianBlur(radius=6))   # blur aurora

arr = np.array(img, dtype=np.float32)

def add_star(arr, x, y, brightness, color, size_class):
    """
    size_class 0 = tiny dot
    size_class 1 = small glow
    size_class 2 = bright star with halo + spikes
    """
    if size_class == 0:
        if 0 <= y < H and 0 <= x < W:
            arr[y, x] = np.minimum(arr[y, x] + color * brightness, 255)
        return

    # Gaussian core
    r_max = 3 if size_class == 1 else 8
    for dy in range(-r_max, r_max + 1):
        for dx in range(-r_max, r_max + 1):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W:
                r = math.sqrt(dx*dx + dy*dy)
                sigma = 1.2 if size_class == 1 else 2.8
                g = math.exp(-0.5 * (r / sigma) ** 2) * brightness
                arr[ny, nx] = np.minimum(arr[ny, nx] + color * g, 255)

    if size_class < 2:
        return

    # Large soft halo
    halo_r = 18
    for dy in range(-halo_r, halo_r + 1):
        for dx in range(-halo_r, halo_r + 1):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W:
                r = math.sqrt(dx*dx + dy*dy)
                if r > halo_r:
                    continue
                g = math.exp(-0.5 * (r / 7.0) ** 2) * brightness * 0.18
                arr[ny, nx] = np.minimum(arr[ny, nx] + color * g, 255)

    # 4-point diffraction spikes
    for length, axis in [(22, 'x'), (22, 'y'), (12, 'diag1'), (12, 'diag2')]:
        for d in range(-length, length + 1):
            if d == 0:
                continue
            if axis == 'x':
                ny, nx = y, x + d
            elif axis == 'y':
                ny, nx = y + d, x
            elif axis == 'diag1':
                ny, nx = y + d, x + d
            else:
                ny, nx = y + d, x - d
            if 0 <= ny < H and 0 <= nx < W:
                fade = (1 - abs(d) / length) ** 2 * brightness * 0.22
                arr[ny, nx] = np.minimum(arr[ny, nx] + color * fade, 255)

# Generate stars in three classes
star_colors = [TEXT, LAVEND, BLUE, SAPPH, MAUVE, PINK]

# 600 tiny background stars
for _ in range(600):
    sx = srng.randint(0, W-1)
    sy = srng.randint(0, H-1)
    br = srng.uniform(0.25, 0.7)
    col = star_colors[srng.randint(0, len(star_colors)-1)]
    add_star(arr, sx, sy, br, col, 0)

# 180 small glowing stars
for _ in range(180):
    sx = srng.randint(0, W-1)
    sy = srng.randint(0, H-1)
    br = srng.uniform(0.55, 0.95)
    col = star_colors[srng.randint(0, len(star_colors)-1)]
    add_star(arr, sx, sy, br, col, 1)

# 28 bright stars with halos and spikes
bright_positions = [(srng.randint(40, W-40), srng.randint(40, H-40)) for _ in range(28)]
for sx, sy in bright_positions:
    br = srng.uniform(0.8, 1.1)
    col = star_colors[srng.randint(0, 3)]   # prefer cooler colors
    add_star(arr, sx, sy, br, col, 2)

arr = np.clip(arr, 0, 255).astype(np.uint8)
img = Image.fromarray(arr, "RGB")

# ═══════════════════════════════════════════════════════════════════════════
# 5. VIGNETTE  — strong corners for depth
# ═══════════════════════════════════════════════════════════════════════════
arr2 = np.array(img, dtype=np.float32)
cx2, cy2 = W / 2.0, H / 2.0
dist_v = np.sqrt(((XX - cx2) / (W * 0.52))**2 + ((YY - cy2) / (H * 0.52))**2)
vign = np.clip(1.0 - dist_v * 0.50, 0.48, 1.0)[:, :, None]
arr2 = arr2 * vign
arr2 = np.clip(arr2, 0, 255).astype(np.uint8)
img = Image.fromarray(arr2, "RGB")

# ═══════════════════════════════════════════════════════════════════════════
# 6. CHROMATIC EDGE GLOW — very faint mauve rim at top
# ═══════════════════════════════════════════════════════════════════════════
glow = Image.new("RGB", (W, H), (0, 0, 0))
from PIL import ImageDraw
gd = ImageDraw.Draw(glow)
for i in range(60):
    alpha = int((1 - i / 60) ** 2 * 28)
    c = (int(MAUVE[0] * alpha / 255), int(MAUVE[1] * alpha / 255), int(MAUVE[2] * alpha / 255))
    gd.rectangle([i, i, W - i - 1, 0 + i], fill=c)
glow = glow.filter(ImageFilter.GaussianBlur(radius=12))

arr3 = np.array(img, dtype=np.float32) + np.array(glow, dtype=np.float32) * 0.6
arr3 = np.clip(arr3, 0, 255).astype(np.uint8)
img = Image.fromarray(arr3, "RGB")

out = "/home/nekojidev/Pictures/Wallpapers/catppuccin-ultra-aurora.png"
img.save(out, "PNG")
print(f"Saved {W}x{H} → {out}")
