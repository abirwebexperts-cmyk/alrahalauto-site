// Branch 1 enquiries use normal WhatsApp links. Booking and analytics stay in main.js.
(() => {
  const guide = document.getElementById('service-guide');
  const select = guide.querySelector('select');
  const ask = guide.querySelector('[data-ask]');
  const links = guide.querySelectorAll('[data-issue]');
  const url = new URL(ask.href);
  // Booking buttons across the page name the make once it is chosen here.
  const makeLinks = [...document.querySelectorAll('a[data-wa-make]')].map(a => [a, a.href]);
  const update = () => {
    const make = select.value ? select.selectedOptions[0].textContent : '';
    const start = 'السلام عليكم، استفسار للفرع الأول بالشارقة. ' + (make ? 'سيارتي ' + make + '. ' : '');
    const end = make ? 'الموديل وسنة الصنع ' : 'نوع السيارة والموديل وسنة الصنع ';
    function setMessage(link, text) {
      url.searchParams.set('text', start + text + end);
      link.href = url.href;
    }
    links.forEach(link => setMessage(link, link.dataset.issue + '. '));
    setMessage(ask, '');
    makeLinks.forEach(([link, plain]) => {
      if (make) url.searchParams.set('text', link.dataset.waMake.replace('{make}', make));
      link.href = make ? url.href : plain;
    });
    guide.querySelector('[role="status"]').textContent = 'تم تحديث الرسائل حسب اختيارك ' + make;
  };
  update();
  select.parentElement.hidden = false;
  select.addEventListener('change', update);
  window.addEventListener('pageshow', update);

  // Localise generated interface text only. Leave submitted values and typed text intact.
  const labels = {
    'Open now · Until 10:00 PM':'مفتوح حتى الساعة ١٠ مساءً',
    'Closed · Opens today 8:00 AM':'مغلق حتى الساعة ٨ صباحاً',
    'Closed · Opens tomorrow 8:00 AM':'مغلق حتى الغد الساعة ٨ صباحاً',
    'Closed · Opens Saturday 8:00 AM':'مغلق حتى السبت الساعة ٨ صباحاً',
    'Closed today · Opens Saturday 8:00 AM':'مغلق اليوم حتى السبت الساعة ٨ صباحاً',
    'Pause photo rotation':'إيقاف تبديل الصور','Play photo rotation':'تشغيل تبديل الصور',
    'Branch':'الفرع','Vehicle':'السيارة','Year':'السنة','Plate':'اللوحة','Service':'الخدمة',
    'Details':'التفاصيل','Preferred':'الموعد','Name':'الاسم','Mobile':'الهاتف',
    'Drop-off':'التسليم','Address':'العنوان','Waiting at workshop':'الانتظار'
  };
  const dialog = document.getElementById('bookDialog');
  const error = dialog.querySelector('[data-error]');
  const toggle = document.querySelector('.br-photo-toggle');
  function localizePreview(key, value) {
    const choice = name => dialog.querySelector('[name="' + name + '"]:checked + span')?.textContent;
    const selected = name => dialog.querySelector('select[name="' + name + '"]')?.selectedOptions[0]?.textContent;
    if (key === 'Branch') value.textContent = 'الفرع الأول';
    if (key === 'Vehicle') value.textContent = selected('Vehicle') + ' ' + selected('Year');
    if (key === 'Service') value.textContent = selected('Service');
    if (key === 'Drop-off') value.textContent = choice('Drop-off');
    if (key === 'Waiting at workshop') value.textContent = 'نعم';
    if (key === 'Mobile' || key === 'Plate') value.dir = 'ltr';
    if (key === 'Preferred') {
      const date = new Date(dialog.querySelector('[name="Date"]').value + 'T12:00:00');
      value.textContent = date.toLocaleDateString('ar-AE', {
        weekday:'long', day:'numeric', month:'long', year:'numeric', calendar:'gregory'
      }) + '، ' + choice('Time');
    }
  }
  function translate() {
    document.querySelectorAll('[data-hours-status] b, [data-summary] b').forEach(el => {
      const value = labels[el.textContent];
      if (value && el.closest('[data-summary]')) localizePreview(el.textContent, el.nextElementSibling);
      if (value) el.textContent = value;
    });
    const label = labels[toggle.getAttribute('aria-label')];
    if (label) toggle.setAttribute('aria-label',label);
    if (error.textContent.startsWith('We are closed')) {
      error.textContent = 'الورشة مغلقة يوم الجمعة. اختر يوماً آخر.';
    } else if (error.textContent.startsWith('Please choose')) {
      const fields = ['السيارة','سنة الصنع','الخدمة','التاريخ','الاسم','رقم هاتف صحيح'];
      const missing = [...dialog.querySelectorAll('[required]')].flatMap((el,i) =>
        el.closest('.field').classList.contains('is-invalid') ? [fields[i]] : []);
      if (error.textContent.includes('a time slot')) missing.push('الوقت');
      error.textContent = 'يرجى إكمال البيانات التالية للمتابعة. ' + missing.join('، ');
    }
  }
  const observer = new MutationObserver(translate);
  document.querySelectorAll('[data-hours-status] b, [data-summary], [data-error]').forEach(el =>
    observer.observe(el, {childList:true}));
  observer.observe(toggle, {attributes:true,attributeFilter:['aria-label']});
  translate();
})();
