import os
import json
import uuid
import base64
import tempfile
import urllib.request
import urllib.error
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from config import (
    FEED_PRESETS,
    ADS_PRESETS,
    TEMPLATE_CATALOG,
    AGENCY_PROFILE_KIT,
    AGENCY_CAPTIONS,
)
from engine.templates import generate_ad_template

app = Flask(__name__)

CACHE_DIR = os.path.join(tempfile.gettempdir(), "zigft_uploads")
STATS_FILE = os.path.join(tempfile.gettempdir(), "zigft_render_stats.json")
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


def _load_stats() -> dict:
    default = {"total": 0, "feed": 0, "ads": 0, "history": []}
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return {**default, **data}
        except Exception:
            pass
    return default


def _record_render(studio: str, template_id: str, headline: str, ratio: str) -> dict:
    stats = _load_stats()
    stats["total"] = int(stats.get("total", 0)) + 1
    if studio == "feed":
        stats["feed"] = int(stats.get("feed", 0)) + 1
    elif studio == "ads":
        stats["ads"] = int(stats.get("ads", 0)) + 1

    entry = {
        "studio": studio.upper(),
        "template_id": template_id,
        "headline": headline[:64],
        "ratio": ratio,
        "time": datetime.now().strftime("%H:%M:%S"),
    }
    history = stats.get("history", [])
    history.insert(0, entry)
    stats["history"] = history[:8]
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f)
    except Exception:
        pass
    return stats


def _slugify(text: str, fallback: str) -> str:
    clean = "".join(c.lower() if c.isalnum() else "-" for c in text).strip("-")
    while "--" in clean:
        clean = clean.replace("--", "-")
    return clean[:28].strip("-") or fallback


@app.route("/", methods=["GET", "POST"])
def index():
    session_id = request.form.get("session_id") or uuid.uuid4().hex
    studio_mode = request.form.get("studio_mode", "")
    active_view = request.form.get("active_view") or ("feed" if studio_mode == "feed" else "ads" if studio_mode == "ads" else "dashboard")

    feed_form = {
        "preset_key": request.form.get("feed_preset_key", "carousel_cover"),
        "template_id": request.form.get("feed_template_id", "carousel_cover"),
        "aspect_ratio": request.form.get("feed_aspect_ratio", "4:5"),
        "brand_name": request.form.get("feed_brand_name", "ZIGFT STUDIO"),
        "headline": request.form.get("feed_headline", FEED_PRESETS["carousel_cover"]["headline"]),
        "subheadline": request.form.get("feed_subheadline", FEED_PRESETS["carousel_cover"]["sub"]),
        "domain_label": request.form.get("feed_domain_label", "v0-zigft.vercel.app"),
        "cta_text": request.form.get("feed_cta_text", FEED_PRESETS["carousel_cover"]["cta"]),
        "slide_badge": request.form.get("feed_slide_badge", FEED_PRESETS["carousel_cover"]["badge"]),
        "stat_val": request.form.get("feed_stat_val", FEED_PRESETS["carousel_cover"]["stat_val"]),
        "extra_items": request.form.get("feed_extra_items", FEED_PRESETS["carousel_cover"]["extra"]),
        "pricing_mode": request.form.get("feed_pricing_mode", "tiers"),
        "p1_label": request.form.get("feed_p1_label", "1 halaman"),
        "p1_price": request.form.get("feed_p1_price", "Rp2.500.000"),
        "p2_label": request.form.get("feed_p2_label", "Hingga 5 halaman"),
        "p2_price": request.form.get("feed_p2_price", "Rp5.500.000"),
        "p3_label": request.form.get("feed_p3_label", "Hingga 8 halaman"),
        "p3_price": request.form.get("feed_p3_price", "Rp9.500.000"),
        "promo_desc": request.form.get("feed_promo_desc", "Bespoke Landing Page • Ready to Launch"),
        "promo_price": request.form.get("feed_promo_price", "Rp350.000"),
    }

    ads_form = {
        "niche_id": request.form.get("ads_niche_id", "arsitek"),
        "pricing_mode": request.form.get("ads_pricing_mode", "tiers"),
        "template_id": request.form.get("ads_template_id", "editorial_arch"),
        "aspect_ratio": request.form.get("ads_aspect_ratio", "4:5"),
        "brand_name": request.form.get("ads_brand_name", "ZIGFT STUDIO"),
        "headline": request.form.get("ads_headline", ADS_PRESETS["arsitek"]["headline"]),
        "subheadline": request.form.get("ads_subheadline", ADS_PRESETS["arsitek"]["subheadline"]),
        "domain_label": request.form.get("ads_domain_label", "v0-zigft.vercel.app"),
        "cta_text": request.form.get("ads_cta_text", "Cek Link di Bio"),
        "p1_label": request.form.get("ads_p1_label", "1 halaman"),
        "p1_price": request.form.get("ads_p1_price", "Rp2.500.000"),
        "p2_label": request.form.get("ads_p2_label", "Hingga 5 halaman"),
        "p2_price": request.form.get("ads_p2_price", "Rp5.500.000"),
        "p3_label": request.form.get("ads_p3_label", "Hingga 8 halaman"),
        "p3_price": request.form.get("ads_p3_price", "Rp9.500.000"),
        "promo_desc": request.form.get("ads_promo_desc", "Bespoke Landing Page • Ready to Launch"),
        "promo_price": request.form.get("ads_promo_price", "Rp350.000"),
    }

    for field_name, slot in [
        ("feed_desktop_shot", "desktop"),
        ("feed_bg_image", "feed_bg"),
        ("ads_desktop_shot", "desktop"),
        ("ads_mobile_shot", "mobile"),
        ("ads_bg_image", "ads_bg"),
    ]:
        file_obj = request.files.get(field_name)
        if file_obj and file_obj.filename:
            _save_asset(session_id, slot, file_obj.read())

    desktop_bytes = _load_asset(session_id, "desktop")
    mobile_bytes = _load_asset(session_id, "mobile")
    feed_bg_bytes = _load_asset(session_id, "feed_bg")
    ads_bg_bytes = _load_asset(session_id, "ads_bg")

    feed_io = generate_ad_template(
        niche_id="arsitek",
        template_id=feed_form["template_id"],
        aspect_ratio=feed_form["aspect_ratio"],
        brand_name=feed_form["brand_name"],
        headline=feed_form["headline"],
        subheadline=feed_form["subheadline"],
        domain_label=feed_form["domain_label"],
        cta_text=feed_form["cta_text"],
        slide_badge=feed_form["slide_badge"],
        stat_val=feed_form["stat_val"],
        extra_items=feed_form["extra_items"],
        pricing_mode=feed_form["pricing_mode"],
        p1_label=feed_form["p1_label"],
        p1_price=feed_form["p1_price"],
        p2_label=feed_form["p2_label"],
        p2_price=feed_form["p2_price"],
        p3_label=feed_form["p3_label"],
        p3_price=feed_form["p3_price"],
        promo_desc=feed_form["promo_desc"],
        promo_price=feed_form["promo_price"],
        desktop_bytes=desktop_bytes,
        mobile_bytes=mobile_bytes,
        bg_bytes=feed_bg_bytes,
    )
    feed_b64 = base64.b64encode(feed_io.getvalue()).decode("utf-8")

    ads_io = generate_ad_template(
        niche_id=ads_form["niche_id"],
        template_id=ads_form["template_id"],
        aspect_ratio=ads_form["aspect_ratio"],
        brand_name=ads_form["brand_name"],
        headline=ads_form["headline"],
        subheadline=ads_form["subheadline"],
        domain_label=ads_form["domain_label"],
        cta_text=ads_form["cta_text"],
        slide_badge="ADS",
        stat_val="",
        extra_items="",
        pricing_mode=ads_form["pricing_mode"],
        p1_label=ads_form["p1_label"],
        p1_price=ads_form["p1_price"],
        p2_label=ads_form["p2_label"],
        p2_price=ads_form["p2_price"],
        p3_label=ads_form["p3_label"],
        p3_price=ads_form["p3_price"],
        promo_desc=ads_form["promo_desc"],
        promo_price=ads_form["promo_price"],
        desktop_bytes=desktop_bytes,
        mobile_bytes=mobile_bytes,
        bg_bytes=ads_bg_bytes,
    )
    ads_b64 = base64.b64encode(ads_io.getvalue()).decode("utf-8")

    if request.method == "POST" and studio_mode in ("feed", "ads"):
        target_form = feed_form if studio_mode == "feed" else ads_form
        stats = _record_render(
            studio_mode,
            target_form["template_id"],
            target_form["headline"],
            target_form["aspect_ratio"],
        )
    else:
        stats = _load_stats()

    return render_template(
        "index.html",
        active_view=active_view,
        studio_mode=studio_mode,
        session_id=session_id,
        feed=feed_form,
        ads=ads_form,
        feed_b64=feed_b64,
        ads_b64=ads_b64,
        feed_slug=_slugify(feed_form["headline"], "feed"),
        ads_slug=_slugify(ads_form["headline"], "ads"),
        has_desktop=bool(desktop_bytes),
        has_mobile=bool(mobile_bytes),
        has_feed_bg=bool(feed_bg_bytes),
        has_ads_bg=bool(ads_bg_bytes),
        stats=stats,
        feed_presets_json=json.dumps(FEED_PRESETS),
        ads_presets_json=json.dumps(ADS_PRESETS),
        catalog=TEMPLATE_CATALOG,
        agency_kit=AGENCY_PROFILE_KIT,
        agency_captions=AGENCY_CAPTIONS,
    )


@app.route("/api/ai-copy", methods=["POST"])
def api_ai_copy():
    """Endpoint dinamis AI Agent tanpa hardcode API key/URL di kode sumber."""
    data = request.get_json(silent=True) or {}
    api_url = (data.get("api_url") or os.environ.get("ZIGFT_AI_URL", "")).strip()
    api_key = (data.get("api_key") or os.environ.get("ZIGFT_AI_KEY", "")).strip()
    model = (data.get("model") or os.environ.get("ZIGFT_AI_MODEL", "gpt-4o-mini")).strip()
    system_prompt = (data.get("system_prompt") or "").strip()
    topic = (data.get("topic") or "Website untuk Biro Arsitek & Interior").strip()
    mode = (data.get("mode") or "feed").strip()

    if not api_url or not api_key:
        return jsonify({"ok": False, "error": "Konfigurasi AI Agent belum diisi di menu Settings."}), 400

    prompt = (
        f"Buatkan copywriting B2B premium dalam Bahasa Indonesia untuk ZIGFT Studio (Website Developer Agency) "
        f"mode '{mode}' dengan topik: '{topic}'. "
        "Balas HANYA dalam format JSON valid dengan key: "
        '{"headline": "...", "subheadline": "...", "cta": "...", "stat_val": "...", "extra_items": "poin 1\\npoin 2\\npoin 3"}.'
    )

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt or "Kamu adalah Creative Director B2B Website Developer Agency."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }

    req = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            content = raw["choices"][0]["message"]["content"].strip()
            if content.startswith("```"):
                content = content.strip("`").replace("json", "", 1).strip()
            parsed = json.loads(content)
            return jsonify({"ok": True, "result": parsed})
    except urllib.error.HTTPError as e:
        return jsonify({"ok": False, "error": f"HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')[:180]}"}), 502
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/storage-upload", methods=["POST"])
def api_storage_upload():
    """Upload hasil render PNG ke Supabase Storage berdasarkan konfigurasi Settings."""
    data = request.get_json(silent=True) or {}
    sb_url = (data.get("supabase_url") or os.environ.get("SUPABASE_URL", "")).strip().rstrip("/")
    sb_key = (data.get("supabase_key") or os.environ.get("SUPABASE_KEY", "")).strip()
    bucket = (data.get("bucket") or os.environ.get("SUPABASE_BUCKET", "zigft-renders")).strip()
    filename = (data.get("filename") or f"zigft-{uuid.uuid4().hex[:8]}.png").strip()
    image_b64 = (data.get("image_b64") or "").strip()

    if not sb_url or not sb_key or not image_b64:
        return jsonify({"ok": False, "error": "Konfigurasi Storage belum lengkap di Settings."}), 400

    try:
        img_bytes = base64.b64decode(image_b64)
        upload_endpoint = f"{sb_url}/storage/v1/object/{bucket}/{filename}"
        req = urllib.request.Request(
            upload_endpoint,
            data=img_bytes,
            headers={
                "Authorization": f"Bearer {sb_key}",
                "apikey": sb_key,
                "Content-Type": "image/png",
                "x-upsert": "true",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            _ = resp.read()
        public_url = f"{sb_url}/storage/v1/object/public/{bucket}/{filename}"
        return jsonify({"ok": True, "url": public_url})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
