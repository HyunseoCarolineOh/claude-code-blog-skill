"""
Body card image renderer.

Two card types:
  - render_light_card(): Light Frame — for tables, comparisons, checklists, schedules
  - render_dark_card():  Dark Frame  — for flows, schemas, rejection criteria

Example:
    from render_cards import render_light_card, render_dark_card

    render_light_card(
        badge_text='TABLE',
        title='Storage option comparison',
        subtitle='anon-key writes',
        rows=[
            {'label': 'MCP SQL', 'value': 'Quick read/publish', 'status': 'ok'},
            {'label': 'Python REST', 'value': 'Body-safe writes', 'status': 'ok'},
        ],
        output_path='/tmp/storage-comparison.png',
    )
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

# ── Color palette (artprep-inspired) ─────────────────────────────────────────
ORANGE       = (255, 92, 43)    # #FF5C2B — primary accent
ORANGE_LIGHT = (255, 245, 239)  # #FFF5EF — highlighted row background
DARK_BG      = (24, 24, 27)     # #18181B — Dark Frame header
WHITE        = (255, 255, 255)
GRAY_TEXT    = (107, 114, 128)  # #6B7280
DARK_TEXT    = (24, 24, 27)
BORDER_LINE  = (229, 231, 235)  # #E5E7EB

# ── Font discovery (cross-platform) ──────────────────────────────────────────
_BOLD_CANDIDATES = [
    "C:/Windows/Fonts/malgunbd.ttf",                            # Windows — Malgun Gothic Bold
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",               # macOS
    "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",      # Linux
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",      # Linux fallback
]
_REGULAR_CANDIDATES = [
    "C:/Windows/Fonts/malgun.ttf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]


def _find_font(bold=False):
    """Return the first existing font path on this system, or None."""
    for path in (_BOLD_CANDIDATES if bold else _REGULAR_CANDIDATES):
        if os.path.exists(path):
            return path
    return None


def _truetype(path, size):
    """Load a TrueType font, falling back to PIL default if not found."""
    if path and os.path.exists(path):
        return ImageFont.truetype(path, size)
    sys.stderr.write(
        "[warn] No Korean font found; falling back to PIL default. "
        "Install Malgun Gothic (Windows), Apple SD Gothic Neo (macOS), or NanumGothic (Linux) "
        "for Korean rendering.\n"
    )
    return ImageFont.load_default()


# Font size minimums — never go below
MIN_FONT_TITLE = 28
MIN_FONT_LABEL = 22
MIN_FONT_BODY  = 18
MIN_FONT_BADGE = 16

# Corner safety
CARD_RADIUS = 12
SAFE_PAD    = CARD_RADIUS + 20  # 32px


def load_fonts():
    """Bundle of fonts used by both card renderers."""
    bold_path = _find_font(bold=True)
    reg_path  = _find_font(bold=False) or bold_path

    bold       = _truetype(bold_path, 22)
    bold_title = _truetype(bold_path, MIN_FONT_TITLE)
    bold_label = _truetype(bold_path, MIN_FONT_LABEL)
    reg_body   = _truetype(reg_path,  MIN_FONT_BODY)
    reg_sub    = _truetype(reg_path,  14)
    badge_font = _truetype(bold_path, MIN_FONT_BADGE)
    return bold_title, bold_label, reg_body, reg_sub, badge_font, bold


def _verify_no_clipping(img, radius, skip_corners=()):
    """
    Warn if content pixels intrude on rounded corners.
    Messages go to stderr in ASCII to avoid Windows cp949 console issues.
    skip_corners: corner names to skip (e.g. Dark Frame headers fill top-left/top-right by design).
    """
    W, H = img.size
    margin = radius + 8
    corners = [
        ("top-left",     img.crop((0,          0,          margin, margin))),
        ("top-right",    img.crop((W - margin, 0,          W,      margin))),
        ("bottom-left",  img.crop((0,          H - margin, margin, H))),
        ("bottom-right", img.crop((W - margin, H - margin, W,      H))),
    ]
    for name, corner in corners:
        if name in skip_corners:
            continue
        arr = corner.convert("RGBA")
        non_transparent = [
            p for p in arr.getdata()
            if p[3] > 30 and p[:3] != (255, 255, 255)
        ]
        if len(non_transparent) > 20:
            sys.stderr.write(
                f"[warn] {name} corner has {len(non_transparent)} content pixels - clipping risk\n"
            )


def _render_status_badge(draw, text, x, y, font, width=120, height=28):
    """Status badges with semantic colors. Falls back to gray for unknown labels."""
    colors = {
        "ok":      (34, 197, 94),    # green
        "todo":    (249, 115, 22),   # orange
        "missing": (239, 68, 68),    # red
        "fixed":   (59, 130, 246),   # blue
        "review":  (168, 85, 247),   # purple
    }
    bg = colors.get(text.lower(), (156, 163, 175))
    light_bg = tuple(min(255, c + 180) for c in bg)

    draw.rounded_rectangle([x, y, x + width, y + height], radius=6, fill=(*light_bg, 255))
    b = draw.textbbox((0, 0), text, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    draw.text((x + (width - tw) // 2, y + (height - th) // 2), text, font=font, fill=(*bg, 255))


# ── Light Frame ──────────────────────────────────────────────────────────────
def render_light_card(badge_text, title, subtitle, rows, output_path, card_width=960):
    """
    rows entry keys:
      label     (required)  — row title
      value     (optional)  — value/description text
      note      (optional)  — alternative to value (orange when highlight=True)
      status    (optional)  — status badge label
      highlight (optional)  — True for peach background highlight
    """
    bold_title, bold_label, reg_body, reg_sub, badge_font, _bold = load_fonts()

    HEADER_H = 90
    SEP_H    = 2
    ROW_H    = 62
    BOTTOM_PAD = SAFE_PAD

    W = card_width
    H = HEADER_H + SEP_H + ROW_H * len(rows) + BOTTOM_PAD

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw   = ImageDraw.Draw(canvas)

    draw.rounded_rectangle([0, 0, W - 1, H - 1], radius=CARD_RADIUS, fill=(*WHITE, 255))

    bx = SAFE_PAD
    by = (HEADER_H - 44) // 2
    draw.rounded_rectangle([bx, by, bx + 44, by + 44], radius=6, fill=(*ORANGE, 255))
    b_bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
    b_tw, b_th = b_bbox[2] - b_bbox[0], b_bbox[3] - b_bbox[1]
    draw.text((bx + (44 - b_tw) // 2, by + (44 - b_th) // 2),
              badge_text, font=badge_font, fill=(*WHITE, 255))

    tx = bx + 56
    draw.text((tx, by + 2),  title,    font=bold_title, fill=(*DARK_TEXT, 255))
    draw.text((tx, by + 36), subtitle, font=reg_sub,    fill=(*GRAY_TEXT, 255))

    sep_y = HEADER_H
    draw.line([(SAFE_PAD, sep_y), (W - SAFE_PAD, sep_y)], fill=(*ORANGE, 255), width=SEP_H)

    content_y = sep_y + SEP_H
    for i, row in enumerate(rows):
        ry = content_y + i * ROW_H
        is_last = i == len(rows) - 1

        if row.get("highlight"):
            inner_l = CARD_RADIUS if is_last else 0
            inner_r = CARD_RADIUS if is_last else 0
            draw.rectangle([inner_l, ry, W - inner_r, ry + ROW_H - 1], fill=(*ORANGE_LIGHT, 255))

        if not is_last:
            draw.line([(SAFE_PAD, ry + ROW_H), (W - SAFE_PAD, ry + ROW_H)],
                      fill=(*BORDER_LINE, 255), width=1)

        text_y = ry + (ROW_H - MIN_FONT_LABEL) // 2

        label_color = ORANGE if row.get("highlight") else DARK_TEXT
        draw.text((SAFE_PAD, text_y), row.get("label", ""),
                  font=bold_label, fill=(*label_color, 255))

        if row.get("value"):
            draw.text((SAFE_PAD + 280, text_y + 2), row["value"],
                      font=reg_body, fill=(*GRAY_TEXT, 255))

        if row.get("note"):
            note_color = ORANGE if row.get("highlight") else GRAY_TEXT
            draw.text((SAFE_PAD + 280, text_y + 2), row["note"],
                      font=reg_body, fill=(*note_color, 255))

        if row.get("status"):
            _render_status_badge(draw, row["status"],
                                 W - SAFE_PAD - 130, ry + (ROW_H - 28) // 2, badge_font)

    _verify_no_clipping(canvas, CARD_RADIUS)

    result = Image.new("RGB", (W, H), WHITE)
    result.paste(canvas, mask=canvas.split()[3])
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    result.save(output_path, "PNG")
    return output_path


# ── Dark Frame ───────────────────────────────────────────────────────────────
def render_dark_card(badge_text, title, rows, output_path, card_width=960, badge_color=None):
    """
    rows entry keys:
      label    (required) — row title
      desc     (optional) — description text
      tags     (optional) — gray tag badges on the right (max 3)
      severity (optional) — 'high'(red) / 'medium'(orange) / 'low'(yellow) left dot
    """
    bold_title, bold_label, reg_body, _reg_sub, badge_font, _bold = load_fonts()

    badge_color = badge_color or ORANGE
    HEADER_H = 68
    ROW_H    = 68
    BOTTOM_PAD = SAFE_PAD

    W = card_width
    H = HEADER_H + ROW_H * len(rows) + BOTTOM_PAD

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw   = ImageDraw.Draw(canvas)

    draw.rounded_rectangle([0, 0, W - 1, H - 1], radius=CARD_RADIUS, fill=(*WHITE, 255))

    header_mask = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hm_draw = ImageDraw.Draw(header_mask)
    hm_draw.rounded_rectangle([0, 0, W - 1, HEADER_H + CARD_RADIUS],
                              radius=CARD_RADIUS, fill=(*DARK_BG, 255))
    hm_draw.rectangle([0, HEADER_H, W - 1, HEADER_H + CARD_RADIUS], fill=(*DARK_BG, 255))
    canvas = Image.alpha_composite(canvas, header_mask)
    draw = ImageDraw.Draw(canvas)

    bx = SAFE_PAD
    by = (HEADER_H - 28) // 2
    b_bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
    b_tw = b_bbox[2] - b_bbox[0]
    bp_h, bp_v = 14, 6
    draw.rounded_rectangle([bx, by, bx + b_tw + bp_h * 2, by + 28],
                           radius=6, fill=(*badge_color, 255))
    draw.text((bx + bp_h, by + bp_v), badge_text, font=badge_font, fill=(*WHITE, 255))

    badge_end_x = bx + b_tw + bp_h * 2 + 16
    draw.text((badge_end_x, (HEADER_H - MIN_FONT_TITLE) // 2),
              title, font=bold_title, fill=(*WHITE, 255))

    severity_colors = {
        "high":   (239, 68, 68),
        "medium": (249, 115, 22),
        "low":    (234, 179, 8),
    }

    for i, row in enumerate(rows):
        ry = HEADER_H + i * ROW_H
        is_last = i == len(rows) - 1

        if not is_last:
            draw.line([(SAFE_PAD, ry + ROW_H), (W - SAFE_PAD, ry + ROW_H)],
                      fill=(*BORDER_LINE, 255), width=1)

        text_y = ry + (ROW_H - MIN_FONT_LABEL) // 2

        if row.get("severity"):
            dot_color = severity_colors.get(row["severity"], GRAY_TEXT)
            dot_x = SAFE_PAD
            draw.ellipse([dot_x, text_y + 4, dot_x + 14, text_y + 18], fill=(*dot_color, 255))
            label_x = dot_x + 24
        else:
            label_x = SAFE_PAD

        draw.text((label_x, text_y), row.get("label", ""),
                  font=bold_label, fill=(*DARK_TEXT, 255))

        if row.get("desc"):
            draw.text((label_x + 300, text_y + 2), row["desc"],
                      font=reg_body, fill=(*GRAY_TEXT, 255))

        if row.get("tags"):
            tx = W - SAFE_PAD - 180
            for tag in row["tags"][:3]:
                t_bbox = draw.textbbox((0, 0), tag, font=badge_font)
                t_tw = t_bbox[2] - t_bbox[0]
                draw.rounded_rectangle([tx, ry + 20, tx + t_tw + 16, ry + 20 + 28],
                                       radius=5, fill=(243, 244, 246, 255))
                draw.text((tx + 8, ry + 24), tag, font=badge_font, fill=(*GRAY_TEXT, 255))
                tx += t_tw + 24

    # Dark Frame headers fill top-left/top-right corners by design — skip those.
    _verify_no_clipping(canvas, CARD_RADIUS, skip_corners=("top-left", "top-right"))

    result = Image.new("RGB", (W, H), WHITE)
    result.paste(canvas, mask=canvas.split()[3])
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    result.save(output_path, "PNG")
    return output_path
