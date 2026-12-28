/* Al Rahal Auto Maintenance — main.js (no dependencies) */
(() => {
  const WA = document.documentElement.dataset.wa; // set in <html data-wa="971557479292">

  /* Mobile drawer */
  const drawer = document.getElementById('drawer');
  const open = () => { drawer.setAttribute('data-open', ''); document.body.style.overflow = 'hidden'; };
  const close = () => { drawer.removeAttribute('data-open'); document.body.style.overflow = ''; };
  document.querySelectorAll('[data-open-drawer]').forEach(b => b.addEventListener('click', open));
  document.querySelectorAll('[data-close-drawer]').forEach(b => b.addEventListener('click', close));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });

  /* Image fallback: if an image is missing, show a labelled placeholder so the layout never breaks */
  document.querySelectorAll('img[data-fallback]').forEach(img => {
    const show = () => {
      if (img.dataset.done) return; img.dataset.done = 1;
      const box = document.createElement('div');
      box.className = 'img-fallback';
      box.title = 'Photo coming soon';
      box.dataset.src = img.getAttribute('src');
      box.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 6 8 15v18l16 9 16-9V15z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M15 31 24 13l9 18h-4.5L24 22l-4.5 9z" fill="currentColor"/></svg>';
      img.replaceWith(box);
    };
    img.addEventListener('error', show);
    if (img.complete && img.naturalWidth === 0) show();
  });

  /* Brand strip: revealed by the first logo that loads (inline onload); items without a file remove themselves */
  document.querySelectorAll('.lstrip img').forEach(im => { if (im.complete && im.naturalWidth > 0) im.closest('.lstrip').hidden = false; });

  /* Gallery: keep branded placeholders, just relabel the caption when a photo is missing */
  const gal = document.querySelector('.gallery');
  if (gal) {
    setTimeout(() => { gal.querySelectorAll('figure').forEach(f => { if (f.querySelector('.img-fallback')) { const cap = f.querySelector('figcaption'); if (cap) cap.textContent = 'Photo coming soon'; } }); }, 1200);
  }

  /* Reveal (one entrance per section) */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { threshold: .12 });
    document.querySelectorAll('.reveal').forEach(el => io.observe(el));
  } else document.querySelectorAll('.reveal').forEach(el => el.classList.add('is-in'));

  /* Counters */
  const animate = el => {
    const end = parseFloat(el.dataset.count), suffix = el.dataset.suffix || '', dur = 1400, t0 = performance.now();
    const step = t => { const p = Math.min(1, (t - t0) / dur), v = Math.round(end * (1 - Math.pow(1 - p, 3))); el.textContent = v.toLocaleString() + suffix; if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };
  if ('IntersectionObserver' in window) {
    const io2 = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { animate(e.target); io2.unobserve(e.target); } }), { threshold: .5 });
    document.querySelectorAll('[data-count]').forEach(el => io2.observe(el));
  }

  /* WhatsApp forms: build a formatted message and open WhatsApp */
  document.querySelectorAll('form[data-wa-form]').forEach(form => {
    form.addEventListener('submit', e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const f = new FormData(form);
      const title = form.dataset.waTitle || 'Enquiry';
      const lines = [`*${title} — Al Rahal Auto Maintenance*`, ''];
      for (const [k, v] of f.entries()) if (v && k !== 'website') lines.push(`*${k}:* ${v}`);
      lines.push('', `Sent from ${location.href}`);
      const url = `https://wa.me/${WA}?text=${encodeURIComponent(lines.join('\n'))}`;
      window.open(url, '_blank', 'noopener');
      window.reportWhatsAppConversion && window.reportWhatsAppConversion(); window.reportB1WhatsAppConversion && window.reportB1WhatsAppConversion(); window.reportWhatsAppGA4 && window.reportWhatsAppGA4(url);
      form.querySelector('[data-sent]')?.removeAttribute('hidden');
    });
  });

  /* Live opening-hours status (Asia/Dubai). Sat–Thu 08:00–13:00 & 16:00–21:00, Friday closed.
     <html data-closes="22"> (Branch 1 and its brand pages) means open straight through from 08:00 to that hour. */
  const statusEls = document.querySelectorAll('[data-hours-status]');
  if (statusEls.length) {
    const fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Dubai', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false });
    const closes = +document.documentElement.dataset.closes || 0;
    const update = () => {
      const p = Object.fromEntries(fmt.formatToParts(new Date()).map(x => [x.type, x.value]));
      const day = p.weekday, mins = (+p.hour % 24) * 60 + +p.minute;
      let state, text;
      if (day === 'Fri') { state = 'closed'; text = 'Closed today · Opens Saturday 8:00 AM'; }
      else if (mins < 480) { state = 'closed'; text = 'Closed · Opens today 8:00 AM'; }
      else if (closes && mins < closes * 60) { state = 'open'; text = `Open now · Until ${closes - 12}:00 PM`; }
      else if (!closes && mins < 780) { state = 'open'; text = 'Open now · Until 1:00 PM'; }
      else if (!closes && mins < 960) { state = 'break'; text = 'On break · Reopens 4:00 PM'; }
      else if (!closes && mins < 1260) { state = 'open'; text = 'Open now · Until 9:00 PM'; }
      else { state = 'closed'; text = day === 'Thu' ? 'Closed · Opens Saturday 8:00 AM' : 'Closed · Opens tomorrow 8:00 AM'; }
      statusEls.forEach(el => { el.dataset.state = state; el.querySelector('b').textContent = text; });
    };
    update(); setInterval(update, 60000);
  }

  /* Booking dialog (3-step) */
  const dlg = document.getElementById('bookDialog');
  if (dlg) {
    const form = dlg.querySelector('[data-booking]');
    const steps = [...form.querySelectorAll('.bk__step')], dots = [...form.querySelectorAll('[data-step-dot]')];
    const prev = form.querySelector('[data-bk-prev]'), next = form.querySelector('[data-bk-next]'), send = form.querySelector('[data-bk-send]');
    const summary = form.querySelector('[data-summary]'), addr = form.querySelector('[data-address]');
    let cur = 0;
    const dateEl = form.querySelector('[name=Date]');
    const today = new Date(); dateEl.min = today.toISOString().slice(0, 10);
    const show = i => {
      cur = i;
      steps.forEach((s, k) => s.classList.toggle('is-active', k === i));
      dots.forEach((d, k) => { d.classList.toggle('is-active', k === i); d.classList.toggle('is-done', k < i); });
      prev.hidden = i === 0; next.hidden = i === steps.length - 1; send.hidden = i !== steps.length - 1;
      if (i === steps.length - 1) renderSummary();
      steps[i].querySelector('input,select,textarea')?.focus({ preventScroll: true });
      dlg.querySelector('.bk__form').scrollTo({ top: 0 });
    };
    const openDlg = () => { if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', ''); document.body.style.overflow = 'hidden'; };
    dlg.addEventListener('close', () => { document.body.style.overflow = ''; });
    const errBox = form.querySelector('[data-error]');
    const showError = (msg, el) => { errBox.textContent = msg; errBox.hidden = !msg; if (el && msg) el.scrollIntoView({ block: 'center', behavior: 'smooth' }); };
    const validate = i => {
      const missing = []; let first = null;
      steps[i].querySelectorAll('[required]').forEach(el => {
        const bad = !el.value || (el.type === 'tel' && !/^\+?[\d\s-]{8,}$/.test(el.value));
        const f = el.closest('.field'); f?.classList.toggle('is-invalid', bad);
        if (bad) { missing.push(f?.dataset.label || el.name); first ||= el; }
      });
      if (i === 1) {
        if (dateEl.value && new Date(dateEl.value + 'T12:00:00').getDay() === 5) { dateEl.closest('.field').classList.add('is-invalid'); showError('We are closed on Friday — please choose another day.', dateEl); return false; }
        if (!form.querySelector('[name=Time]:checked')) { missing.push('a time slot'); first ||= form.querySelector('.bk__slots'); form.querySelector('[data-hint=time]').classList.add('is-on'); } else form.querySelector('[data-hint=time]').classList.remove('is-on');
      }
      if (missing.length) { showError('Please choose ' + missing.join(', ').replace(/, ([^,]*)$/, ' and $1') + ' to continue.', first); return false; }
      showError(''); return true;
    };
    form.addEventListener('change', () => { if (!errBox.hidden) validate(cur); });
    const buildLines = () => {
      const f = new FormData(form), g = k => f.get(k)?.toString().trim() || '';
      const svcs = g('Service');
      const dt = g('Date') ? new Date(g('Date') + 'T12:00:00').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }) : '';
      const L = ['*New booking request — Al Rahal Auto Maintenance*', ''];
      const br = document.querySelector('[data-page-branch]')?.dataset.pageBranch;
      if (br) L.push(`*Branch:* ${br}`);
      L.push(`*Vehicle:* ${g('Vehicle')} ${g('Year')}`.trim());
      if (g('Plate')) L.push(`*Plate:* ${g('Plate')}`);
      L.push(`*Service:* ${svcs}`);
      if (g('Details')) L.push(`*Details:* ${g('Details')}`);
      L.push(`*Preferred:* ${dt} at ${g('Time')}`);
      L.push(`*Name:* ${g('Name')}`, `*Mobile:* ${g('Phone')}`, `*Drop-off:* ${g('Drop-off')}`);
      if (g('Address')) L.push(`*Address:* ${g('Address')}`);
      if (g('Waiting')) L.push('*Waiting at workshop:* Yes');
      L.push('', `Sent from ${location.href}`);
      return L;
    };
    const renderSummary = () => {
      const rows = buildLines().slice(2, -2).map(l => { const m = l.match(/^\*(.+?):\*\s*(.*)$/); return m ? `<b>${m[1]}</b><span>${m[2].replace(/</g,'&lt;') || '—'}</span>` : ''; }).join('');
      summary.innerHTML = `<div>${rows}</div>`;
    };
    form.addEventListener('input', () => { if (cur === steps.length - 1) renderSummary(); });
    document.querySelectorAll('[data-bk-open]').forEach(b => b.addEventListener('click', e => { e.preventDefault(); if (drawer?.hasAttribute('data-open')) close(); openDlg(); show(0); const v = b.dataset.bkVehicle; if (v) { const sel = form.querySelector('[name=Vehicle]'); if ([...sel.options].some(o => o.value === v)) sel.value = v; } const nt = b.dataset.bkNote; if (nt) { const d = form.querySelector('[name=Details]'); if (d && !d.value) d.value = nt; } }));
    const closeDlg = () => { if (dlg.open && typeof dlg.close === 'function') dlg.close(); else dlg.removeAttribute('open'); document.body.style.overflow = ''; };
    dlg.querySelectorAll('[data-bk-close]').forEach(b => b.addEventListener('click', closeDlg));
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
    next.addEventListener('click', () => { if (validate(cur)) show(cur + 1); });
    prev.addEventListener('click', () => show(cur - 1));
    form.querySelectorAll('[name=Drop-off]').forEach(r => r.addEventListener('change', () => { addr.hidden = !/collect/i.test(r.value) && !/Recovery/.test(r.value) ? true : !r.checked; }));
    form.addEventListener('change', e => { if (e.target.name === 'Drop-off') { const v = form.querySelector('[name=Drop-off]:checked').value; addr.hidden = !(/collect|Recovery/.test(v)); } });
    form.addEventListener('submit', e => {
      e.preventDefault(); if (!validate(2)) return;
      window.open(`https://wa.me/${WA}?text=${encodeURIComponent(buildLines().join('\n'))}`, '_blank', 'noopener');
      window.reportWhatsAppConversion && window.reportWhatsAppConversion(); window.reportB1WhatsAppConversion && window.reportB1WhatsAppConversion(); window.reportWhatsAppGA4 && window.reportWhatsAppGA4(`https://wa.me/${WA}`);
      closeDlg();
    });
    // pre-select service from page context
    const ctx = document.querySelector('[data-page-service]')?.dataset.pageService;
    if (ctx) { const sel = form.querySelector('[name=Service]'); if ([...sel.options].some(o => o.value === ctx)) sel.value = ctx; }
    if (document.querySelector('[data-bk-autoopen]')) setTimeout(() => { openDlg(); show(0); }, 400);
    // Branch 1 does not service Japanese cars: hide that group in the vehicle list on that page only
    if (document.querySelector('[data-page-branch]')) form.querySelector('optgroup[label="Japanese"]')?.remove();
    const ctxV = document.querySelector('[data-page-vehicle]')?.dataset.pageVehicle;
    if (ctxV) { const sel = form.querySelector('[name=Vehicle]'); if ([...sel.options].some(o => o.value === ctxV)) sel.value = ctxV; }
  }

  /* Lazy-load Google reviews widget only when it nears the viewport (saves main-thread blocking on first paint) */
  const lazyReviews = document.querySelector('[data-lazy-reviews]');
  if (lazyReviews && 'IntersectionObserver' in window) {
    const ro = new IntersectionObserver((es, obs) => {
      es.forEach(e => { if (e.isIntersecting) {
        const sc = document.createElement('script'); sc.src = 'https://widgets.sociablekit.com/google-reviews/widget.js'; sc.defer = true; document.body.appendChild(sc);
        obs.disconnect();
      }});
    }, { rootMargin: '400px' });
    ro.observe(lazyReviews);
  } else if (lazyReviews) {
    const sc = document.createElement('script'); sc.src = 'https://widgets.sociablekit.com/google-reviews/widget.js'; sc.defer = true; document.body.appendChild(sc);
  }

  /* Google Ads: Click-to-call conversion (delegated, fires once per tel: click, never WhatsApp/nav, never on load) */
  (() => {
    const sendTo = document.documentElement.dataset.adsCall;
    if (!sendTo || typeof window.gtag !== 'function') return;
    document.addEventListener('click', e => {
      const link = e.target.closest && e.target.closest('a[href^="tel:"]');
      if (!link) return;
      window.gtag('event', 'conversion', { send_to: sendTo, value: 1.0, currency: 'AED' });
      // Do NOT preventDefault or redirect: the tel: link proceeds natively on all devices.
    }, { passive: true, capture: true });
  })();

  /* Google Ads: WhatsApp conversion — reusable helper + delegated link tracking.
     Fires once per genuine WhatsApp action (link click, enquiry form, booking send). Never on load, nav, or tel:. */
  const waSendTo = document.documentElement.dataset.adsWhatsapp;
  window.reportWhatsAppConversion = function () {
    if (!waSendTo || typeof window.gtag !== 'function') return;
    window.gtag('event', 'conversion', { send_to: waSendTo, value: 1.0, currency: 'AED' });
  };
  if (waSendTo) {
    document.addEventListener('click', e => {
      const a = e.target.closest && e.target.closest('a[href]');
      if (!a) return;
      // Skip JS-controlled triggers: these open the booking dialog (or are handled by an explicit
      // reportWhatsAppConversion() call on the real send), so they must NOT count here.
      if (a.matches('[data-bk-open]')) return;
      const href = a.getAttribute('href') || '';
      const h = href.toLowerCase();
      if (h.indexOf("wa.me/") > -1 || h.indexOf("api.whatsapp.com/") > -1 || h.indexOf("web.whatsapp.com/") > -1) {
        window.reportWhatsAppConversion();
        // Do not preventDefault: link opens WhatsApp natively / in new tab as before.
      }
    }, { passive: true, capture: true });
  }

  /* Google Analytics 4 events: whatsapp_click and phone_call_click.
     Separate from the Google Ads conversions above (which are unchanged) and addressed to GA4 only
     via send_to, so they are never sent to the Google Ads tag. One event per genuine action:
     - phone_call_click: any tel: link
     - whatsapp_click: when WhatsApp actually opens (direct WhatsApp links, booking-form send, enquiry-form send);
       buttons that only open the booking form are not counted, same rule as the Ads conversion. */
  (() => {
    const ga4 = document.documentElement.dataset.ga4;
    if (!ga4) return;
    const send = (name, url) => {
      if (typeof window.gtag === 'function') window.gtag('event', name, { link_url: url || '', page_path: location.pathname, send_to: ga4 });
    };
    window.reportWhatsAppGA4 = url => send('whatsapp_click', url);
    document.addEventListener('click', e => {
      const a = e.target.closest && e.target.closest('a[href]');
      if (!a) return;
      const href = (a.getAttribute('href') || '').trim();
      const h = href.toLowerCase();
      if (h.indexOf('tel:') === 0) { send('phone_call_click', href); return; }
      if (a.matches('[data-bk-open]')) return; // opens the booking form, not WhatsApp
      if (h.indexOf('wa.me/') > -1 || h.indexOf('api.whatsapp.com/') > -1 || h.indexOf('web.whatsapp.com/') > -1) window.reportWhatsAppGA4(a.href);
    }, { passive: true, capture: true });
  })();

  /* Branch 1 Google Ads conversions ("B1 – WhatsApp Click", "B1 – Click to Call").
     Labels are only printed on <html> of /branch-1/, and the path is checked again here,
     so this never fires on any other page. Fully separate from the main conversions above:
     a genuine action on /branch-1/ fires the main conversion once AND the B1 conversion once. */
  (() => {
    const root = document.documentElement;
    const b1Wa = root.dataset.adsB1Whatsapp, b1Call = root.dataset.adsB1Call;
    if (!b1Wa && !b1Call) return;
    if (location.pathname.indexOf('/branch-1/') !== 0) return;
    const send = (sendTo, eventName) => {
      if (!sendTo) return;
      (window.dataLayer = window.dataLayer || []).push({ event: eventName });
      if (typeof window.gtag === 'function') window.gtag('event', 'conversion', { send_to: sendTo, value: 1.0, currency: 'AED' });
    };
    // Called by the booking form / enquiry form at the moment WhatsApp actually opens.
    window.reportB1WhatsAppConversion = () => send(b1Wa, 'b1_whatsapp_click');
    // Real links: tel: and direct WhatsApp links (covers the planned sticky Call + WhatsApp bar).
    document.addEventListener('click', e => {
      const a = e.target.closest && e.target.closest('a[href]');
      if (!a) return;
      const href = (a.getAttribute('href') || '').trim().toLowerCase();
      if (href.indexOf('tel:') === 0) { send(b1Call, 'b1_phone_click'); return; }
      if (a.matches('[data-bk-open]')) return; // opens the booking form, not WhatsApp
      if (/^whatsapp:|wa\.me\/|api\.whatsapp\.com\/|web\.whatsapp\.com\//.test(href)) window.reportB1WhatsAppConversion();
    }, { passive: true, capture: true });
  })();

  /* Sticky header shadow */
  const header = document.querySelector('.header');
  const onScroll = () => header?.classList.toggle('is-stuck', scrollY > 10);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
})();
