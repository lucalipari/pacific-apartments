const menu = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#navigation');
const compactNavigation = matchMedia('(max-width: 790px)');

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
document.querySelector('.site-header').addEventListener('keydown', event => {
  if (event.key === 'Escape' && compactNavigation.matches && !navigation.hidden) {
    setMenu(false);
    menu.focus();
  }
});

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

const calendar = document.querySelector('#calendar');
const month = document.querySelector('#month');
const today = new Date();
const visibleMonth = new Date(today.getFullYear(), today.getMonth(), 1);
const monthFormat = new Intl.DateTimeFormat('it-IT', { month: 'long', year: 'numeric' });
const shortWeekdays = ['Lun', 'Mar', 'Mer', 'Gio', 'Ven', 'Sab', 'Dom'];

function drawCalendar() {
  const year = visibleMonth.getFullYear();
  const monthIndex = visibleMonth.getMonth();
  const offset = (visibleMonth.getDay() + 6) % 7;
  const dayCount = new Date(year, monthIndex + 1, 0).getDate();
  const contents = document.createDocumentFragment();

  month.textContent = monthFormat.format(visibleMonth);
  for (const weekday of shortWeekdays) {
    const label = document.createElement('span');
    label.className = 'weekday';
    label.textContent = weekday;
    contents.append(label);
  }
  for (let blank = 0; blank < offset; blank++) {
    contents.append(document.createElement('span'));
  }
  for (let day = 1; day <= dayCount; day++) {
    const cell = document.createElement('span');
    cell.className = 'day';
    cell.textContent = day;
    if (day === today.getDate() && monthIndex === today.getMonth() && year === today.getFullYear()) {
      cell.classList.add('today');
      cell.setAttribute('aria-current', 'date');
    }
    contents.append(cell);
  }
  calendar.replaceChildren(contents);
}

function changeMonth(offset) {
  visibleMonth.setMonth(visibleMonth.getMonth() + offset);
  drawCalendar();
}

document.querySelector('#prev').addEventListener('click', () => changeMonth(-1));
document.querySelector('#next').addEventListener('click', () => changeMonth(1));
drawCalendar();

const request = document.querySelector('#request');
const arrival = document.querySelector('#arrival');
const departure = document.querySelector('#departure');
const status = document.querySelector('#status');
const todayLocal = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);

arrival.min = todayLocal;
departure.min = todayLocal;
arrival.addEventListener('change', () => {
  departure.min = arrival.value || todayLocal;
});
request.addEventListener('submit', event => {
  event.preventDefault();
  if (departure.value <= arrival.value) {
    status.textContent = 'La partenza deve essere successiva all’arrivo.';
    departure.focus();
    return;
  }
  const lines = [
    ['Nome', '#name'], ['Email', '#email'], ['Arrivo', '#arrival'],
    ['Partenza', '#departure'], ['Ospiti', '#guests'], ['Messaggio', '#message'],
  ];
  const body = lines.map(([label, selector]) => label + ': ' + request.querySelector(selector).value).join('\n');
  status.textContent = 'Si aprirà il programma email. Inserisci il destinatario prima di inviare.';
  location.href = 'mailto:?subject=' + encodeURIComponent('Richiesta Pacific Apartments') + '&body=' + encodeURIComponent(body);
});

const lightbox = document.querySelector('#lightbox');
const largePhoto = document.querySelector('#large-photo');
const gallery = Array.from(document.querySelectorAll('[data-photo]'));
let currentPhoto = 0;

function showPhoto(index) {
  currentPhoto = (index + gallery.length) % gallery.length;
  const photo = gallery[currentPhoto];
  largePhoto.src = photo.href;
  largePhoto.alt = photo.querySelector('img').alt;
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
