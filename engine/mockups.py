import io
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from config import (
    PAL_SAND,
    PAL_STONE,
    PAL_ALABASTER,
    PAL_TAUPE_LINE,
    PAL_UMBER,
    PAL_OLIVE,
)
from engine.primitives import get_font, apply_rounded_corners


def solve_perspective_coeffs(
    src_pts: list[tuple[float, float]], dst_pts: list[tuple[float, float]]
) -> tuple[float, ...]:
    matrix = []
    for (xs, ys), (xd, yd) in zip(src_pts, dst_pts):
        matrix.append([xd, yd, 1.0, 0.0, 0.0, 0.0, -xs * xd, -xs * yd, xs])
        matrix.append([0.0, 0.0, 0.0, xd, yd, 1.0, -ys * xd, -ys * yd, ys])
    n = 8
    for i in range(n):
        max_row = max(range(i, n), key=lambda r: abs(matrix[r][i]))
        matrix[i], matrix[max_row] = matrix[max_row], matrix[i]
        pivot = matrix[i][i]
        if abs(pivot) < 1e-12:
            continue
        for j in range(i, n + 1):
            matrix[i][j] /= pivot
        for r in range(n):
            if r != i:
                factor = matrix[r][i]
                for j in range(i, n + 1):
                    matrix[r][j] -= factor * matrix[i][j]
    return tuple(matrix[i][n] for i in range(n))


def render_clean_viewport(
    screenshot_bytes: bytes | None,
    width: int,
    height: int,
    dark_mode: bool = False,
    border_col: tuple[int, int, int, int] = PAL_TAUPE_LINE,
    radius: int = 18,
    domain_label: str = "v0-zigft.vercel.app",
    show_chrome: bool = True,
) -> Image.Image:
    """Merender screenshot website tanpa memotong tepi kiri-kanan layar desktop."""
    if not show_chrome:
        card = Image.new("RGBA", (width, height), (28, 27, 25, 255) if dark_mode else PAL_ALABASTER)
        if screenshot_bytes:
            shot = Image.open(io.BytesIO(screenshot_bytes)).convert("RGB")
            shot_fit = ImageOps.fit(shot, (width, height), method=Image.Resampling.LANCZOS, centering=(0.5, 0.0))
            card.paste(shot_fit.convert("RGBA"), (0, 0))
        else:
            draw = ImageDraw.Draw(card)
            fg = get_font(20, bold=True, serif=False)
            gt = "UPLOAD SCREENSHOT WEBSITE ZIGFT STUDIO"
            gb = draw.textbbox((0, 0), gt, font=fg)
            draw.text(((width - (gb[2] - gb[0])) // 2, height // 2 - 12), gt, font=fg, fill=PAL_OLIVE)
        if radius > 0:
            card = apply_rounded_corners(card, radius=radius)
            b_draw = ImageDraw.Draw(card)
            b_draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=radius, outline=border_col, width=2)
        return card

    stage = Image.new("RGBA", (width, height), (28, 27, 25, 255) if dark_mode else PAL_STONE)
    s_draw = ImageDraw.Draw(stage)
    for gx in range(24, width, 34):
        for gy in range(24, height, 34):
            s_draw.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=PAL_TAUPE_LINE)

    chrome_h = 34
    if screenshot_bytes:
        shot = Image.open(io.BytesIO(screenshot_bytes)).convert("RGB")
        shot_ratio = shot.width / max(1, shot.height)
        avail_inner_h = max(80, height - chrome_h)
        box_ratio = width / avail_inner_h

        if shot_ratio > box_ratio * 1.10:
            padded_w = width - 40
            scaled_padded_h = int(padded_w / shot_ratio)
            if chrome_h + scaled_padded_h < height - 24:
                win_w = padded_w
                inner_h = scaled_padded_h
                win_h = chrome_h + inner_h
                shot_crop = shot.resize((win_w, inner_h), Image.Resampling.LANCZOS)
            else:
                win_w = width
                scaled_h = int(win_w / shot_ratio)
                inner_h = min(avail_inner_h, scaled_h)
                win_h = chrome_h + inner_h
                shot_resized = shot.resize((win_w, scaled_h), Image.Resampling.LANCZOS)
                shot_crop = shot_resized.crop((0, 0, win_w, inner_h))
        else:
            win_w = width
            win_h = height
            inner_h = avail_inner_h
            shot_crop = ImageOps.fit(
                shot, (win_w, inner_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.0)
            )
    else:
        win_w = width
        win_h = height
        inner_h = max(80, height - chrome_h)
        shot_crop = None

    win = Image.new("RGBA", (win_w, win_h), PAL_ALABASTER)
    w_draw = ImageDraw.Draw(win)
    w_draw.rectangle((0, 0, win_w, chrome_h), fill=PAL_ALABASTER)
    w_draw.line([(0, chrome_h - 1), (win_w, chrome_h - 1)], fill=PAL_TAUPE_LINE, width=1)

    dot_cols = [(198, 114, 104, 255), (214, 178, 108, 255), (126, 156, 118, 255)]
    for i, dc in enumerate(dot_cols):
        dx = 18 + i * 15
        dy = chrome_h // 2
        w_draw.ellipse((dx - 4, dy - 4, dx + 4, dy + 4), fill=dc)

    clean_dom = (domain_label or "v0-zigft.vercel.app").strip()
    f_dom = get_font(13, bold=True, serif=False)
    db = w_draw.textbbox((0, 0), clean_dom, font=f_dom)
    dw = db[2] - db[0]
    pill_w = min(win_w - 140, dw + 36)
    px1 = (win_w - pill_w) // 2
    w_draw.rounded_rectangle((px1, 6, px1 + pill_w, chrome_h - 6), radius=8, fill=PAL_SAND)
    w_draw.text(((win_w - dw) // 2, 9), clean_dom, font=f_dom, fill=PAL_UMBER)

    if shot_crop is not None:
        win.paste(shot_crop.convert("RGBA"), (0, chrome_h))
    else:
        fg = get_font(20, bold=True, serif=False)
        gt = "UPLOAD SCREENSHOT WEBSITE ZIGFT STUDIO"
        gb = w_draw.textbbox((0, 0), gt, font=fg)
        w_draw.text(
            ((win_w - (gb[2] - gb[0])) // 2, chrome_h + inner_h // 2 - 12),
            gt,
            font=fg,
            fill=PAL_OLIVE,
        )

    is_floating = win_w < width or win_h < height
    win_r = max(12, radius - 4) if is_floating else radius
    win = apply_rounded_corners(win, radius=win_r)
    wb_draw = ImageDraw.Draw(win)
    wb_draw.rounded_rectangle((0, 0, win_w - 1, win_h - 1), radius=win_r, outline=border_col, width=2)

    if is_floating:
        wx = (width - win_w) // 2
        wy = (height - win_h) // 2
        sh = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            (wx + 4, wy + 10, wx + win_w - 4, wy + win_h + 14), radius=win_r, fill=(24, 23, 21, 52)
        )
        stage = Image.alpha_composite(stage, sh.filter(ImageFilter.GaussianBlur(radius=14)))
        stage.paste(win, (wx, wy), win)
    else:
        stage.paste(win, (0, 0), win)

    if radius > 0:
        stage = apply_rounded_corners(stage, radius=radius)
        sb_draw = ImageDraw.Draw(stage)
        sb_draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=radius, outline=border_col, width=2)
    return stage


def render_studio_display(
    screenshot_bytes: bytes | None, target_width: int = 590
) -> Image.Image:
    aa = 2
    w = target_width * aa
    bezel = int(w * 0.020)
    chin_h = int(w * 0.082)
    screen_w = w - (bezel * 2)
    screen_h = int(screen_w / 1.66)
    head_h = bezel + screen_h + chin_h
    stand_h = int(w * 0.142)
    total_h = head_h + stand_h

    img = Image.new("RGBA", (w, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    neck_top_w = int(w * 0.16)
    neck_bot_w = int(w * 0.21)
    cx = w // 2
    neck_y1 = head_h - 6
    neck_y2 = total_h - int(stand_h * 0.14)
    for row in range(neck_y1, neck_y2):
        t = (row - neck_y1) / max(1, neck_y2 - neck_y1)
        cur_w = int(neck_top_w * (1 - t) + neck_bot_w * t)
        shade = int(176 + 34 * math.sin(t * math.pi))
        draw.line([(cx - cur_w // 2, row), (cx + cur_w // 2, row)], fill=(shade, shade - 3, shade - 7, 255))

    foot_w = int(w * 0.29)
    foot_h = max(12, int(stand_h * 0.15))
    draw.rounded_rectangle(
        (cx - foot_w // 2, total_h - foot_h, cx + foot_w // 2, total_h - 1),
        radius=6,
        fill=(210, 206, 198, 255),
        outline=(168, 163, 154, 255),
        width=2,
    )

    corner_r = int(w * 0.026)
    head_layer = Image.new("RGBA", (w, head_h), (22, 22, 24, 255))
    h_draw = ImageDraw.Draw(head_layer)
    chin_y = bezel + screen_h
    for row in range(chin_y, head_h):
        t = (row - chin_y) / max(1, chin_h - 1)
        val = int(218 - 16 * t)
        h_draw.line([(0, row), (w - 1, row)], fill=(val, val - 3, val - 7, 255))
    h_draw.line([(0, chin_y), (w - 1, chin_y)], fill=(150, 147, 140, 255), width=2)
    head_layer = apply_rounded_corners(head_layer, radius=corner_r)
    img.paste(head_layer, (0, 0), head_layer)
    draw.rounded_rectangle((0, 0, w - 1, head_h - 1), radius=corner_r, outline=(188, 183, 174, 255), width=3)

    scr = render_clean_viewport(
        screenshot_bytes, screen_w, screen_h, dark_mode=False, radius=0, show_chrome=False
    )
    img.paste(scr, (bezel, bezel), scr)
    return img.resize((w // aa, total_h // aa), Image.Resampling.LANCZOS)


def render_iphone_device(screenshot_bytes: bytes | None, target_width: int = 166) -> Image.Image:
    aa = 2
    w = target_width * aa
    h = int(w * 2.04)
    bezel = max(12, int(w * 0.044))
    radius = max(36, int(w * 0.145))

    phone = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(phone)
    p_draw.rounded_rectangle(
        (0, 0, w - 1, h - 1), radius=radius, fill=(34, 35, 38, 255), outline=(92, 94, 98, 255), width=3
    )
    p_draw.rounded_rectangle((4, 4, w - 5, h - 5), radius=radius - 4, fill=(10, 11, 13, 255))

    scr_w = w - bezel * 2
    scr_h = h - bezel * 2
    scr = Image.new("RGBA", (scr_w, scr_h), PAL_ALABASTER)
    if screenshot_bytes:
        shot = Image.open(io.BytesIO(screenshot_bytes)).convert("RGB")
        shot_fit = ImageOps.fit(shot, (scr_w, scr_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.0))
        scr.paste(shot_fit.convert("RGBA"), (0, 0))
    else:
        sd = ImageDraw.Draw(scr)
        sd.rectangle((0, 0, scr_w, scr_h), fill=PAL_STONE)

    scr = apply_rounded_corners(scr, radius=max(26, radius - bezel))
    phone.paste(scr, (bezel, bezel), scr)

    pill_w = int(scr_w * 0.34)
    pill_h = max(16, int(h * 0.024))
    px = (w - pill_w) // 2
    py = bezel + 12
    p_draw.rounded_rectangle((px, py, px + pill_w, py + pill_h), radius=pill_h // 2, fill=(9, 10, 12, 255))
    return phone.resize((w // aa, h // aa), Image.Resampling.LANCZOS)


def render_angled_laptop(
    screenshot_bytes: bytes | None, target_width: int = 860
) -> Image.Image:
    aa = 2
    base_w = target_width * aa
    lid_w = int(base_w * 0.86)
    bezel_side = max(16, int(lid_w * 0.015))
    bezel_top = max(24, int(lid_w * 0.022))
    bezel_bottom = max(30, int(lid_w * 0.028))
    screen_w = lid_w - (bezel_side * 2)
    screen_h = int(screen_w / 1.56)
    lid_h = screen_h + bezel_top + bezel_bottom
    base_h = max(32, int(base_w * 0.025))
    total_w, total_h = base_w, lid_h + base_h

    laptop = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(laptop)
    lid_x = (total_w - lid_w) // 2
    lid_radius = max(24, int(lid_w * 0.023))

    draw.rounded_rectangle(
        (lid_x, 0, lid_x + lid_w - 1, lid_h + 10),
        radius=lid_radius,
        fill=(34, 33, 31, 255),
        outline=(88, 84, 78, 255),
        width=3,
    )
    draw.rounded_rectangle(
        (lid_x + 5, 5, lid_x + lid_w - 6, lid_h),
        radius=max(18, lid_radius - 5),
        fill=(14, 14, 13, 255),
    )

    scr = render_clean_viewport(
        screenshot_bytes,
        screen_w,
        screen_h,
        dark_mode=False,
        border_col=(65, 62, 58, 255),
        radius=12,
        show_chrome=False,
    )
    laptop.paste(scr, (lid_x + bezel_side, bezel_top), scr)

    base_layer = Image.new("RGBA", (total_w, base_h), (0, 0, 0, 0))
    b_draw = ImageDraw.Draw(base_layer)
    for row in range(base_h):
        t = row / max(1, base_h - 1)
        r = int(198 * (1 - t) + 148 * t)
        g = int(193 * (1 - t) + 143 * t)
        b = int(184 * (1 - t) + 135 * t)
        b_draw.line([(0, row), (total_w - 1, row)], fill=(r, g, b, 255))
    base_mask = Image.new("L", (total_w, base_h), 0)
    ImageDraw.Draw(base_mask).rounded_rectangle((0, -22, total_w - 1, base_h - 1), radius=22, fill=255)
    base_layer.putalpha(base_mask)
    laptop.paste(base_layer, (0, lid_h), base_layer)

    pad_x, pad_y = 120, 90
    canvas_3d = Image.new("RGBA", (total_w + pad_x * 2, total_h + pad_y * 2), (0, 0, 0, 0))
    src_quad = [(0, 0), (total_w, 0), (total_w, total_h), (0, total_h)]
    dst_quad = [
        (pad_x, pad_y - 24),
        (pad_x + total_w - 38, pad_y + 38),
        (pad_x + total_w - 38, pad_y + total_h - 32),
        (pad_x, pad_y + total_h + 24),
    ]
    coeffs = solve_perspective_coeffs(src_quad, dst_quad)
    tilted = laptop.transform(canvas_3d.size, Image.Transform.PERSPECTIVE, coeffs, resample=Image.Resampling.BICUBIC)
    extrude = tilted.copy()
    solid_ex = Image.new("RGBA", canvas_3d.size, (112, 108, 101, 255))
    solid_ex.putalpha(extrude.getchannel("A"))
    canvas_3d.paste(solid_ex, (-16, 5), solid_ex)
    canvas_3d = Image.alpha_composite(canvas_3d, tilted)
    return canvas_3d.resize((canvas_3d.width // aa, canvas_3d.height // aa), Image.Resampling.LANCZOS)


def build_editorial_backdrop(W: int, H: int, marble_top_y: int) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), PAL_SAND)
    wall_draw = ImageDraw.Draw(canvas)
    for row in range(marble_top_y + 10):
        t = row / max(1, marble_top_y)
        wall_draw.line([(0, row), (W, row)], fill=(int(243 - 10 * t), int(239 - 11 * t), int(232 - 13 * t), 255))

    gobo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(gobo)
    g_draw.polygon([(0, 0), (int(W * 0.58), 0), (int(W * 0.32), marble_top_y), (0, marble_top_y)], fill=(255, 252, 245, 50))
    rng = random.Random(42)
    for cx, cy, count, rad in [(95, int(H * 0.36), 14, 18), (W - 145, int(H * 0.14), 15, 20)]:
        for _ in range(count):
            ox, oy = cx + rng.randint(-55, 55), cy + rng.randint(-65, 65)
            rx = rad + rng.randint(-4, 8)
            g_draw.ellipse((ox - rx, oy - int(rx * 0.55), ox + rx, oy + int(rx * 0.55)), fill=(175, 166, 152, 28))
    canvas = Image.alpha_composite(canvas, gobo.filter(ImageFilter.GaussianBlur(radius=24)))

    slat_zone_x = int(W * 0.875)
    slat_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(slat_layer)
    s_draw.rectangle((slat_zone_x, 0, W, marble_top_y), fill=(125, 98, 74, 255))
    s_draw.rectangle((slat_zone_x - 16, 0, slat_zone_x, marble_top_y), fill=(182, 173, 160, 85))
    sx = slat_zone_x + 6
    while sx < W + 22:
        s_draw.rectangle((sx, 0, sx + 22, marble_top_y), fill=(182, 144, 108, 255))
        s_draw.rectangle((sx, 0, sx + 4, marble_top_y), fill=(208, 172, 136, 255))
        s_draw.rectangle((sx + 18, 0, sx + 22, marble_top_y), fill=(142, 108, 78, 255))
        sx += 35
    canvas = Image.alpha_composite(canvas, slat_layer.filter(ImageFilter.GaussianBlur(radius=0.8)))

    marble_h = H - marble_top_y
    marble = Image.new("RGBA", (W, marble_h), PAL_STONE)
    m_draw = ImageDraw.Draw(marble)
    for row in range(marble_h):
        t = row / max(1, marble_h - 1)
        m_draw.line([(0, row), (W, row)], fill=(int(234 - 12 * t), int(228 - 13 * t), int(218 - 14 * t), 255))
    m_draw.line([(0, 0), (W, 0)], fill=(250, 248, 244, 235), width=3)
    canvas.paste(marble, (0, marble_top_y), marble)
    return canvas
