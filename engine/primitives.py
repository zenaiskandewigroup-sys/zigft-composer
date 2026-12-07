import os
import tempfile
import urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from config import (
    PAL_INK,
    PAL_OLIVE,
    PAL_OLIVE_TINT,
    PAL_OFFWHITE,
    PAL_TERRA,
    PAL_BLUSH,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_FONT_DIR = os.path.join(BASE_DIR, "fonts")
TMP_FONT_DIR = os.path.join(tempfile.gettempdir(), "zigft_fonts")


def _ensure_writable_font_dir() -> str:
    try:
        os.makedirs(TMP_FONT_DIR, exist_ok=True)
        return TMP_FONT_DIR
    except Exception:
        return "/tmp"


def get_font(size: int, bold: bool = False, serif: bool = False) -> ImageFont.FreeTypeFont:
    """Mengambil font editorial serif & sans-serif dengan dukungan penuh Vercel & lokal."""
    if serif:
        filename = "PlayfairDisplay-Bold.ttf" if bold else "PlayfairDisplay-Regular.ttf"
        url = (
            "https://raw.githubusercontent.com/google/fonts/main/ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf"
        )
    else:
        filename = "PlusJakartaSans-Bold.ttf" if bold else "PlusJakartaSans-Regular.ttf"
        url = (
            "https://raw.githubusercontent.com/tokotype/PlusJakartaSans/master/fonts/ttf/PlusJakartaSans-Bold.ttf"
            if bold
            else "https://raw.githubusercontent.com/tokotype/PlusJakartaSans/master/fonts/ttf/PlusJakartaSans-Regular.ttf"
        )

    repo_path = os.path.join(REPO_FONT_DIR, filename)
    writable_dir = _ensure_writable_font_dir()
    tmp_path = os.path.join(writable_dir, filename)

    if not os.path.exists(repo_path) and not os.path.exists(tmp_path):
        try:
            urllib.request.urlretrieve(url, tmp_path)
        except Exception:
            pass

    candidates = [repo_path, tmp_path]
    if serif:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
            if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/system/fonts/NotoSerif-Bold.ttf" if bold else "/system/fonts/NotoSerif-Regular.ttf",
            "C:\\Windows\\Fonts\\georgiab.ttf" if bold else "C:\\Windows\\Fonts\\georgia.ttf",
        ]
    else:
        candidates += [
            "/system/fonts/Roboto-Bold.ttf" if bold else "/system/fonts/Roboto-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
        ]

    for path in candidates:
        if os.path.exists(path):
            try:
                fnt = ImageFont.truetype(path, size=size)
                if bold:
                    try:
                        fnt.set_variation_by_name("Bold")
                    except Exception:
                        pass
                return fnt
            except Exception:
                continue

    return ImageFont.load_default()


def wrap_text(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int
) -> list[str]:
    words = text.strip().split()
    if not words:
        return []
    lines = []
    current = words[0]
    for word in words[1:]:
        test = f"{current} {word}"
        bbox = draw.textbbox((0, 0), test, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_spaced_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    center_x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: int = 6,
) -> int:
    chars = list(text.strip())
    if not chars:
        return 0
    widths = []
    max_h = 0
    for ch in chars:
        b = draw.textbbox((0, 0), ch, font=font)
        widths.append(b[2] - b[0])
        max_h = max(max_h, b[3] - b[1])
    total_w = sum(widths) + tracking * (len(chars) - 1)
    cursor_x = center_x - (total_w // 2)
    for ch, cw in zip(chars, widths):
        draw.text((cursor_x, y), ch, font=font, fill=fill)
        cursor_x += cw + tracking
    return max_h


def draw_check_icon(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    radius: int = 11,
    bg_col: tuple[int, int, int, int] = PAL_OLIVE_TINT,
    fg_col: tuple[int, int, int, int] = PAL_OLIVE,
) -> None:
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=bg_col)
    s = max(4, int(radius * 0.45))
    p1 = (cx - s, cy)
    p2 = (cx - int(s * 0.2), cy + int(s * 0.75))
    p3 = (cx + int(s * 1.1), cy - int(s * 0.7))
    draw.line([p1, p2, p3], fill=fg_col, width=max(2, radius // 5), joint="curve")


def draw_cross_icon(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    radius: int = 11,
    bg_col: tuple[int, int, int, int] = PAL_BLUSH,
    fg_col: tuple[int, int, int, int] = PAL_TERRA,
) -> None:
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=bg_col)
    s = max(4, int(radius * 0.42))
    w = max(2, radius // 5)
    draw.line([(cx - s, cy - s), (cx + s, cy + s)], fill=fg_col, width=w)
    draw.line([(cx + s, cy - s), (cx - s, cy + s)], fill=fg_col, width=w)


def apply_rounded_corners(img: Image.Image, radius: int) -> Image.Image:
    img = img.convert("RGBA")
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=radius, fill=255)
    alpha = img.getchannel("A")
    combined = Image.composite(alpha, Image.new("L", img.size, 0), mask)
    img.putalpha(combined)
    return img


def draw_cta_pill(
    canvas: Image.Image,
    text: str,
    center_x: int | None,
    left_x: int | None,
    y: int,
    bg_rgba: tuple[int, int, int, int] = PAL_INK,
    fg_rgba: tuple[int, int, int, int] = PAL_OFFWHITE,
    height: int = 62,
) -> None:
    if not text.strip():
        return
    draw = ImageDraw.Draw(canvas)
    font_cta = get_font(22, bold=True, serif=False)
    ct = text.strip()
    cb = draw.textbbox((0, 0), ct, font=font_cta)
    tw, th = cb[2] - cb[0], cb[3] - cb[1]
    cta_w = tw + 92
    cta_x = (center_x - cta_w // 2) if center_x is not None else (left_x or 72)

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    s_draw.rounded_rectangle(
        (cta_x, y + 6, cta_x + cta_w, y + height + 6),
        radius=height // 2,
        fill=(24, 23, 21, 52),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=10))
    canvas.alpha_composite(shadow)

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((cta_x, y, cta_x + cta_w, y + height), radius=height // 2, fill=bg_rgba)
    tx = cta_x + 32
    ty = y + (height - th) // 2 - 2
    draw.text((tx, ty), ct, font=font_cta, fill=fg_rgba)

    ax = tx + tw + 14
    ay = y + height // 2
    draw.line([(ax, ay), (ax + 16, ay)], fill=fg_rgba, width=3)
    draw.line([(ax + 10, ay - 5), (ax + 16, ay)], fill=fg_rgba, width=3)
    draw.line([(ax + 10, ay + 5), (ax + 16, ay)], fill=fg_rgba, width=3)


def draw_domain_watermark(
    draw: ImageDraw.ImageDraw,
    domain_label: str,
    center_x: int | None,
    left_x: int | None,
    y: int,
    fill: tuple[int, int, int, int] = PAL_OLIVE,
) -> None:
    clean_url = (domain_label or "v0-zigft.vercel.app").strip()
    if not clean_url:
        return
    f_dom = get_font(17, bold=True, serif=False)
    ub = draw.textbbox((0, 0), clean_url, font=f_dom)
    uw = ub[2] - ub[0]
    x = (center_x - uw // 2) if center_x is not None else (left_x or 72)
    draw.text((x, y), clean_url, font=f_dom, fill=fill)
