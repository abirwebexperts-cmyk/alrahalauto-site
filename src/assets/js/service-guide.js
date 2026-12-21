// Update ordinary links. The site script handles bookings and conversion tracking.
(() => {
  const guide = document.getElementById('service-guide');
  if (!guide) return;
  const select = guide.querySelector('select');
  const links = guide.querySelectorAll('.guide__links a');
  const ask = guide.querySelector('[data-ask]');
  const destination = new URL(ask.href);
  const status = guide.querySelector('[role="status"]');

  function update() {
    const option = select.selectedOptions[0];
    const rows = JSON.parse(option.dataset.links);
    const vehicle = select.value ? option.textContent : 'car';
    const intro = 'Hello Al Rahal ' + guide.dataset.workshop + ', I need help with my ' + vehicle + '.';
    function enquiry(text) {
      destination.searchParams.set('text', text);
      return destination.href;
    }
    links.forEach((link, i) => {
      const [title, service] = rows[i];
      link.querySelector('span').textContent = title;
      link.setAttribute('href', service || enquiry(intro + ' ' + title + '. My model and year are '));
    });
    ask.href = enquiry(intro);
    status.textContent = 'Enquiry options updated for ' + option.textContent;
  }

  update();
  select.parentElement.hidden = false;
  select.addEventListener('change', update);
  window.addEventListener('pageshow', update);
})();
