let isFormDirty = false;

function markDirty() {
  isFormDirty = true;
  const status = document.getElementById('presetStatus');
  if (status) status.innerText = 'TEKS DIUBAH...';
  const floatBtn = document.getElementById('mobileFloatBtn');
  if (floatBtn) floatBtn.innerText = 'Render & Preview ↓';
}

function submitComposer(scrollToPreviewAfter) {
  if (scrollToPreviewAfter) {
    sessionStorage.setItem('scrollToPreviewAfterRender', '1');
  }
  const status = document.getElementById('presetStatus');
  if (status) status.innerText = 'RENDERING...';
  document.getElementById('composerForm')?.submit();
}

function switchView(viewName) {
  document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
  document.getElementById('view-' + viewName)?.classList.add('active');

  document.querySelectorAll('.nav-tab, .mobile-nav-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.view === viewName);
  });

  const floatBtn = document.getElementById('mobileFloatBtn');
  if (floatBtn) {
    floatBtn.style.display = (viewName === 'composer' && window.innerWidth <= 1040) ? 'inline-flex' : 'none';
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function toggleDrawer() {
  document.getElementById('mobileDrawer')?.classList.toggle('open');
}

function scrollToPreview() {
  if (isFormDirty) {
    submitComposer(true);
    return;
  }
  const target = document.getElementById('previewSection');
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

function autoRenderIfEnabled() {
  const toggle = document.getElementById('autoRenderToggle');
  const status = document.getElementById('presetStatus');
  if (toggle && toggle.checked) {
    submitComposer(false);
  } else if (status) {
    status.innerText = 'UPDATED (KLIK RENDER)';
  }
}

function onTemplateChange() {
  const tpl = document.getElementById('template_id').value;
  const quickPicks = document.getElementById('highlightQuickPicks');
  if (quickPicks) {
    quickPicks.style.display = (tpl === 'highlight_cover') ? 'flex' : 'none';
  }
  if (tpl === 'highlight_cover') {
    document.getElementById('aspect_ratio').value = '1:1';
  }
  autoRenderIfEnabled();
}

function setHighlightTitle(title) {
  document.getElementById('creative_type').value = 'highlight';
  document.getElementById('template_id').value = 'highlight_cover';
  document.getElementById('aspect_ratio').value = '1:1';
  document.getElementById('headline').value = title;
  submitComposer(window.innerWidth <= 1040);
}

function applyBusinessPreset(key) {
  const p = window.BUSINESS_PRESETS[key];
  if (!p) return;
  document.getElementById('niche_id').value = key;
  document.getElementById('pricing_mode').value = p.pricing_mode;
  document.getElementById('template_id').value = p.template_id;
  if (p.creative_type) document.getElementById('creative_type').value = p.creative_type;
  if (p.ratio) document.getElementById('aspect_ratio').value = p.ratio;
  document.getElementById('headline').value = p.headline;
  document.getElementById('subheadline').value = p.subheadline;
  document.getElementById('domain_label').value = p.domain;
  document.getElementById('cta_text').value = p.cta;

  document.querySelectorAll('.niche-card').forEach(e => e.classList.remove('active'));
  document.getElementById('btn-' + key)?.classList.add('active');

  if (p.pricing_mode === 'single_promo') {
    document.getElementById('tier-box').style.display = 'none';
    document.getElementById('promo-box').style.display = 'block';
    document.getElementById('promo_desc').value = p.promo_desc;
    document.getElementById('promo_price').value = p.promo_price;
  } else {
    document.getElementById('tier-box').style.display = 'block';
    document.getElementById('promo-box').style.display = 'none';
    ['p1_label', 'p1_price', 'p2_label', 'p2_price', 'p3_label', 'p3_price'].forEach(k => {
      document.getElementById(k).value = p[k];
    });
  }
  autoRenderIfEnabled();
}

function applyCreative(key) {
  const p = window.CREATIVE[key];
  if (!p) return;
  document.getElementById('creative_type').value = key;
  document.getElementById('template_id').value = p.template;
  if (p.ratio) {
    document.getElementById('aspect_ratio').value = p.ratio;
  }
  document.getElementById('headline').value = p.headline;
  document.getElementById('subheadline').value = p.sub;
  document.getElementById('cta_text').value = p.cta;
  if (p.extra !== undefined) {
    document.getElementById('extra_items').value = p.extra;
  }
  document.querySelectorAll('.format-card').forEach(e => {
    e.classList.toggle('active', e.dataset.format === key);
  });
  autoRenderIfEnabled();
}

function selectFromCatalog(creativeKey, templateId) {
  switchView('composer');
  const p = window.CREATIVE[creativeKey];
  if (p) {
    document.getElementById('creative_type').value = creativeKey;
    if (p.ratio) document.getElementById('aspect_ratio').value = p.ratio;
    document.getElementById('headline').value = p.headline;
    document.getElementById('subheadline').value = p.sub;
    document.getElementById('cta_text').value = p.cta;
    if (p.extra !== undefined) document.getElementById('extra_items').value = p.extra;
  }
  document.getElementById('template_id').value = templateId;
  submitComposer(window.innerWidth <= 1040);
}

window.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.format-card').forEach(e => {
    e.classList.toggle('active', e.dataset.format === window.ACTIVE_CREATIVE);
  });

  if (sessionStorage.getItem('scrollToPreviewAfterRender') === '1') {
    sessionStorage.removeItem('scrollToPreviewAfterRender');
    const target = document.getElementById('previewSection');
    if (target) {
      setTimeout(() => target.scrollIntoView({ behavior: 'smooth' }), 120);
    }
  }
});
