#!/usr/bin/env python3
"""Generate the Headbop Maker 1200x630 social card and patch its meta tags.

Run from the repository root after headbop-site.zip has been unzipped to dist/.
Uses only Pillow and fonts shipped with the GitHub Actions Ubuntu runner.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path("dist")
OUT = ROOT / "assets" / "og-cover.jpg"
W, H = 1200, 630

BG = (13, 14, 17)
INK = (245, 246, 248)
INK2 = (226, 231, 238)
MUTED = (139, 148, 163)
LIME = (196, 245, 66)


def pick_font(bold=True):
    candidates = []
    if bold:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Avenir Next.ttc",
        ]
    else:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Avenir Next.ttc",
        ]
    for path in candidates:
        if Path(path).exists():
            return path
    raise RuntimeError("No usable sans-serif font found")


BOLD = pick_font(True)
REGULAR = pick_font(False)


def font(size, bold=True):
    path = BOLD if bold else REGULAR
    try:
        if path.endswith("Avenir Next.ttc"):
            return ImageFont.truetype(path, size, index=8 if bold else 5)
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(path, size)


def fit(text, max_width, size, bold=True, min_size=14):
    """Shrink a single line until it fits max_width."""
    while size > min_size:
        f = font(size, bold)
        if ImageDraw.Draw(Image.new("RGB", (10, 10))).textlength(text, font=f) <= max_width:
            return f
        size -= 1
    return font(min_size, bold)


def build_card():
    base = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse((780, -260, 1420, 300), fill=(44, 58, 16))
    g.ellipse((-300, 330, 260, 760), fill=(65, 24, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.blend(base, glow, 0.52).convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(34, W, 56):
        for y in range(34, H, 56):
            od.ellipse((x, y, x + 2, y + 2), fill=(255, 255, 255, 20))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    # Small top label
    label = "FREE BROWSER TOOL"
    f_label = fit(label, 280, 17, True)
    tw = d.textlength(label, font=f_label)
    pill = (76, 68, 76 + 40 + tw + 22, 68 + 38)
    pill_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill_layer)
    pd.rounded_rectangle(pill, radius=19, fill=(196, 245, 66, 26), outline=(196, 245, 66, 95), width=1)
    pd.ellipse((pill[0] + 17, pill[1] + 15, pill[0] + 25, pill[1] + 23), fill=LIME + (255,))
    img = Image.alpha_composite(img, pill_layer)
    d = ImageDraw.Draw(img)
    d.text((pill[0] + 33, pill[1] + 8), label, font=f_label, fill=(210, 245, 120))

    # Main title, fitted so wider system fonts still fit the left column
    f_brand = fit("Headbop", 690, 126, True)
    d.text((72, 124), "Headbop", font=f_brand, fill=INK)
    d.text((72, 247), "Maker", font=fit("Maker", 690, 126, True), fill=LIME)

    # Subhead
    f_sub = fit("Turn any photo into a beat-synced", 690, 33, False)
    d.text((79, 410), "Turn any photo into a beat-synced", font=f_sub, fill=INK2)
    d.text((79, 455), "head bop video — right in your browser.", font=fit("head bop video — right in your browser.", 690, 33, False), fill=INK2)

    # Divider and feature line
    d.line((79, 520, 660, 520), fill=(255, 255, 255, 32), width=1)
    f_feat = fit("4K MP4   ·   GIF   ·   Transparent WebM   ·   No watermark", 690, 18, True)
    d.text((79, 540), "4K MP4   ·   GIF   ·   Transparent WebM   ·   No watermark", font=f_feat, fill=MUTED)

    # Portrait from the site's own gallery asset
    src_path = ROOT / "assets" / "gallery" / "solo.webp"
    if src_path.exists():
        src = Image.open(src_path).convert("RGB")
        crop = src.crop((160, 190, 710, 740)).resize((430, 430), Image.LANCZOS)
        mask = Image.new("L", (430, 430), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 429, 429), fill=255)
        circle = Image.new("RGBA", (430, 430), (0, 0, 0, 0))
        circle.paste(crop, (0, 0), mask)
        cx, cy, r = 946, 302, 176
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse((cx - r - 28, cy - r - 28, cx + r + 28, cy + r + 28), outline=(196, 245, 66, 55), width=2)
        rd.ellipse((cx - r - 11, cy - r - 11, cx + r + 11, cy + r + 11), fill=(196, 245, 66, 18), outline=(196, 245, 66, 190), width=3)
        img = Image.alpha_composite(img, ring)
        por = circle.resize((2 * r, 2 * r), Image.LANCZOS)
        img.alpha_composite(por, (cx - r, cy - r))

        # Beat-synced badge
        badge_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(badge_layer)
        bx0, by0 = cx - 102, cy + r - 24
        bd.rounded_rectangle((bx0, by0, bx0 + 204, by0 + 44), radius=22, fill=(13, 14, 17, 235), outline=(196, 245, 66, 180), width=1)
        for i, h in enumerate([10, 18, 26, 14, 22, 9]):
            x = bx0 + 17 + i * 9
            bd.rounded_rectangle((x, by0 + 22 - h // 2, x + 4, by0 + 22 + h // 2), radius=2, fill=LIME + (255,))
        bd.text((bx0 + 80, by0 + 12), "BEAT-SYNCED", font=fit("BEAT-SYNCED", 110, 15, True), fill=(232, 245, 200))
        img = Image.alpha_composite(img, badge_layer)

    d = ImageDraw.Draw(img)
    d.text((W - 76, H - 52), "headbop.bgvideoremover.com", font=font(16, True), fill=(120, 128, 142), anchor="ra")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, "JPEG", quality=64, optimize=True, progressive=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


def patch_meta():
    p = ROOT / "index.html"
    s = p.read_text()
    old_url = "https://bgvideoremover.com/assets/og-cover.jpg"
    new_url = "https://headbop.bgvideoremover.com/assets/og-cover.jpg"
    if old_url not in s and new_url not in s:
        raise RuntimeError("og:image URL not found in dist/index.html")
    s = s.replace(old_url, new_url)
    s = s.replace(
        'content="Headbop Maker — free browser tool, nothing uploaded"',
        'content="Headbop Maker — turn any photo into a beat-synced head bop video"',
    )
    p.write_text(s)
    print("patched og:image and twitter:image")


if __name__ == "__main__":
    try:
        build_card()
        patch_meta()
    except Exception as exc:
        print(f"OG generation failed: {exc}", file=sys.stderr)
        raise
