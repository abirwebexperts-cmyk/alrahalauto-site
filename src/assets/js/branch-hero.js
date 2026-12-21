(() => {
  const photos = document.querySelector('.br-photos');
  const interval = Number(photos.dataset.interval) || 6000;
  const front = photos.querySelector('.br-photos__front');
  const controls = document.querySelector('.br-photo-controls');
  const toggle = controls.querySelector('.br-photo-toggle');
  const selectors = controls.querySelectorAll('[data-photo]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let paused = reduced.matches;
  let visible = true;
  let timer;

  function showFront(show) {
    photos.classList.toggle('is-front', show);
    selectors.forEach(button => {
      button.setAttribute('aria-pressed', (button.dataset.photo === 'front') === show);
    });
  }

  function schedule() {
    clearInterval(timer);
    if (visible && !document.hidden && !paused) {
      timer = setInterval(() => showFront(!photos.classList.contains('is-front')), interval);
    }
  }

  function setPaused(value) {
    paused = value;
    toggle.classList.toggle('is-paused', paused);
    toggle.setAttribute('aria-label', paused ? 'Play photo rotation' : 'Pause photo rotation');
    schedule();
  }

  // Keep the original and its fallback intact if the second photo is unavailable.
  async function start() {
    try {
      await front.decode();
    } catch {
      return;
    }
    front.hidden = false;
    controls.hidden = false;
    toggle.addEventListener('click', () => setPaused(!paused));
    selectors.forEach(button => button.addEventListener('click', () => {
      setPaused(true);
      showFront(button.dataset.photo === 'front');
    }));
    document.addEventListener('visibilitychange', schedule);
    reduced.addEventListener('change', () => {
      if (reduced.matches) setPaused(true);
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        schedule();
      }).observe(photos);
    }
    setPaused(reduced.matches);
  }
  start();
})();
