const SETTINGS_KEY = 'zigft_agency_settings_v8';
const HISTORY_KEY = 'zigft_render_history_v8';

function getSettings() {
  try {
    return JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}');
  } catch (e) {
    return {};
  }
}

function saveSettings() {
  const cfg = {
    ai_url: document.getElementById('cfg_ai_url')?.value.trim() || '',
    ai_key: document.getElementById('cfg_ai_key')?.value.trim() || '',
    ai_model: document.getElementById('cfg_ai_model')?.value.trim() || '',
    ai_prompt: document.getElementById('cfg_ai_prompt')?.value.trim() || '',
    sb_url: document.getElementById('cfg_sb_url')?.value.trim() || '',
    sb_key: document.getElementById('cfg_sb_key')?.value.trim() || '',
    sb_bucket: document.getElementById('cfg_sb_bucket')?.value.trim() || 'zigft-renders',
    sb_auto: !!document.getElementById('cfg_sb_auto')?.checked,
    default_brand: document.getElementById('cfg_brand')?.value.trim() || 'ZIGFT STUDIO',
    default_domain: document.getElementById('cfg_domain')?.value.trim() || 'v0-zigft.vercel.app',
  };
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(cfg));
  loadSettingsIntoUI();
  const note = document.getElementById('settingsStatus');
  if (note) note.innerText = '✓ KONFIGURASI TERSIMPAN DI BROWSER';
}

function loadSettingsIntoUI() {
  const cfg = getSettings();
  if (document.getElementById('cfg_ai_url')) document.getElementById('cfg_ai_url').value = cfg.ai_url || '';
  if (document.getElementById('cfg_ai_key')) document.getElementById('cfg_ai_key').value = cfg.ai_key || '';
  if (document.getElementById('cfg_ai_model')) document.getElementById('cfg_ai_model').value = cfg.ai_model || '';
  if (document.getElementById('cfg_ai_prompt')) document.getElementById('cfg_ai_prompt').value = cfg.ai_prompt || '';
  if (document.getElementById('cfg_sb_url')) document.getElementById('cfg_sb_url').value = cfg.sb_url || '';
  if (document.getElementById('cfg_sb_key')) document.getElementById('cfg_sb_key').value = cfg.sb_key || '';
  if (document.getElementById('cfg_sb_bucket')) document.getElementById('cfg_sb_bucket').value = cfg.sb_bucket || '';
  if (document.getElementById('cfg_sb_auto')) document.getElementById('cfg_sb_auto').checked = !!cfg.sb_auto;
  if (document.getElementById('cfg_brand')) document.getElementById('cfg_brand').value = cfg.default_brand || '';
  if (document.getElementById('cfg_domain')) document.getElementById('cfg_domain').value = cfg.default_domain || '';

  const aiBadge = document.getElementById('dashAiStatus');
  if (aiBadge) aiBadge.innerText = (cfg.ai_url && cfg.ai_key) ? 'AI AGENT TERHUBUNG' : 'BELUM DIKONFIGURASI';
  const sbBadge = document.getElementById('dashStorageStatus');
  if (sbBadge) sbBadge.innerText = (cfg.sb_url && cfg.sb_key) ? 'SUPABASE STORAGE AKTIF' : 'LOCAL /TMP CACHE';
}

function switchView(viewName) {
  document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
  document.getElementById('view-' + viewName)?.classList.add('active');

  document.querySelectorAll('.nav-tab, .mobile-nav-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.view === viewName);
  });

  const floatBtn = document.getElementById('mobileFloatBtn');
  if (floatBtn) {
    const isStudio = (viewName === 'feed' || viewName === 'ads');
    floatBtn.style.display = (isStudio && window.innerWidth <= 1100) ? 'inline-flex' : 'none';
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function toggleDrawer() {
  document.getElementById('mobileDrawer')?.classList.toggle('open');
}

function scrollToActivePreview() {
  const isFeed = document.getElementById('view-feed')?.classList.contains('active');
  const target = document.getElementById(isFeed ? 'feedPreviewSection' : 'adsPreviewSection');
  if (target) target.scrollIntoView({ behavior: 'smooth' });
}

function copyText(elementId, btn) {
  const el = document.getElementById(elementId);
  if (!el) return;
  navigator.clipboard.writeText(el.innerText).then(() => {
    const old = btn.innerText;
    btn.innerText = '✓ Tersalin!';
    setTimeout(() => { btn.innerText = old; }, 1600);
  });
}

function submitStudio(mode, scrollAfter) {
  if (scrollAfter) sessionStorage.setItem('scrollAfterRender', mode);
  const st = document.getElementById(mode + 'Status');
  if (st) st.innerText = 'RENDERING...';
  document.getElementById(mode + 'Form')?.submit();
}

function autoRender(mode) {
  const toggle = document.getElementById(mode + 'AutoRender');
  const st = document.getElementById(mode + 'Status');
  if (toggle && toggle.checked) {
    submitStudio(mode, false);
  } else if (st) {
    st.innerText = 'UPDATED (KLIK RENDER)';
  }
}

function applyFeedPreset(key) {
  const p = window.FEED_PRESETS[key];
  if (!p) return;
  document.getElementById('feed_preset_key').value = key;
  document.getElementById('feed_template_id').value = p.template;
  document.getElementById('feed_aspect_ratio').value = p.ratio || '4:5';
  document.getElementById('feed_headline').value = p.headline;
  document.getElementById('feed_subheadline').value = p.sub;
  document.getElementById('feed_cta_text').value = p.cta;
  document.getElementById('feed_slide_badge').value = p.badge || 'SLIDE 01';
  document.getElementById('feed_stat_val').value = p.stat_val || '';
  document.getElementById('feed_extra_items').value = p.extra || '';

  document.querySelectorAll('#view-feed .format-card').forEach(el => {
    el.classList.toggle('active', el.dataset.preset === key);
  });
  autoRender('feed');
}

function onFeedTemplateChange() {
  const tpl = document.getElementById('feed_template_id').value;
  const qp = document.getElementById('feedHighlightPicks');
  if (qp) qp.style.display = (tpl === 'highlight_cover') ? 'flex' : 'none';
  if (tpl === 'highlight_cover') document.getElementById('feed_aspect_ratio').value = '1:1';
  autoRender('feed');
}

function setFeedHighlight(title) {
  document.getElementById('feed_preset_key').value = 'highlight';
  document.getElementById('feed_template_id').value = 'highlight_cover';
  document.getElementById('feed_aspect_ratio').value = '1:1';
  document.getElementById('feed_headline').value = title;
  submitStudio('feed', window.innerWidth <= 1100);
}

function applyAdsPreset(key) {
  const p = window.ADS_PRESETS[key];
  if (!p) return;
  document.getElementById('ads_niche_id').value = key;
  document.getElementById('ads_pricing_mode').value = p.pricing_mode;
  document.getElementById('ads_template_id').value = p.template_id;
  document.getElementById('ads_aspect_ratio').value = p.ratio || '4:5';
  document.getElementById('ads_headline').value = p.headline;
  document.getElementById('ads_subheadline').value = p.subheadline;
  document.getElementById('ads_domain_label').value = p.domain;
  document.getElementById('ads_cta_text').value = p.cta;

  document.querySelectorAll('#view-ads .niche-card').forEach(el => {
    el.classList.toggle('active', el.id === 'ads-niche-' + key);
  });

  if (p.pricing_mode === 'single_promo') {
    document.getElementById('ads-tier-box').style.display = 'none';
    document.getElementById('ads-promo-box').style.display = 'block';
    document.getElementById('ads_promo_desc').value = p.promo_desc;
    document.getElementById('ads_promo_price').value = p.promo_price;
  } else {
    document.getElementById('ads-tier-box').style.display = 'block';
    document.getElementById('ads-promo-box').style.display = 'none';
    ['p1_label', 'p1_price', 'p2_label', 'p2_price', 'p3_label', 'p3_price'].forEach(k => {
      document.getElementById('ads_' + k).value = p[k];
    });
  }
  autoRender('ads');
}

function filterCatalog(cat, btn) {
  document.querySelectorAll('.filter-bar .q-pill').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('.cat-card').forEach(card => {
    card.style.display = (cat === 'all' || card.dataset.category === cat) ? 'flex' : 'none';
  });
}

function openFromCatalog(category, presetKey, templateId) {
  if (category === 'feed') {
    switchView('feed');
    const p = window.FEED_PRESETS[presetKey];
    if (p) {
      document.getElementById('feed_preset_key').value = presetKey;
      document.getElementById('feed_aspect_ratio').value = p.ratio || '4:5';
      document.getElementById('feed_headline').value = p.headline;
      document.getElementById('feed_subheadline').value = p.sub;
      document.getElementById('feed_cta_text').value = p.cta;
      document.getElementById('feed_slide_badge').value = p.badge || 'SLIDE 01';
      document.getElementById('feed_stat_val').value = p.stat_val || '';
      document.getElementById('feed_extra_items').value = p.extra || '';
    }
    document.getElementById('feed_template_id').value = templateId;
    submitStudio('feed', window.innerWidth <= 1100);
  } else {
    switchView('ads');
    const p = window.ADS_PRESETS[presetKey];
    if (p) {
      document.getElementById('ads_niche_id').value = presetKey;
      document.getElementById('ads_pricing_mode').value = p.pricing_mode;
      document.getElementById('ads_headline').value = p.headline;
      document.getElementById('ads_subheadline').value = p.subheadline;
      document.getElementById('ads_cta_text').value = p.cta;
    }
    document.getElementById('ads_template_id').value = templateId;
    submitStudio('ads', window.innerWidth <= 1100);
  }
}

async function generateAiCopy(mode) {
  const cfg = getSettings();
  if (!cfg.ai_url || !cfg.ai_key) {
    alert('Isi API Endpoint dan API Key terlebih dahulu di menu Settings.');
    switchView('settings');
    return;
  }
  const topicInput = document.getElementById(mode + '_ai_topic');
  const btn = document.getElementById(mode + '_ai_btn');
  const oldLabel = btn.innerText;
  btn.innerText = 'AI Menulis...';
  btn.disabled = true;

  try {
    const res = await fetch('/api/ai-copy', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        api_url: cfg.ai_url,
        api_key: cfg.ai_key,
        model: cfg.ai_model,
        system_prompt: cfg.ai_prompt,
        topic: topicInput?.value || 'Website untuk Biro Arsitek & Interior',
        mode: mode,
      }),
    });
    const data = await res.json();
    if (!data.ok) {
      alert('Gagal AI Agent: ' + data.error);
    } else {
      const r = data.result;
      if (r.headline) document.getElementById(mode + '_headline').value = r.headline;
      if (r.subheadline) document.getElementById(mode + '_subheadline').value = r.subheadline;
      if (r.cta) document.getElementById(mode + '_cta_text').value = r.cta;
      if (mode === 'feed') {
        if (r.stat_val && document.getElementById('feed_stat_val')) document.getElementById('feed_stat_val').value = r.stat_val;
        if (r.extra_items && document.getElementById('feed_extra_items')) document.getElementById('feed_extra_items').value = r.extra_items;
      }
      submitStudio(mode, false);
    }
  } catch (err) {
    alert('Koneksi AI error: ' + err.message);
  } finally {
    btn.innerText = oldLabel;
    btn.disabled = false;
  }
}

async function uploadToExternalStorage(mode) {
  const cfg = getSettings();
  if (!cfg.sb_url || !cfg.sb_key) {
    alert('Konfigurasi Supabase Storage belum diisi di menu Settings.');
    switchView('settings');
    return;
  }
  const b64 = mode === 'feed' ? window.FEED_B64 : window.ADS_B64;
  const filename = `zigft-${mode}-${Date.now()}.png`;
  const btn = document.getElementById(mode + '_upload_btn');
  if (btn) btn.innerText = 'Uploading...';

  try {
    const res = await fetch('/api/storage-upload', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        supabase_url: cfg.sb_url,
        supabase_key: cfg.sb_key,
        bucket: cfg.sb_bucket || 'zigft-renders',
        filename: filename,
        image_b64: b64,
      }),
    });
    const data = await res.json();
    if (data.ok) {
      if (btn) btn.innerText = '✓ Tersimpan di Cloud Storage';
      navigator.clipboard?.writeText(data.url);
    } else {
      alert('Gagal upload storage: ' + data.error);
      if (btn) btn.innerText = 'Simpan ke Cloud Storage';
    }
  } catch (e) {
    alert('Error storage: ' + e.message);
  }
}

function syncLocalDashboard() {
  let state = { total: 0, feed: 0, ads: 0, logs: [] };
  try {
    const saved = JSON.parse(localStorage.getItem(HISTORY_KEY) || 'null');
    if (saved) state = saved;
  } catch (e) {}

  if (window.JUST_RENDERED === 'feed' || window.JUST_RENDERED === 'ads') {
    state.total += 1;
    if (window.JUST_RENDERED === 'feed') state.feed += 1;
    if (window.JUST_RENDERED === 'ads') state.ads += 1;
    state.logs.unshift({
      mode: window.JUST_RENDERED.toUpperCase(),
      template: window.JUST_RENDERED === 'feed' ? window.FEED_ACTIVE_TPL : window.ADS_ACTIVE_TPL,
      title: window.JUST_RENDERED === 'feed' ? window.FEED_ACTIVE_HEAD : window.ADS_ACTIVE_HEAD,
      time: new Date().toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
    });
    state.logs = state.logs.slice(0, 8);
    localStorage.setItem(HISTORY_KEY, JSON.stringify(state));
  }

  const serverTotal = parseInt(document.getElementById('statTotal')?.dataset.server || '0', 10);
  const finalTotal = Math.max(state.total, serverTotal);
  const finalFeed = Math.max(state.feed, parseInt(document.getElementById('statFeed')?.dataset.server || '0', 10));
  const finalAds = Math.max(state.ads, parseInt(document.getElementById('statAds')?.dataset.server || '0', 10));

  if (document.getElementById('statTotal')) document.getElementById('statTotal').innerText = finalTotal;
  if (document.getElementById('statFeed')) document.getElementById('statFeed').innerText = finalFeed;
  if (document.getElementById('statAds')) document.getElementById('statAds').innerText = finalAds;

  const listEl = document.getElementById('dashLogList');
  if (listEl && state.logs.length > 0) {
    listEl.innerHTML = state.logs.map(item => `
      <div class="hist-row">
        <div>
          <div style="font-size:12px;font-weight:650">${item.title}</div>
          <div style="font:10px Geist Mono,monospace;color:var(--muted)">${item.template.toUpperCase()} · ${item.time}</div>
        </div>
        <span class="hist-badge">${item.mode}</span>
      </div>
    `).join('');
  }
}

window.addEventListener('DOMContentLoaded', () => {
  loadSettingsIntoUI();
  syncLocalDashboard();

  document.querySelectorAll('#view-feed .format-card').forEach(el => {
    el.classList.toggle('active', el.dataset.preset === window.FEED_ACTIVE_PRESET);
  });

  const cfg = getSettings();
  if (cfg.sb_auto && (window.JUST_RENDERED === 'feed' || window.JUST_RENDERED === 'ads')) {
    uploadToExternalStorage(window.JUST_RENDERED);
  }

  const scrollTarget = sessionStorage.getItem('scrollAfterRender');
  if (scrollTarget) {
    sessionStorage.removeItem('scrollAfterRender');
    const el = document.getElementById(scrollTarget === 'feed' ? 'feedPreviewSection' : 'adsPreviewSection');
    if (el) setTimeout(() => el.scrollIntoView({ behavior: 'smooth' }), 120);
  }
});
