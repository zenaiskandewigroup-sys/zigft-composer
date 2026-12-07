import os
import json
import uuid
import base64
import tempfile
from flask import Flask, render_template, request
from config import BUSINESS_PRESETS, CREATIVE_PRESETS
from engine.templates import generate_ad_template

app = Flask(__name__)

CACHE_DIR = os.path.join(tempfile.gettempdir(), "zigft_uploads")
os.makedirs(CACHE_DIR, exist_ok=True)


def _save_asset(session_id: str, slot: str, data: bytes) -> None:
    safe_sid = "".join(c for c in session_id if c.isalnum())[:32] or "default"
    path = os.path.join(CACHE_DIR, f"{safe_sid}_{slot}.bin")
    try:
        with open(path, "wb") as f:
            f.write(data)
    except Exception:
        pass


def _load_asset(session_id: str, slot: str) -> bytes | None:
    safe_sid = "".join(c for c in session_id if c.isalnum())[:32] or "default"
    path = os.path.join(CACHE_DIR, f"{safe_sid}_{slot}.bin")
    if os.path.exists(path):
        try:
            with open(path, "rb") as f:
                return f.read()
        except Exception:
            return None
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    session_id = request.form.get("session_id") or uuid.uuid4().hex

    form_data = {
        "niche_id": request.form.get("niche_id", "arsitek"),
        "pricing_mode": request.form.get("pricing_mode", "tiers"),
        "template_id": request.form.get("template_id", "pricelist_board"),
        "aspect_ratio": request.form.get("aspect_ratio", "4:5"),
        "brand_name": request.form.get("brand_name", "ZIGFT STUDIO"),
        "headline": request.form.get("headline", "Daftar Paket & Investasi Website Studio."),
        "subheadline": request.form.get("subheadline", "Pilih paket sesuai skala proyek dan kebutuhan bisnis Anda"),
        "domain_label": request.form.get("domain_label", "v0-zigft.vercel.app"),
        "cta_text": request.form.get("cta_text", "Konsultasi via Link Bio"),
        "slide_badge": request.form.get("slide_badge", "SLIDE 01"),
        "p1_label": request.form.get("p1_label", "1 halaman"),
        "p1_price": request.form.get("p1_price", "Rp2.500.000"),
        "p2_label": request.form.get("p2_label", "Hingga 5 halaman"),
        "p2_price": request.form.get("p2_price", "Rp5.500.000"),
        "p3_label": request.form.get("p3_label", "Hingga 8 halaman"),
        "p3_price": request.form.get("p3_price", "Rp9.500.000"),
        "promo_desc": request.form.get("promo_desc", "Landing Page Kilat Terima Beres"),
        "promo_price": request.form.get("promo_price", "Rp350.000"),
        "extra_items": request.form.get("extra_items", ""),
        "grain": request.form.get("grain", "0"),
        "creative_type": request.form.get("creative_type", "pricelist"),
    }

    for field_name, slot in [("desktop_shot", "desktop"), ("mobile_shot", "mobile"), ("bg_image", "bg")]:
        file_obj = request.files.get(field_name)
        if file_obj and file_obj.filename:
            _save_asset(session_id, slot, file_obj.read())

    desktop_bytes = _load_asset(session_id, "desktop")
    mobile_bytes = _load_asset(session_id, "mobile")
    bg_bytes = _load_asset(session_id, "bg")

    try:
        grain_val = float(form_data["grain"])
    except ValueError:
        grain_val = 0.0

    img_io = generate_ad_template(
        niche_id=form_data["niche_id"],
        template_id=form_data["template_id"],
        aspect_ratio=form_data["aspect_ratio"],
        brand_name=form_data["brand_name"],
        headline=form_data["headline"],
        subheadline=form_data["subheadline"],
        domain_label=form_data["domain_label"],
        cta_text=form_data["cta_text"],
        slide_badge=form_data["slide_badge"],
        pricing_mode=form_data["pricing_mode"],
        p1_label=form_data["p1_label"],
        p1_price=form_data["p1_price"],
        p2_label=form_data["p2_label"],
        p2_price=form_data["p2_price"],
        p3_label=form_data["p3_label"],
        p3_price=form_data["p3_price"],
        promo_price=form_data["promo_price"],
        promo_desc=form_data["promo_desc"],
        extra_items=form_data["extra_items"],
        desktop_bytes=desktop_bytes,
        mobile_bytes=mobile_bytes,
        bg_bytes=bg_bytes,
        grain_level=grain_val,
    )
    preview_b64 = base64.b64encode(img_io.getvalue()).decode("utf-8")

    clean_slug = "".join(c.lower() if c.isalnum() else "-" for c in form_data["headline"]).strip("-")
    while "--" in clean_slug:
        clean_slug = clean_slug.replace("--", "-")
    download_slug = clean_slug[:28].strip("-") or form_data["creative_type"]

    return render_template(
        "index.html",
        form=form_data,
        preview_b64=preview_b64,
        session_id=session_id,
        download_slug=download_slug,
        has_desktop=bool(desktop_bytes),
        has_mobile=bool(mobile_bytes),
        has_bg=bool(bg_bytes),
        presets_json=json.dumps(BUSINESS_PRESETS),
        creative_json=json.dumps(CREATIVE_PRESETS),
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
