"""
Abstract ribbon-curve cover image renderer.

Textless covers, 1200x400, warm cream background, gold-to-coral gradient
ribbon drawn as one of four deterministic curve types.

Example:
    from render_cover import create_cover
    path = create_cover('my-post-slug')
"""
import hashlib
import os
import tempfile

from PIL import Image, ImageDraw, ImageFilter


# ── Design constants ─────────────────────────────────────────────────────────
BG           = (253, 245, 238)   # #FDF5EE warm cream
RIBBON_START = (232, 183, 109)   # #E8B76D gold
RIBBON_END   = (212, 112, 87)    # #D47057 coral
RIBBON_W     = 48
W, H         = 1200, 400
BLUR_RADIUS  = 10

DEFAULT_OUTPUT_DIR = os.path.join(tempfile.gettempdir(), "blog-covers")


def _bezier(p0, p1, p2, p3, n=400):
    """Return a list of points along a cubic Bezier curve."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
        pts.append((int(x), int(y)))
    return pts


def _draw_gradient_ribbon(overlay, pts, c_start, c_end, width):
    """Connect points with a gradient ribbon."""
    draw = ImageDraw.Draw(overlay)
    n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        r = int(c_start[0] + t * (c_end[0] - c_start[0]))
        g = int(c_start[1] + t * (c_end[1] - c_start[1]))
        b = int(c_start[2] + t * (c_end[2] - c_start[2]))
        draw.line([pts[i], pts[i + 1]], fill=(r, g, b, 230), width=width)


def slug_to_seed(slug):
    """Deterministic seed (0-99) from a slug."""
    return int(hashlib.md5(slug.encode("utf-8")).hexdigest(), 16) % 100


def create_cover(slug, seed=None, output_dir=None):
    """
    Create a cover image and return the saved path.

    seed % 4 picks the curve:
      0 → s-wave        (one S-shaped wave left-to-right)
      1 → arch          (a single arch from bottom-left through top to bottom-right)
      2 → double-wave   (two parallel waves)
      3 → diagonal      (diagonal curve from top-left to bottom-right)
    """
    if output_dir is None:
        output_dir = DEFAULT_OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)

    if seed is None:
        seed = slug_to_seed(slug)

    img = Image.new("RGB", (W, H), BG)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    curve_type = seed % 4

    if curve_type == 0:        # s-wave
        pts = _bezier((-40, 220), (320, 90), (880, 330), (1240, 195))
        _draw_gradient_ribbon(overlay, pts, RIBBON_START, RIBBON_END, RIBBON_W)
    elif curve_type == 1:      # arch
        pts = _bezier((-40, H + 20), (240, -30), (960, -30), (W + 40, H + 20))
        _draw_gradient_ribbon(overlay, pts, RIBBON_START, RIBBON_END, RIBBON_W)
    elif curve_type == 2:      # double-wave
        pts1 = _bezier((-40, 135), (400, 55),  (800, 200), (W + 40, 120))
        pts2 = _bezier((-40, 285), (400, 355), (800, 245), (W + 40, 310))
        _draw_gradient_ribbon(overlay, pts1, RIBBON_START, RIBBON_END, RIBBON_W)
        _draw_gradient_ribbon(overlay, pts2, RIBBON_START, RIBBON_END, RIBBON_W)
    else:                       # diagonal
        pts = _bezier((-40, 45), (380, 140), (820, 258), (W + 40, 365))
        _draw_gradient_ribbon(overlay, pts, RIBBON_START, RIBBON_END, RIBBON_W)

    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=BLUR_RADIUS))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    out_path = os.path.join(output_dir, f"{slug}_cover_v1.png")
    img.save(out_path, "PNG")
    return out_path


if __name__ == "__main__":
    import sys
    slug = sys.argv[1] if len(sys.argv) > 1 else "test-cover"
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else None
    print(create_cover(slug, seed))
