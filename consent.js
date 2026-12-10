(() => {
  const key = 'pacific-cookie-preferences';
  const version = 1;
  const off = { hostex: false, maps: false };
  const banner = document.querySelector('#cookie-banner');
  const dialog = document.querySelector('#cookie-dialog');
  const form = document.querySelector('#cookie-options');
  const hostexMount = document.querySelector('#hostex-mount');
  const mapsMount = document.querySelector('#maps-mount');
  let active = off;

  function readChoice() {
    try {
      const choice = JSON.parse(localStorage.getItem(key));
      return choice?.version === version &&
        typeof choice.hostex === 'boolean' && typeof choice.maps === 'boolean' ? choice : null;
    } catch {
      return null;
    }
  }

  function loadHostex() {
    if (!hostexMount) return;
    const messages = JSON.parse(document.querySelector('#site-messages').textContent);
    const status = document.querySelector('#hostex-status');
    const script = document.createElement('script');
    const unavailable = () => {
      clearTimeout(timeout);
      status.textContent = messages.bookingUnavailable;
    };
    status.textContent = messages.bookingLoading;
    const timeout = setTimeout(unavailable, 15000);
    script.type = 'module';
    script.src = 'https://hostex.io/app/assets/js/hostex-widget.js?version=1796827973275';
    script.addEventListener('error', unavailable, { once: true });
    hostexMount.append(document.querySelector('#hostex-template').content.cloneNode(true));
    customElements.whenDefined('hostex-booking-widget').then(() => {
      clearTimeout(timeout);
      status.textContent = '';
    });
    document.head.append(script);
  }

  function render(choice) {
    banner.hidden = Boolean(choice);
    const next = choice || off;
    const previous = active;
    active = next;
    if (previous.hostex && !next.hostex && hostexMount) {
      // Reload to stop the vendor script and remove any widget it may have mounted.
      location.reload();
      return;
    }
    for (const placeholder of document.querySelectorAll('[data-service-placeholder]')) {
      placeholder.hidden = next[placeholder.dataset.servicePlaceholder];
    }
    if (next.hostex && !previous.hostex) loadHostex();
    if (next.maps && !previous.maps && mapsMount) {
      mapsMount.append(document.querySelector('#maps-template').content.cloneNode(true));
    } else if (!next.maps && previous.maps && mapsMount) {
      mapsMount.replaceChildren();
    }
  }

  function save(choice) {
    try {
      localStorage.setItem(key, JSON.stringify({ ...choice, version }));
    } catch {
      // Keep the choice for this page when browser storage is disabled.
    }
    dialog.close();
    render(choice);
  }

  for (const button of document.querySelectorAll('[data-cookie-preferences]')) {
    if (!button.hasAttribute('data-service-placeholder')) button.hidden = false;
    button.addEventListener('click', () => {
      form.elements.hostex.checked = active.hostex;
      form.elements.maps.checked = active.maps;
      dialog.showModal();
    });
  }
  for (const button of document.querySelectorAll('[data-cookie-accept]')) {
    button.addEventListener('click', () => save({ hostex: true, maps: true }));
  }
  for (const button of document.querySelectorAll('[data-cookie-reject]')) {
    button.addEventListener('click', () => save(off));
  }
  dialog.querySelector('[data-cookie-cancel]').addEventListener('click', () => dialog.close());
  form.addEventListener('submit', event => {
    event.preventDefault();
    save({ hostex: form.elements.hostex.checked, maps: form.elements.maps.checked });
  });
  const restoreChoice = () => render(readChoice());
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) restoreChoice();
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) restoreChoice();
  });
  restoreChoice();
})();
