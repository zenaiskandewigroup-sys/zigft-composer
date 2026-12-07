import io
import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from config import (
    PAL_SAND,
    PAL_STONE,
    PAL_ALABASTER,
    PAL_IVORY,
    PAL_TAUPE_LINE,
    PAL_INK,
    PAL_UMBER,
    PAL_OLIVE,
    PAL_OLIVE_TINT,
    PAL_OFFWHITE,
    PAL_TERRA,
    PAL_BLUSH,
)
from engine.primitives import (
    get_font,
    wrap_text,
    draw_spaced_centered_text,
    draw_check_icon,
    draw_cross_icon,
    draw_cta_pill,
    draw_domain_watermark,
)
from engine.mockups import (
    render_clean_viewport,
    render_studio_display,
    render_iphone_device,
    render_angled_laptop,
    build_editorial_backdrop,
)


def _render_carousel_cover(ctx: dict) -> Image.Image:
    """Template Feed Baru 01: Editorial Carousel Cover bergaya sampul majalah."""
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle((40, 40, W - 40, H - 40), radius=24, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)

    cy = int(78 * sy)
    badge = (ctx.get("slide_badge") or "EDITION 01").upper()
    draw.text((MARGIN + 16, cy), f"{ctx['brand_name'].upper()}  //  {badge}", font=get_font(18, bold=True), fill=PAL_OLIVE)
    stat_tag = (ctx.get("stat_val") or "05 SLIDES").upper()
    sw = draw.textbbox((0, 0), stat_tag, font=get_font(17, bold=True))[2]
    draw.text((W - MARGIN - 16 - sw, cy), stat_tag, font=get_font(17, bold=True), fill=PAL_UMBER)
    cy += 48

    draw.line([(MARGIN + 16, cy), (W - MARGIN - 16, cy)], fill=PAL_TAUPE_LINE, width=2)
    cy += int(34 * sy)

    f_head = get_font(62 if ctx["aspect_ratio"] == "1:1" else 70, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W - 32)[:4]:
        draw.text((MARGIN + 16, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 12
    cy += 18

    if ctx["subheadline"].strip():
        f_sub = get_font(23)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, CONTENT_W - 32)[:2]:
            draw.text((MARGIN + 16, cy), sline, font=f_sub, fill=PAL_UMBER)
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            cy += (sb[3] - sb[1]) + 8

    footer_y = H - int(112 * sy)
    raw_idx = [x.strip() for x in ctx.get("extra_items", "").split("\n") if x.strip()]
    if raw_idx:
        box_h = min(260, max(150, (footer_y - cy - 42)))
        by = footer_y - box_h - 24
        draw.rounded_rectangle((MARGIN + 16, by, W - MARGIN - 16, by + box_h), radius=16, fill=PAL_SAND, outline=PAL_TAUPE_LINE, width=1)
        iy = by + 20
        draw.text((MARGIN + 38, iy), "RINGKASAN PEMBAHASAN", font=get_font(15, bold=True), fill=PAL_OLIVE)
        iy += 30
        for idx, pt in enumerate(raw_idx[:3]):
            line_txt = f"0{idx + 1}  —  {pt}"
            for wl in wrap_text(draw, line_txt, get_font(19, bold=True), CONTENT_W - 88)[:1]:
                draw.text((MARGIN + 38, iy), wl, font=get_font(19, bold=True), fill=PAL_INK)
            iy += 34

    draw.line([(MARGIN + 16, footer_y), (W - MARGIN - 16, footer_y)], fill=PAL_TAUPE_LINE, width=2)
    draw_domain_watermark(draw, ctx["domain_label"], None, MARGIN + 16, footer_y + 22, PAL_UMBER)
    cta_lbl = (ctx["cta_text"].strip() or "Geser untuk Membaca") + "  →"
    cw = draw.textbbox((0, 0), cta_lbl, font=get_font(19, bold=True))[2]
    draw.text((W - MARGIN - 16 - cw, footer_y + 20), cta_lbl, font=get_font(19, bold=True), fill=PAL_OLIVE)
    return canvas


def _render_editorial_quote(ctx: dict) -> Image.Image:
    """Template Feed Baru 02: Manifesto & Quote Card untuk membangun otoritas agensi."""
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(68 * sy)
    badge = (ctx.get("slide_badge") or "AGENCY MANIFESTO").upper()
    draw_spaced_centered_text(draw, f"{ctx['brand_name'].upper()}  •  {badge}", W // 2, cy, get_font(18, bold=True), PAL_OLIVE, tracking=5)
    cy += 48

    card_top = cy + 12
    card_bot = H - int(118 * sy)
    draw.rounded_rectangle((MARGIN, card_top, W - MARGIN, card_bot), radius=24, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)

    iy = card_top + int(42 * sy)
    draw.text((MARGIN + 46, iy), "“", font=get_font(96, bold=True, serif=True), fill=PAL_OLIVE)
    iy += 78

    f_quote = get_font(42 if ctx["aspect_ratio"] == "1:1" else 48, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_quote, CONTENT_W - 92)[:5]:
        draw.text((MARGIN + 46, iy), line, font=f_quote, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_quote)
        iy += (lb[3] - lb[1]) + 12

    iy += 20
    draw.line([(MARGIN + 46, iy), (MARGIN + 166, iy)], fill=PAL_OLIVE, width=3)
    iy += 24

    if ctx["subheadline"].strip():
        f_sub = get_font(22)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, CONTENT_W - 92)[:3]:
            draw.text((MARGIN + 46, iy), sline, font=f_sub, fill=PAL_UMBER)
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            iy += (sb[3] - sb[1]) + 8

    sig_y = card_bot - 58
    draw.text((MARGIN + 46, sig_y), f"— {ctx['brand_name'].upper()}  |  WEBSITE DEVELOPER AGENCY", font=get_font(16, bold=True), fill=PAL_OLIVE)

    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, H - int(66 * sy), PAL_UMBER)
    return canvas


def _render_case_study(ctx: dict) -> Image.Image:
    """Template Feed Baru 03: B2B Case Study Sheet (Tantangan vs Eksekusi + Preview)."""
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(50 * sy)
    badge = (ctx.get("slide_badge") or "CASE STUDY 01").upper()
    draw.text((MARGIN, cy), f"{ctx['brand_name'].upper()}  //  {badge}", font=get_font(18, bold=True), fill=PAL_OLIVE)
    draw_domain_watermark(draw, ctx["domain_label"], None, W - MARGIN - 205, cy, PAL_UMBER)
    cy += 40

    f_head = get_font(46 if ctx["aspect_ratio"] == "1:1" else 52, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 8
    cy += 16

    raw_parts = [x.strip() for x in ctx.get("extra_items", "").split("\n") if x.strip()]
    chal_txt = raw_parts[0] if len(raw_parts) >= 1 else "Portofolio proyek tersebar di banyak PDF & unggahan lama sehingga calon klien sulit menilai spesialisasi studio."
    sol_txt = raw_parts[1] if len(raw_parts) >= 2 else "Membangun website editorial responsif dengan galeri proyek terkurasi & tombol konsultasi langsung ke WhatsApp."

    gap = 16
    col_w = (CONTENT_W - gap) // 2
    box_h = 176
    draw.rounded_rectangle((MARGIN, cy, MARGIN + col_w, cy + box_h), radius=16, fill=PAL_STONE, outline=PAL_TAUPE_LINE, width=2)
    draw.text((MARGIN + 22, cy + 18), "01 / TANTANGAN AWAL", font=get_font(15, bold=True), fill=PAL_TERRA)
    ty = cy + 46
    for l in wrap_text(draw, chal_txt, get_font(18), col_w - 44)[:4]:
        draw.text((MARGIN + 22, ty), l, font=get_font(18), fill=PAL_UMBER)
        ty += 26

    rx = MARGIN + col_w + gap
    draw.rounded_rectangle((rx, cy, rx + col_w, cy + box_h), radius=16, fill=PAL_ALABASTER, outline=PAL_OLIVE, width=2)
    draw.text((rx + 22, cy + 18), "02 / EKSEKUSI ZIGFT", font=get_font(15, bold=True), fill=PAL_OLIVE)
    ty = cy + 46
    for l in wrap_text(draw, sol_txt, get_font(18, bold=True), col_w - 44)[:4]:
        draw.text((rx + 22, ty), l, font=get_font(18, bold=True), fill=PAL_INK)
        ty += 26

    cy += box_h + 20
    cta_y = H - int(90 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=60)

    avail_h = max((cta_y - 22) - cy, 240)
    viewport = render_clean_viewport(
        ctx["desktop_bytes"], CONTENT_W, avail_h, domain_label=ctx["domain_label"], show_chrome=True
    )
    canvas.paste(viewport, (MARGIN, cy), viewport)
    return canvas


def _render_stat_insight(ctx: dict) -> Image.Image:
    """Template Feed Baru 04: Authority Data & Stat Card dengan sorotan metrik besar."""
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(56 * sy)
    badge = (ctx.get("slide_badge") or "DIGITAL BENCHMARK").upper()
    draw.text((MARGIN, cy), f"{ctx['brand_name'].upper()}  •  {badge}", font=get_font(18, bold=True), fill=PAL_OLIVE)
    cy += 48

    stat_box_h = int(280 * sy)
    draw.rounded_rectangle((MARGIN, cy, W - MARGIN, cy + stat_box_h), radius=22, fill=PAL_INK, outline=PAL_OLIVE, width=2)
    stat_str = (ctx.get("stat_val") or "3 Detik").strip()
    s_size = 112 if len(stat_str) <= 7 else 84
    f_stat = get_font(s_size, bold=True, serif=True)
    sb = draw.textbbox((0, 0), stat_str, font=f_stat)
    draw.text(((W - (sb[2] - sb[0])) // 2, cy + (stat_box_h - (sb[3] - sb[1])) // 2 - 12), stat_str, font=f_stat, fill=PAL_SAND)
    cy += stat_box_h + 30

    f_head = get_font(46 if ctx["aspect_ratio"] == "1:1" else 52, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:3]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10
    cy += 14

    if ctx["subheadline"].strip():
        f_sub = get_font(22)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, CONTENT_W)[:3]:
            draw.text((MARGIN, cy), sline, font=f_sub, fill=PAL_UMBER)
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            cy += (sb[3] - sb[1]) + 8

    dom_y = H - int(36 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    return canvas


def _render_editorial_arch(ctx: dict) -> Image.Image:
    W, H, sy = ctx["W"], ctx["H"], ctx["sy"]
    marble_top_y = int(685 * sy)
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else build_editorial_backdrop(W, H, marble_top_y)
    draw = ImageDraw.Draw(canvas)

    cursor_y = int(42 * sy)
    bh = draw_spaced_centered_text(draw, ctx["brand_name"].upper(), W // 2, cursor_y, get_font(20, bold=True), PAL_OLIVE, tracking=7)
    cursor_y += bh + int(20 * sy)

    head_size = 58 if ctx["aspect_ratio"] == "1:1" else 64
    f_head = get_font(head_size, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, 880)[:2]:
        lb = draw.textbbox((0, 0), line, font=f_head)
        draw.text(((W - (lb[2] - lb[0])) // 2, cursor_y), line, font=f_head, fill=PAL_INK)
        cursor_y += (lb[3] - lb[1]) + 10

    cursor_y += int(10 * sy)
    draw.line([(W // 2 - 66, cursor_y), (W // 2 + 66, cursor_y)], fill=PAL_TAUPE_LINE, width=2)
    cursor_y += int(12 * sy)

    if ctx["subheadline"].strip():
        f_sub = get_font(22, bold=False)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, 860)[:2]:
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            draw.text(((W - (sb[2] - sb[0])) // 2, cursor_y), sline, font=f_sub, fill=PAL_UMBER)
            cursor_y += (sb[3] - sb[1]) + 6

    dom_y = H - int(36 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    pricing_top_y = cta_y - int(106 * sy)
    if ctx["pricing_mode"] == "single_promo":
        f_pl = get_font(20, bold=True)
        f_pv = get_font(46, bold=True, serif=True)
        lb = draw.textbbox((0, 0), ctx["promo_desc"], font=f_pl)
        draw.text(((W - (lb[2] - lb[0])) // 2, pricing_top_y), ctx["promo_desc"], font=f_pl, fill=PAL_OLIVE)
        pb = draw.textbbox((0, 0), ctx["promo_price"], font=f_pv)
        draw.text(((W - (pb[2] - pb[0])) // 2, pricing_top_y + (lb[3] - lb[1]) + 4), ctx["promo_price"], font=f_pv, fill=PAL_INK)
    else:
        tiers = [
            (ctx["p1_label"], ctx["p1_price"]),
            (ctx["p2_label"], ctx["p2_price"]),
            (ctx["p3_label"], ctx["p3_price"]),
        ]
        f_tl, f_tv = get_font(20), get_font(36, bold=True, serif=True)
        table_w = 900
        start_x = (W - table_w) // 2
        col_w = table_w // 3
        for idx, (lbl, prc) in enumerate(tiers):
            col_cx = start_x + col_w * idx + col_w // 2
            lb = draw.textbbox((0, 0), lbl, font=f_tl)
            draw.text((col_cx - (lb[2] - lb[0]) // 2, pricing_top_y), lbl, font=f_tl, fill=PAL_UMBER)
            pb = draw.textbbox((0, 0), prc, font=f_tv)
            draw.text((col_cx - (pb[2] - pb[0]) // 2, pricing_top_y + (lb[3] - lb[1]) + 6), prc, font=f_tv, fill=PAL_INK)
            if idx < 2:
                sx = start_x + col_w * (idx + 1)
                draw.line([(sx, pricing_top_y + 4), (sx, pricing_top_y + 72)], fill=PAL_TAUPE_LINE, width=2)

    stage_top = cursor_y + int(14 * sy)
    avail_h = max((pricing_top_y - int(18 * sy)) - stage_top, 310)
    mon = render_studio_display(ctx["desktop_bytes"], target_width=575 if ctx["aspect_ratio"] == "1:1" else 660)
    if mon.height > avail_h:
        sc = avail_h / mon.height
        mon = mon.resize((int(mon.width * sc), int(mon.height * sc)), Image.Resampling.LANCZOS)
    mx = (W - mon.width) // 2 - 22
    my = stage_top + (avail_h - mon.height) // 2
    canvas.paste(mon, (mx, my), mon)

    phone = render_iphone_device(ctx["mobile_bytes"] or ctx["desktop_bytes"], target_width=int(mon.width * 0.275))
    canvas.paste(phone, (mx + mon.width - int(phone.width * 0.56), my + mon.height - phone.height + 10), phone)
    return canvas


def _render_obsidian_studio(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    if ctx["custom_canvas"]:
        canvas = ctx["custom_canvas"]
    else:
        canvas = Image.new("RGBA", (W, H), PAL_SAND)
        gd = ImageDraw.Draw(canvas)
        for gx in [MARGIN, W // 2, W - MARGIN]:
            gd.line([(gx, 0), (gx, H)], fill=PAL_STONE, width=2)

    draw = ImageDraw.Draw(canvas)
    f_badge = get_font(17, bold=True)
    f_head = get_font(50 if ctx["aspect_ratio"] == "1:1" else 56, bold=True, serif=True)
    f_sub = get_font(22)

    badge_map = {
        "arsitek": "ARCHITECTURE WEB SYSTEM",
        "interior": "INTERIOR STUDIO PORTFOLIO",
        "wo": "WEDDING ORGANIZER LANDING PAGE",
        "furnitur": "FURNITURE SHOWCASE SYSTEM",
    }
    badge_txt = badge_map.get(ctx["niche_id"], "CUSTOM WEB SYSTEM")

    cy = int(56 * sy)
    bw = draw.textbbox((0, 0), badge_txt, font=f_badge)[2] + 34
    draw.rounded_rectangle((MARGIN, cy, MARGIN + bw, cy + 38), radius=19, fill=PAL_OLIVE_TINT, outline=PAL_OLIVE, width=1)
    draw.text((MARGIN + 17, cy + 9), badge_txt, font=f_badge, fill=PAL_OLIVE)
    cy += 56

    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:3]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10
    cy += 8

    for sline in wrap_text(draw, ctx["subheadline"], f_sub, CONTENT_W)[:2]:
        draw.text((MARGIN, cy), sline, font=f_sub, fill=PAL_UMBER)
        sb = draw.textbbox((0, 0), sline, font=f_sub)
        cy += (sb[3] - sb[1]) + 8

    footer_y = H - int(105 * sy)
    draw.line([(MARGIN, footer_y - 20), (W - MARGIN, footer_y - 20)], fill=PAL_TAUPE_LINE, width=2)
    draw.text((MARGIN, footer_y + 2), ctx["brand_name"].upper(), font=get_font(22, bold=True), fill=PAL_INK)
    draw_domain_watermark(draw, ctx["domain_label"], None, MARGIN, footer_y + 34, PAL_OLIVE)
    draw_cta_pill(canvas, ctx["cta_text"], None, W - MARGIN - 275, footer_y + 2, PAL_INK, PAL_OFFWHITE, height=62)

    stage_top = cy + 16
    avail_h = max((footer_y - 36) - stage_top, 300)
    lap = render_angled_laptop(ctx["desktop_bytes"], target_width=860)
    if lap.height > avail_h:
        sc = avail_h / lap.height
        lap = lap.resize((int(lap.width * sc), int(lap.height * sc)), Image.Resampling.LANCZOS)
    canvas.paste(lap, ((W - lap.width) // 2, stage_top + (avail_h - lap.height) // 2), lap)
    return canvas


def _render_blueprint_grid(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)
    if not ctx["custom_canvas"]:
        for gx in range(0, W, 54):
            draw.line([(gx, 0), (gx, H)], fill=PAL_STONE, width=1)
        for gy in range(0, H, 54):
            draw.line([(0, gy), (W, gy)], fill=PAL_STONE, width=1)

    cy = int(50 * sy)
    draw.text((MARGIN, cy), f"{ctx['brand_name'].upper()}  //  WEB ARCHITECTURE", font=get_font(19, bold=True), fill=PAL_OLIVE)
    draw_domain_watermark(draw, ctx["domain_label"], None, W - MARGIN - 205, cy, PAL_UMBER)
    cy += 42

    f_head = get_font(50 if ctx["aspect_ratio"] == "1:1" else 56, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10

    cta_y = H - int(90 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    cards_y = cta_y - 108
    card_gap = 16
    card_w = (CONTENT_W - card_gap * 2) // 3
    if ctx["pricing_mode"] == "single_promo":
        specs = [
            ("01 / INVESTASI", f"{ctx['promo_price']} Beres"),
            ("02 / PENGERJAAN", "Landing Page Kilat"),
            ("03 / KONVERSI", "Direct WhatsApp"),
        ]
    else:
        specs = [
            ("01 / PAKET MULAI", f"{ctx['p1_price']}"),
            ("02 / PERFORMA", "Akses Cepat < 0.8s"),
            ("03 / RESPONSIF", "Rapi di HP & Laptop"),
        ]
    for idx, (stitle, sdesc) in enumerate(specs):
        cx = MARGIN + idx * (card_w + card_gap)
        draw.rounded_rectangle((cx, cards_y, cx + card_w, cards_y + 84), radius=14, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
        draw.text((cx + 16, cards_y + 16), stitle, font=get_font(15, bold=True), fill=PAL_OLIVE)
        draw.text((cx + 16, cards_y + 44), sdesc, font=get_font(19, bold=True), fill=PAL_INK)

    stage_top = cy + 20
    avail_h = max((cards_y - 24) - stage_top, 260)
    viewport = render_clean_viewport(
        ctx["desktop_bytes"], CONTENT_W, avail_h, domain_label=ctx["domain_label"], show_chrome=True
    )
    canvas.paste(viewport, (MARGIN, stage_top), viewport)
    return canvas


def _render_split_showcase(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)
    if not ctx["custom_canvas"]:
        draw.rectangle((int(W * 0.54), 0, W, H), fill=PAL_STONE)

    left_w = 485
    cy = int(64 * sy)
    draw.text((MARGIN, cy), ctx["brand_name"].upper(), font=get_font(20, bold=True), fill=PAL_OLIVE)
    cy += 42

    f_head = get_font(48 if ctx["aspect_ratio"] == "1:1" else 54, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, left_w)[:4]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10
    cy += 14

    f_sub = get_font(22)
    for sline in wrap_text(draw, ctx["subheadline"], f_sub, left_w)[:3]:
        draw.text((MARGIN, cy), sline, font=f_sub, fill=PAL_UMBER)
        sb = draw.textbbox((0, 0), sline, font=f_sub)
        cy += (sb[3] - sb[1]) + 8
    cy += 24

    bullets = (
        [f"Cukup {ctx['promo_price']} terima beres", "Selesai kilat & siap promosi", "Integrasi langsung ke WhatsApp"]
        if ctx["pricing_mode"] == "single_promo"
        else ["Portofolio proyek tertata elegan", "Optimal dibuka dari link bio IG", "Integrasi langsung ke WhatsApp"]
    )
    f_bul = get_font(21, bold=True)
    for btxt in bullets:
        draw.ellipse((MARGIN, cy + 7, MARGIN + 12, cy + 19), fill=PAL_OLIVE)
        draw.text((MARGIN + 24, cy), btxt, font=f_bul, fill=PAL_INK)
        cy += 42

    cta_y = H - int(136 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], None, MARGIN, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)
    draw_domain_watermark(draw, ctx["domain_label"], None, MARGIN + 8, cta_y + 74, PAL_OLIVE)

    phone_w = 365 if ctx["aspect_ratio"] == "1:1" else 410
    phone = render_iphone_device(ctx["mobile_bytes"] or ctx["desktop_bytes"], target_width=phone_w)
    px = W - MARGIN - phone.width - 12
    py = (H - phone.height) // 2
    p_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(p_sh).rounded_rectangle((px - 8, py + 12, px + phone.width + 8, py + phone.height + 20), radius=42, fill=(25, 22, 18, 85))
    canvas = Image.alpha_composite(canvas, p_sh.filter(ImageFilter.GaussianBlur(radius=18)))
    canvas.paste(phone, (px, py), phone)
    return canvas


def _render_before_after(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(48 * sy)
    draw_spaced_centered_text(draw, ctx["brand_name"].upper(), W // 2, cy, get_font(20, bold=True), PAL_OLIVE, tracking=6)
    cy += 36

    f_head = get_font(48 if ctx["aspect_ratio"] == "1:1" else 54, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        lb = draw.textbbox((0, 0), line, font=f_head)
        draw.text(((W - (lb[2] - lb[0])) // 2, cy), line, font=f_head, fill=PAL_INK)
        cy += (lb[3] - lb[1]) + 8
    cy += 18

    gap = 18
    box_w = (CONTENT_W - gap) // 2
    box_h = 156
    draw.rounded_rectangle((MARGIN, cy, MARGIN + box_w, cy + box_h), radius=16, fill=PAL_BLUSH, outline=(218, 182, 176, 255), width=2)
    draw_cross_icon(draw, MARGIN + 30, cy + 28, radius=11)
    draw.text((MARGIN + 48, cy + 17), "TANPA WEBSITE", font=get_font(17, bold=True), fill=PAL_TERRA)
    for idx, l in enumerate(wrap_text(draw, "Portofolio tercampur di feed & calon klien ragu soal kredibilitas.", get_font(19), box_w - 40)[:3]):
        draw.text((MARGIN + 20, cy + 52 + idx * 28), l, font=get_font(19), fill=PAL_UMBER)

    rx = MARGIN + box_w + gap
    right_desc = (
        f"Landing page kilat {ctx['promo_price']} terima beres, tampil eksklusif & siap closing."
        if ctx["pricing_mode"] == "single_promo"
        else "Tampilan eksklusif, karya mudah diakses, & calon klien siap closing."
    )
    draw.rounded_rectangle((rx, cy, rx + box_w, cy + box_h), radius=16, fill=PAL_ALABASTER, outline=PAL_OLIVE, width=2)
    draw_check_icon(draw, rx + 30, cy + 28, radius=11)
    draw.text((rx + 48, cy + 17), "WEBSITE ZIGFT STUDIO", font=get_font(17, bold=True), fill=PAL_OLIVE)
    for idx, l in enumerate(wrap_text(draw, right_desc, get_font(19), box_w - 40)[:3]):
        draw.text((rx + 20, cy + 52 + idx * 28), l, font=get_font(19), fill=PAL_INK)

    cy += box_h + 20
    dom_y = H - int(34 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)

    avail_h = max((cta_y - 20) - cy, 240)
    viewport = render_clean_viewport(
        ctx["desktop_bytes"], CONTENT_W, avail_h, domain_label=ctx["domain_label"], show_chrome=True
    )
    canvas.paste(viewport, (MARGIN, cy), viewport)
    return canvas


def _render_gallery_frame(ctx: dict) -> Image.Image:
    W, H, sy = ctx["W"], ctx["H"], ctx["sy"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle((36, 36, W - 36, H - 36), radius=24, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
    draw.rounded_rectangle((48, 48, W - 48, H - 48), radius=18, outline=PAL_OLIVE, width=1)

    cy = int(68 * sy)
    bh = draw_spaced_centered_text(draw, ctx["brand_name"].upper(), W // 2, cy, get_font(20, bold=True), PAL_OLIVE, tracking=7)
    cy += bh + 20

    f_head = get_font(54 if ctx["aspect_ratio"] == "1:1" else 60, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, 860)[:2]:
        lb = draw.textbbox((0, 0), line, font=f_head)
        draw.text(((W - (lb[2] - lb[0])) // 2, cy), line, font=f_head, fill=PAL_INK)
        cy += (lb[3] - lb[1]) + 10
    cy += 12

    if ctx["subheadline"].strip():
        f_sub = get_font(22)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, 820)[:2]:
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            draw.text(((W - (sb[2] - sb[0])) // 2, cy), sline, font=f_sub, fill=PAL_UMBER)
            cy += (sb[3] - sb[1]) + 6

    dom_y = H - int(72 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)

    stage_top = cy + 22
    avail_h = max((cta_y - 26) - stage_top, 260)
    viewport = render_clean_viewport(
        ctx["desktop_bytes"], W - 168, avail_h, domain_label=ctx["domain_label"], show_chrome=True
    )
    canvas.paste(viewport, (84, stage_top), viewport)
    return canvas


def _render_pricelist_board(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(52 * sy)
    draw_spaced_centered_text(draw, f"{ctx['brand_name'].upper()}  //  OFFICIAL PRICE LIST", W // 2, cy, get_font(18, bold=True), PAL_OLIVE, tracking=5)
    cy += 38

    f_head = get_font(48 if ctx["aspect_ratio"] == "1:1" else 54, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        lb = draw.textbbox((0, 0), line, font=f_head)
        draw.text(((W - (lb[2] - lb[0])) // 2, cy), line, font=f_head, fill=PAL_INK)
        cy += (lb[3] - lb[1]) + 8
    cy += 10

    if ctx["subheadline"].strip():
        f_sub = get_font(22)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, CONTENT_W)[:2]:
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            draw.text(((W - (sb[2] - sb[0])) // 2, cy), sline, font=f_sub, fill=PAL_UMBER)
            cy += (sb[3] - sb[1]) + 6

    dom_y = H - int(34 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    board_top = cy + 24
    board_bot = cta_y - 26

    if ctx["pricing_mode"] == "single_promo":
        draw.rounded_rectangle((MARGIN, board_top, W - MARGIN, board_bot), radius=20, fill=PAL_ALABASTER, outline=PAL_OLIVE, width=2)
        iy = board_top + int(34 * sy)
        draw.text((MARGIN + 40, iy), ctx["promo_desc"].upper(), font=get_font(19, bold=True), fill=PAL_OLIVE)
        iy += 38
        draw.text((MARGIN + 40, iy), ctx["promo_price"], font=get_font(66, bold=True, serif=True), fill=PAL_INK)
        iy += 88
        draw.line([(MARGIN + 40, iy), (W - MARGIN - 40, iy)], fill=PAL_TAUPE_LINE, width=2)
        iy += 28

        raw_lines = [x.strip() for x in ctx["extra_items"].split("\n") if x.strip()]
        if not raw_lines:
            raw_lines = [
                "Desain eksklusif & mobile-friendly (siap dibuka dari IG)",
                "Gratis setup link & tombol langsung ke WhatsApp",
                "Galeri foto produk / paket layanan tertata rapi",
                "Pengerjaan kilat & revisi sampai siap tayang",
            ]
        f_item = get_font(22)
        for item in raw_lines[:5]:
            draw_check_icon(draw, MARGIN + 52, iy + 14, radius=12)
            for wl in wrap_text(draw, item, f_item, CONTENT_W - 116)[:2]:
                draw.text((MARGIN + 76, iy), wl, font=f_item, fill=PAL_INK)
                iy += 32
            iy += 12
    else:
        gap = 18
        col_w = (CONTENT_W - gap * 2) // 3
        packages = [
            ("STARTER", ctx["p1_label"], ctx["p1_price"], ["1 Halaman Utama", "Desain Custom", "Mobile Responsive", "Tombol WhatsApp"], False),
            ("STUDIO PRO", ctx["p2_label"], ctx["p2_price"], ["Hingga 5 Halaman", "Galeri Portofolio", "SEO Dasar Studio", "Integrasi Kontak"], True),
            ("SIGNATURE", ctx["p3_label"], ctx["p3_price"], ["Hingga 8 Halaman", "Sistem Katalog Penuh", "Prioritas Support", "Optimasi Kecepatan"], False),
        ]
        for idx, (tag, lbl, prc, feats, featured) in enumerate(packages):
            cx = MARGIN + idx * (col_w + gap)
            draw.rounded_rectangle(
                (cx, board_top, cx + col_w, board_bot),
                radius=18,
                fill=PAL_IVORY if featured else PAL_ALABASTER,
                outline=PAL_OLIVE if featured else PAL_TAUPE_LINE,
                width=3 if featured else 2,
            )
            py = board_top + 24
            draw.text((cx + 22, py), tag, font=get_font(15, bold=True), fill=PAL_OLIVE)
            if featured:
                badge_w = 88
                draw.rounded_rectangle((cx + col_w - badge_w - 18, py - 3, cx + col_w - 18, py + 23), radius=11, fill=PAL_OLIVE)
                draw.text((cx + col_w - badge_w - 7, py + 1), "POPULER", font=get_font(12, bold=True), fill=PAL_OFFWHITE)
            py += 30
            draw.text((cx + 22, py), lbl, font=get_font(20, bold=True), fill=PAL_UMBER)
            py += 34
            draw.text((cx + 22, py), prc, font=get_font(28, bold=True, serif=True), fill=PAL_INK)
            py += 50
            draw.line([(cx + 22, py), (cx + col_w - 22, py)], fill=PAL_TAUPE_LINE, width=2)
            py += 24
            f_ft = get_font(19)
            for ft in feats:
                draw_check_icon(draw, cx + 32, py + 12, radius=10)
                draw.text((cx + 50, py), ft, font=f_ft, fill=PAL_INK)
                py += int(42 * sy)
    return canvas


def _render_workflow_steps(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(54 * sy)
    draw.text((MARGIN, cy), f"{ctx['brand_name'].upper()}  //  OUR PROCESS", font=get_font(18, bold=True), fill=PAL_OLIVE)
    cy += 40

    f_head = get_font(50 if ctx["aspect_ratio"] == "1:1" else 56, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10
    cy += 8

    if ctx["subheadline"].strip():
        f_sub = get_font(22)
        for sline in wrap_text(draw, ctx["subheadline"], f_sub, CONTENT_W)[:2]:
            draw.text((MARGIN, cy), sline, font=f_sub, fill=PAL_UMBER)
            sb = draw.textbbox((0, 0), sline, font=f_sub)
            cy += (sb[3] - sb[1]) + 6

    dom_y = H - int(36 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    steps = [
        ("01", "Konsultasi & Brief Materi", "Diskusi kebutuhan bisnis, target klien, serta pengumpulan foto/portofolio."),
        ("02", "Perancangan UI & Struktur", "Menyusun tata letak visual bersih yang mencerminkan kualitas brand Anda."),
        ("03", "Development & Revisi", "Pembangunan website cepat, responsif di HP/laptop, dan penyesuaian akhir."),
        ("04", "Launch & Serah Terima", "Website aktif online lengkap dengan tombol WhatsApp siap menerima klien."),
    ]
    list_top = cy + 24
    list_bot = cta_y - 24
    row_gap = 14
    row_h = (list_bot - list_top - row_gap * 3) // 4

    for idx, (num, title, desc) in enumerate(steps):
        ry = list_top + idx * (row_h + row_gap)
        draw.rounded_rectangle((MARGIN, ry, W - MARGIN, ry + row_h), radius=16, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
        badge_s = min(56, row_h - 24)
        bx = MARGIN + 22
        by = ry + (row_h - badge_s) // 2
        draw.rounded_rectangle((bx, by, bx + badge_s, by + badge_s), radius=12, fill=PAL_OLIVE)
        nb = draw.textbbox((0, 0), num, font=get_font(20, bold=True))
        draw.text((bx + (badge_s - (nb[2] - nb[0])) // 2, by + (badge_s - (nb[3] - nb[1])) // 2 - 2), num, font=get_font(20, bold=True), fill=PAL_OFFWHITE)

        tx = bx + badge_s + 22
        draw.text((tx, ry + 16), title, font=get_font(22, bold=True), fill=PAL_INK)
        desc_y = ry + 48
        for dl in wrap_text(draw, desc, get_font(18), CONTENT_W - badge_s - 76)[:2]:
            draw.text((tx, desc_y), dl, font=get_font(18), fill=PAL_UMBER)
            desc_y += 25
    return canvas


def _render_carousel_edu(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(56 * sy)
    draw.text((MARGIN, cy), f"{ctx['brand_name'].upper()}  •  STUDIO INSIGHT", font=get_font(18, bold=True), fill=PAL_OLIVE)
    s_tag = (ctx["slide_badge"] or "SLIDE 01").upper()
    sb_w = draw.textbbox((0, 0), s_tag, font=get_font(18, bold=True))[2]
    draw.text((W - MARGIN - sb_w, cy), s_tag, font=get_font(18, bold=True), fill=PAL_UMBER)
    cy += 46

    f_head = get_font(52 if ctx["aspect_ratio"] == "1:1" else 58, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:3]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10
    cy += 16

    raw_pts = [x.strip() for x in ctx["extra_items"].split("\n") if x.strip()]
    if not raw_pts:
        raw_pts = [
            "Klien B2B menilai kredibilitas studio dari tampilan website sebelum menghubungi.",
            "Feed Instagram cepat tenggelam, sedangkan website menata portofolio terbaik secara permanen.",
            "Satu link profesional di bio memudahkan calon klien melihat paket & langsung chat WhatsApp.",
        ]

    footer_y = H - int(86 * sy)
    box_top = cy + 12
    box_bot = footer_y - 28
    gap = 16
    count = min(len(raw_pts), 3)
    card_h = (box_bot - box_top - gap * (count - 1)) // max(1, count)

    for idx, pt in enumerate(raw_pts[:3]):
        py = box_top + idx * (card_h + gap)
        draw.rounded_rectangle((MARGIN, py, W - MARGIN, py + card_h), radius=16, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
        draw.text((MARGIN + 24, py + 18), f"POIN 0{idx + 1}", font=get_font(16, bold=True), fill=PAL_OLIVE)
        ty = py + 48
        for wl in wrap_text(draw, pt, get_font(21), CONTENT_W - 48)[:3]:
            draw.text((MARGIN + 24, ty), wl, font=get_font(21), fill=PAL_INK)
            ty += 30

    draw.line([(MARGIN, footer_y), (W - MARGIN, footer_y)], fill=PAL_TAUPE_LINE, width=2)
    draw_domain_watermark(draw, ctx["domain_label"], None, MARGIN, footer_y + 22, PAL_UMBER)
    draw.text((W - MARGIN - 210, footer_y + 22), "Simpan & Bagikan →", font=get_font(18, bold=True), fill=PAL_OLIVE)
    return canvas


def _render_client_proof(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(52 * sy)
    draw_spaced_centered_text(draw, f"{ctx['brand_name'].upper()}  //  CLIENT SHOWCASE", W // 2, cy, get_font(18, bold=True), PAL_OLIVE, tracking=5)
    cy += 42

    q_h = int(250 * sy)
    draw.rounded_rectangle((MARGIN, cy, W - MARGIN, cy + q_h), radius=18, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
    draw.text((MARGIN + 32, cy + 16), "“", font=get_font(56, bold=True, serif=True), fill=PAL_OLIVE)

    qy = cy + 64
    for line in wrap_text(draw, ctx["headline"], get_font(27, bold=True, serif=True), CONTENT_W - 64)[:3]:
        draw.text((MARGIN + 32, qy), line, font=get_font(27, bold=True, serif=True), fill=PAL_INK)
        qy += 36

    author_txt = ctx["subheadline"].strip() or "Principal Architect — Studio Desain & Interior"
    draw.text((MARGIN + 32, cy + q_h - 44), f"— {author_txt}", font=get_font(19, bold=True), fill=PAL_OLIVE)
    cy += q_h + 22

    dom_y = H - int(34 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)

    avail_h = max((cta_y - 22) - cy, 240)
    viewport = render_clean_viewport(
        ctx["desktop_bytes"], CONTENT_W, avail_h, domain_label=ctx["domain_label"], show_chrome=True
    )
    canvas.paste(viewport, (MARGIN, cy), viewport)
    return canvas


def _render_feature_checklist(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(50 * sy)
    draw.text((MARGIN, cy), f"{ctx['brand_name'].upper()}  //  WHY WEBSITE", font=get_font(18, bold=True), fill=PAL_OLIVE)
    draw_domain_watermark(draw, ctx["domain_label"], None, W - MARGIN - 205, cy, PAL_UMBER)
    cy += 42

    f_head = get_font(48 if ctx["aspect_ratio"] == "1:1" else 54, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        draw.text((MARGIN, cy), line, font=f_head, fill=PAL_INK)
        lb = draw.textbbox((0, 0), line, font=f_head)
        cy += (lb[3] - lb[1]) + 10
    cy += 6

    if ctx["subheadline"].strip():
        for sline in wrap_text(draw, ctx["subheadline"], get_font(21), CONTENT_W)[:2]:
            draw.text((MARGIN, cy), sline, font=get_font(21), fill=PAL_UMBER)
            sb = draw.textbbox((0, 0), sline, font=get_font(21))
            cy += (sb[3] - sb[1]) + 6
    cy += 18

    gap = 16
    m_w = (CONTENT_W - gap * 2) // 3
    m_h = 92
    metrics = [("KECEPATAN", "< 0.8s Load"), ("TAMPILAN", "100% Mobile"), ("KONVERSI", "Direct WA")]
    for idx, (m_lbl, m_val) in enumerate(metrics):
        mx = MARGIN + idx * (m_w + gap)
        draw.rounded_rectangle((mx, cy, mx + m_w, cy + m_h), radius=14, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
        draw.text((mx + 18, cy + 16), m_lbl, font=get_font(15, bold=True), fill=PAL_OLIVE)
        draw.text((mx + 18, cy + 44), m_val, font=get_font(23, bold=True), fill=PAL_INK)
    cy += m_h + 22

    dom_y = H - int(34 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    raw_feats = [x.strip() for x in ctx["extra_items"].split("\n") if x.strip()]
    if not raw_feats:
        raw_feats = [
            "Struktur portofolio & katalog rapi yang meningkatkan kepercayaan calon klien",
            "Desain responsif yang nyaman dibuka langsung dari link bio Instagram",
            "Tombol konsultasi terhubung otomatis ke nomor WhatsApp bisnis Anda",
            "Pengerjaan terarah dengan panduan materi & revisi hingga siap tayang",
        ]

    list_bot = cta_y - 24
    f_count = min(len(raw_feats), 4)
    f_gap = 12
    f_h = (list_bot - cy - f_gap * (f_count - 1)) // max(1, f_count)

    for idx, ft in enumerate(raw_feats[:4]):
        fy = cy + idx * (f_h + f_gap)
        draw.rounded_rectangle((MARGIN, fy, W - MARGIN, fy + f_h), radius=14, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
        draw_check_icon(draw, MARGIN + 34, fy + f_h // 2, radius=14)
        lines_f = wrap_text(draw, ft, get_font(20, bold=True), CONTENT_W - 84)[:2]
        start_ty = fy + (f_h - len(lines_f) * 28) // 2
        for l_idx, wl in enumerate(lines_f):
            draw.text((MARGIN + 64, start_ty + l_idx * 28), wl, font=get_font(20, bold=True), fill=PAL_INK)
    return canvas


def _render_faq_board(ctx: dict) -> Image.Image:
    W, H, sy, MARGIN, CONTENT_W = ctx["W"], ctx["H"], ctx["sy"], ctx["MARGIN"], ctx["CONTENT_W"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    draw = ImageDraw.Draw(canvas)

    cy = int(52 * sy)
    draw_spaced_centered_text(draw, f"{ctx['brand_name'].upper()}  •  FREQUENTLY ASKED QUESTIONS", W // 2, cy, get_font(17, bold=True), PAL_OLIVE, tracking=4)
    cy += 38

    f_head = get_font(48 if ctx["aspect_ratio"] == "1:1" else 54, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, CONTENT_W)[:2]:
        lb = draw.textbbox((0, 0), line, font=f_head)
        draw.text(((W - (lb[2] - lb[0])) // 2, cy), line, font=f_head, fill=PAL_INK)
        cy += (lb[3] - lb[1]) + 8
    cy += 18

    dom_y = H - int(34 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    raw_qa = [x.strip() for x in ctx["extra_items"].split("\n") if x.strip()]
    qa_pairs: list[tuple[str, str]] = []
    for item in raw_qa:
        if "|" in item:
            q, a = item.split("|", 1)
            qa_pairs.append((q.strip(), a.strip()))
        else:
            qa_pairs.append((item, "Konsultasikan detail kebutuhan proyek Anda bersama tim ZIGFT Studio."))

    if not qa_pairs:
        qa_pairs = [
            ("Berapa lama proses pembuatan website?", "Landing page selesai dalam 2–4 hari kerja, sedangkan website studio multi-halaman 5–10 hari kerja."),
            ("Apakah sudah termasuk link siap pakai & tombol WhatsApp?", "Ya, website langsung online dengan link siap pasang di bio IG serta tombol chat WhatsApp."),
            ("Bagaimana jika saya belum punya materi teks atau desain?", "Tim ZIGFT bantu menyusun struktur halaman & copywriting, Anda cukup kirim foto karya/produk."),
        ]

    q_top = cy + 6
    q_bot = cta_y - 24
    q_count = min(len(qa_pairs), 3)
    q_gap = 16
    q_h = (q_bot - q_top - q_gap * (q_count - 1)) // max(1, q_count)

    for idx, (q_txt, a_txt) in enumerate(qa_pairs[:3]):
        qy = q_top + idx * (q_h + q_gap)
        draw.rounded_rectangle((MARGIN, qy, W - MARGIN, qy + q_h), radius=16, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)
        cur_qy = qy + 18
        f_q = get_font(20, bold=True)
        for ql in wrap_text(draw, f"Q0{idx + 1}.  {q_txt}", f_q, CONTENT_W - 52)[:2]:
            draw.text((MARGIN + 26, cur_qy), ql, font=f_q, fill=PAL_OLIVE)
            cur_qy += 28
        ay = cur_qy + 6
        for wl in wrap_text(draw, a_txt, get_font(19), CONTENT_W - 52)[:3]:
            draw.text((MARGIN + 26, ay), wl, font=get_font(19), fill=PAL_UMBER)
            ay += 27
    return canvas


def _render_announcement_promo(ctx: dict) -> Image.Image:
    W, H, sy = ctx["W"], ctx["H"], ctx["sy"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_STONE)
    draw = ImageDraw.Draw(canvas)

    card_pad = 48
    draw.rounded_rectangle((card_pad, card_pad, W - card_pad, H - card_pad), radius=24, fill=PAL_SAND, outline=PAL_TAUPE_LINE, width=2)

    cy = card_pad + int(38 * sy)
    badge_txt = "LIMITED PROMO SLOT" if ctx["pricing_mode"] == "single_promo" else "OPEN PROJECT SLOT"
    bw = draw.textbbox((0, 0), badge_txt, font=get_font(17, bold=True))[2] + 36
    draw.rounded_rectangle((W // 2 - bw // 2, cy, W // 2 + bw // 2, cy + 38), radius=19, fill=PAL_OLIVE)
    draw.text((W // 2 - bw // 2 + 18, cy + 9), badge_txt, font=get_font(17, bold=True), fill=PAL_OFFWHITE)
    cy += 58

    f_head = get_font(52 if ctx["aspect_ratio"] == "1:1" else 58, bold=True, serif=True)
    for line in wrap_text(draw, ctx["headline"], f_head, W - card_pad * 2 - 60)[:2]:
        lb = draw.textbbox((0, 0), line, font=f_head)
        draw.text(((W - (lb[2] - lb[0])) // 2, cy), line, font=f_head, fill=PAL_INK)
        cy += (lb[3] - lb[1]) + 10
    cy += 8

    if ctx["subheadline"].strip():
        for sline in wrap_text(draw, ctx["subheadline"], get_font(22), W - card_pad * 2 - 80)[:2]:
            sb = draw.textbbox((0, 0), sline, font=get_font(22))
            draw.text(((W - (sb[2] - sb[0])) // 2, cy), sline, font=get_font(22), fill=PAL_UMBER)
            cy += (sb[3] - sb[1]) + 6

    dom_y = H - card_pad - int(36 * sy)
    draw_domain_watermark(draw, ctx["domain_label"], W // 2, None, dom_y, PAL_OLIVE)
    cta_y = dom_y - int(74 * sy)
    draw_cta_pill(canvas, ctx["cta_text"], W // 2, None, cta_y, PAL_INK, PAL_OFFWHITE, height=62)
    draw = ImageDraw.Draw(canvas)

    box_top = cy + 24
    box_bot = cta_y - 26
    bx1, bx2 = card_pad + 44, W - card_pad - 44
    draw.rounded_rectangle((bx1, box_top, bx2, box_bot), radius=18, fill=PAL_ALABASTER, outline=PAL_TAUPE_LINE, width=2)

    by = box_top + int(28 * sy)
    if ctx["pricing_mode"] == "single_promo":
        lbl_b = draw.textbbox((0, 0), ctx["promo_desc"].upper(), font=get_font(19, bold=True))
        draw.text(((W - (lbl_b[2] - lbl_b[0])) // 2, by), ctx["promo_desc"].upper(), font=get_font(19, bold=True), fill=PAL_OLIVE)
        by += 36
        prc_b = draw.textbbox((0, 0), ctx["promo_price"], font=get_font(68, bold=True, serif=True))
        draw.text(((W - (prc_b[2] - prc_b[0])) // 2, by), ctx["promo_price"], font=get_font(68, bold=True, serif=True), fill=PAL_INK)
        by += 88
        note_txt = "Termasuk desain custom, mobile-ready & tombol WhatsApp"
        nb = draw.textbbox((0, 0), note_txt, font=get_font(20, bold=True))
        draw.text(((W - (nb[2] - nb[0])) // 2, by), note_txt, font=get_font(20, bold=True), fill=PAL_UMBER)
    else:
        lbl_b = draw.textbbox((0, 0), "INVESTASI WEBSITE MULAI DARI", font=get_font(18, bold=True))
        draw.text(((W - (lbl_b[2] - lbl_b[0])) // 2, by), "INVESTASI WEBSITE MULAI DARI", font=get_font(18, bold=True), fill=PAL_OLIVE)
        by += 34
        prc_b = draw.textbbox((0, 0), ctx["p1_price"], font=get_font(64, bold=True, serif=True))
        draw.text(((W - (prc_b[2] - prc_b[0])) // 2, by), ctx["p1_price"], font=get_font(64, bold=True, serif=True), fill=PAL_INK)
        by += 84
        summary_txt = f"{ctx['p1_label']}: {ctx['p1_price']}   •   {ctx['p2_label']}: {ctx['p2_price']}   •   {ctx['p3_label']}: {ctx['p3_price']}"
        sb = draw.textbbox((0, 0), summary_txt, font=get_font(18, bold=True))
        draw.text(((W - (sb[2] - sb[0])) // 2, by), summary_txt, font=get_font(18, bold=True), fill=PAL_UMBER)
    return canvas


def _render_highlight_cover(ctx: dict) -> Image.Image:
    W, H = ctx["W"], ctx["H"]
    canvas = ctx["custom_canvas"] if ctx["custom_canvas"] else Image.new("RGBA", (W, H), PAL_SAND)
    cx, cy = W // 2, H // 2
    ring_r = 250

    med_shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(med_shadow).ellipse(
        (cx - ring_r, cy - ring_r + 10, cx + ring_r, cy + ring_r + 10),
        fill=(24, 23, 21, 34),
    )
    canvas = Image.alpha_composite(canvas, med_shadow.filter(ImageFilter.GaussianBlur(radius=16)))
    draw = ImageDraw.Draw(canvas)

    draw.ellipse((cx - ring_r - 24, cy - ring_r - 24, cx + ring_r + 24, cy + ring_r + 24), outline=PAL_TAUPE_LINE, width=2)
    draw.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), fill=PAL_ALABASTER, outline=PAL_OLIVE, width=5)
    draw.ellipse((cx - ring_r + 18, cy - ring_r + 18, cx + ring_r - 18, cy + ring_r - 18), outline=PAL_TAUPE_LINE, width=2)

    dy = cy - 92
    draw.polygon([(cx, dy - 9), (cx + 9, dy), (cx, dy + 9), (cx - 9, dy)], fill=PAL_OLIVE)

    label_txt = (ctx["headline"].strip() or "PRICE LIST").upper()
    font_size = 48
    f_hl = get_font(font_size, bold=True, serif=True)
    lb = draw.textbbox((0, 0), label_txt, font=f_hl)
    while (lb[2] - lb[0]) > 380 and font_size > 24:
        font_size -= 2
        f_hl = get_font(font_size, bold=True, serif=True)
        lb = draw.textbbox((0, 0), label_txt, font=f_hl)
    text_h = lb[3] - lb[1]
    draw.text((cx - (lb[2] - lb[0]) // 2, cy - 22 - text_h // 2), label_txt, font=f_hl, fill=PAL_INK)

    draw.line([(cx - 64, cy + 32), (cx + 64, cy + 32)], fill=PAL_OLIVE, width=3)
    sub_txt = (ctx["brand_name"].strip() or "ZIGFT STUDIO").upper()
    draw_spaced_centered_text(draw, sub_txt, cx, cy + 52, get_font(17, bold=True), PAL_OLIVE, tracking=4)
    return canvas


TEMPLATE_REGISTRY = {
    "carousel_cover": _render_carousel_cover,
    "editorial_quote": _render_editorial_quote,
    "case_study": _render_case_study,
    "stat_insight": _render_stat_insight,
    "editorial_arch": _render_editorial_arch,
    "obsidian_studio": _render_obsidian_studio,
    "blueprint_grid": _render_blueprint_grid,
    "split_showcase": _render_split_showcase,
    "before_after": _render_before_after,
    "gallery_frame": _render_gallery_frame,
    "pricelist_board": _render_pricelist_board,
    "workflow_steps": _render_workflow_steps,
    "carousel_edu": _render_carousel_edu,
    "client_proof": _render_client_proof,
    "feature_checklist": _render_feature_checklist,
    "faq_board": _render_faq_board,
    "announcement_promo": _render_announcement_promo,
    "highlight_cover": _render_highlight_cover,
}


def generate_ad_template(**kwargs) -> io.BytesIO:
    W = 1080
    H = 1350 if kwargs.get("aspect_ratio") == "4:5" else 1080
    sy = H / 1080.0
    MARGIN = 72
    CONTENT_W = W - MARGIN * 2

    custom_canvas = None
    bg_bytes = kwargs.get("bg_bytes")
    if bg_bytes:
        bg = Image.open(io.BytesIO(bg_bytes)).convert("RGB")
        bg = ImageOps.fit(bg, (W, H), method=Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=3.0))
        custom_canvas = Image.alpha_composite(bg.convert("RGBA"), Image.new("RGBA", (W, H), (239, 235, 227, 215)))

    ctx = {
        **kwargs,
        "W": W,
        "H": H,
        "sy": sy,
        "MARGIN": MARGIN,
        "CONTENT_W": CONTENT_W,
        "custom_canvas": custom_canvas,
    }

    renderer = TEMPLATE_REGISTRY.get(kwargs.get("template_id", ""), _render_carousel_cover)
    canvas = renderer(ctx)

    grain_level = float(kwargs.get("grain_level", 0.0))
    if grain_level > 0:
        w_f, h_f = canvas.size
        noise_small = Image.frombytes("L", (w_f // 2, h_f // 2), os.urandom((w_f // 2) * (h_f // 2)))
        noise = noise_small.resize((w_f, h_f), Image.Resampling.BILINEAR).convert("RGB")
        final_rgb = Image.blend(canvas.convert("RGB"), noise, alpha=min(grain_level, 0.06))
    else:
        final_rgb = canvas.convert("RGB")

    out = io.BytesIO()
    final_rgb.save(out, format="PNG", optimize=True)
    out.seek(0)
    return out
