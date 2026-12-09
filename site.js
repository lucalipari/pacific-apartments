const menu = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#navigation');
const compactNavigation = matchMedia('(max-width: 980px)');

function setMenu(open) {
  navigation.hidden = compactNavigation.matches && !open;
  menu.setAttribute('aria-expanded', String(compactNavigation.matches && open));
}

function resetMenu() {
  const restoreFocus = compactNavigation.matches && navigation.contains(document.activeElement);
  setMenu(false);
  if (restoreFocus) menu.focus();
}

menu.hidden = false;
navigation.dataset.collapsible = '';
resetMenu();
compactNavigation.addEventListener('change', resetMenu);
menu.addEventListener('click', () => setMenu(navigation.hidden));
navigation.addEventListener('click', event => {
  const link = event.target.closest('a[href^="#"]');
  if (!link || !compactNavigation.matches) return;
  setMenu(false);
  const target = document.querySelector(link.hash);
  target.setAttribute('tabindex', '-1');
  target.focus({ preventScroll: true });
});
const header = document.querySelector('.site-header');
header.addEventListener('keydown', event => {
  if (event.key === 'Escape' && compactNavigation.matches && !navigation.hidden) {
    setMenu(false);
    menu.focus();
  }
});

const sectionLinks = [...navigation.querySelectorAll('a[href^="#"]')];
const sectionTargets = sectionLinks
  .map(link => document.querySelector(link.hash))
  .sort((first, second) => first.offsetTop - second.offsetTop);
let scrollFrame;

function updateNavigation() {
  const marker = header.getBoundingClientRect().bottom + Math.min(125, innerHeight * .18);
  let current = sectionTargets[0];
  for (const section of sectionTargets) {
    if (section.getBoundingClientRect().top <= marker) current = section;
  }
  for (const link of sectionLinks) {
    if (link.hash === '#' + current.id) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
  header.classList.toggle('scrolled', window.scrollY > 24);
  scrollFrame = undefined;
}

function scheduleNavigationUpdate() {
  if (scrollFrame === undefined) scrollFrame = requestAnimationFrame(updateNavigation);
}

window.addEventListener('scroll', scheduleNavigationUpdate, { passive: true });
window.addEventListener('resize', scheduleNavigationUpdate);
window.addEventListener('load', scheduleNavigationUpdate);
updateNavigation();

const hero = document.querySelector('.hero');
const slides = Array.from(hero.querySelectorAll('.hero-photo'));
const dots = Array.from(hero.querySelectorAll('[data-slide]'));
const play = document.querySelector('#hero-play');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let currentSlide = 0;
let slideTimer;

function showSlide(index) {
  currentSlide = (index + slides.length) % slides.length;
  slides.forEach((slide, position) => {
    const current = position === currentSlide;
    slide.classList.toggle('current', current);
    slide.setAttribute('aria-hidden', String(!current));
    dots[position].setAttribute('aria-pressed', String(current));
  });
}

function setSlideshow(playing) {
  clearInterval(slideTimer);
  slideTimer = undefined;
  play.setAttribute('aria-label', playing ? 'Metti in pausa lo slideshow' : 'Riproduci lo slideshow');
  play.classList.toggle('is-playing', playing);
  if (!playing) return;
  slideTimer = setInterval(() => {
    if (!document.hidden && !hero.matches(':hover, :focus-within')) showSlide(currentSlide + 1);
  }, 6000);
}

hero.querySelector('.hero-controls').hidden = false;
showSlide(0);
setSlideshow(!reducedMotion.matches);
reducedMotion.addEventListener('change', () => setSlideshow(!reducedMotion.matches));
play.addEventListener('click', () => setSlideshow(slideTimer === undefined));
document.querySelector('#hero-prev').addEventListener('click', () => showSlide(currentSlide - 1));
document.querySelector('#hero-next').addEventListener('click', () => showSlide(currentSlide + 1));
dots.forEach((dot, index) => dot.addEventListener('click', () => showSlide(index)));

const hostexStatus = document.querySelector('#hostex-status');
const widgetElement = 'hostex-booking-widget';
const widgetScript = document.createElement('script');
widgetScript.type = 'module';
widgetScript.src = 'https://hostex.io/app/assets/js/hostex-widget.js?version=1796827973275';
hostexStatus.textContent = 'Caricamento delle prenotazioni…';

function showHostexUnavailable() {
  clearTimeout(widgetTimeout);
  hostexStatus.textContent = 'Hostex non è disponibile al momento. Puoi consultare Airbnb o usare il modulo di richiesta.';
}

const widgetTimeout = setTimeout(showHostexUnavailable, 15000);
widgetScript.addEventListener('error', showHostexUnavailable, { once: true });
customElements.whenDefined(widgetElement).then(() => {
  clearTimeout(widgetTimeout);
  hostexStatus.textContent = '';
});
document.head.append(widgetScript);

const request = document.querySelector('#request');
const arrival = document.querySelector('#arrival');
const departure = document.querySelector('#departure');
const fullName = document.querySelector('#name');
const message = document.querySelector('#message');
const requestStatus = document.querySelector('#status');
const submitRequest = request.querySelector('button[type="submit"]');
const today = new Date();
const todayLocal = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);

function validateDates() {
  const validOrder = !arrival.value || !departure.value || departure.value > arrival.value;
  departure.setCustomValidity(validOrder ? '' : 'La data di partenza deve essere successiva alla data di arrivo.');
}

function validateText() {
  fullName.setCustomValidity(fullName.value.trim() ? '' : 'Inserisci nome e cognome.');
  message.setCustomValidity(message.value.trim() ? '' : 'Inserisci un messaggio.');
}

arrival.min = todayLocal;
departure.min = todayLocal;
arrival.addEventListener('input', validateDates);
departure.addEventListener('input', validateDates);
fullName.addEventListener('input', validateText);
message.addEventListener('input', validateText);

request.addEventListener('submit', async event => {
  event.preventDefault();
  if (submitRequest.disabled) return;

  validateDates();
  validateText();
  if (!request.reportValidity()) return;

  submitRequest.disabled = true;
  requestStatus.textContent = 'Invio in corso…';
  try {
    const response = await fetch(request.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(new FormData(request)),
    });
    if (!response.ok) throw new Error('Invio non riuscito');

    request.reset();
    validateDates();
    fullName.setCustomValidity('');
    message.setCustomValidity('');
    requestStatus.textContent = 'Grazie per averci contattato! Abbiamo ricevuto la tua richiesta e ti risponderemo al più presto.';
  } catch {
    requestStatus.textContent = 'Non è stato possibile inviare la richiesta. Riprova tra poco.';
  } finally {
    submitRequest.disabled = false;
  }
});

const lightbox = document.querySelector('#lightbox');
const largePhoto = document.querySelector('#large-photo');
const photoCaption = document.querySelector('#photo-caption');
const photoPosition = document.querySelector('#photo-position');
const gallery = Array.from(document.querySelectorAll('[data-photo]'));
let currentPhoto = 0;

function showPhoto(index) {
  currentPhoto = (index + gallery.length) % gallery.length;
  const photo = gallery[currentPhoto];
  largePhoto.src = photo.href;
  largePhoto.alt = photo.querySelector('img').alt;
  photoCaption.textContent = largePhoto.alt;
  photoPosition.textContent = `${currentPhoto + 1} di ${gallery.length}`;
  if (!lightbox.open) lightbox.showModal();
}

[...gallery, document.querySelector('#all-photos')].forEach((link, index) => {
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    showPhoto(index % gallery.length);
  });
});
document.querySelector('#photo-prev').addEventListener('click', () => showPhoto(currentPhoto - 1));
document.querySelector('#photo-next').addEventListener('click', () => showPhoto(currentPhoto + 1));
document.querySelector('#photo-close').addEventListener('click', () => lightbox.close());
lightbox.addEventListener('keydown', event => {
  if (event.key === 'ArrowLeft') showPhoto(currentPhoto - 1);
  if (event.key === 'ArrowRight') showPhoto(currentPhoto + 1);
});
