// Update ordinary links. The site script handles bookings and conversion tracking.
(() => {
  const guide = document.getElementById('service-guide');
  if (!guide) return;
  const select = guide.querySelector('select');
  const links = guide.querySelectorAll('.guide__links a');
  const ask = guide.querySelector('[data-ask]');
  const destination = new URL(ask.href);
  const status = guide.querySelector('[role="status"]');
  // Branch 1 only: WhatsApp buttons across the page name the make once it is chosen here.
  const branch = guide.dataset.workshop === 'Branch 1';
  const makeLinks = [...document.querySelectorAll('a[data-wa-make]')].map(a => [a, a.href]);

  function update() {
    const option = select.selectedOptions[0];
    const rows = JSON.parse(option.dataset.links);
    const vehicle = select.value ? option.textContent : 'car';
    const intro = 'Hello Al Rahal ' + guide.dataset.workshop + ', I need help with my ' + vehicle + '.';
    function enquiry(text) {
      destination.searchParams.set('text', text);
      return destination.href;
    }
    const ending = branch && !select.value ? ' My car is: ' : ' My model and year are ';
    links.forEach((link, i) => {
      const [title, service] = rows[i];
      link.querySelector('span').textContent = title;
      link.setAttribute('href', service || enquiry(intro + ' ' + title + '.' + ending));
    });
    ask.href = enquiry(branch ? intro + ending : intro);
    makeLinks.forEach(([a, plain]) => {
      a.href = select.value ? enquiry(a.dataset.waMake.replace('{make}', vehicle)) : plain;
    });
    status.textContent = 'Enquiry options updated for ' + option.textContent;
  }

  update();
  select.parentElement.hidden = false;
  select.addEventListener('change', update);
  window.addEventListener('pageshow', update);
})();
