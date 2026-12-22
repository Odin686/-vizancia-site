// Navigation stays visible when scripts are disabled.
const menu = document.getElementById('proMenu');
const nav = document.getElementById('proNav');
document.documentElement.classList.add('js');
function showMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  nav.classList.toggle('open', open);
}
menu.addEventListener('click', () => showMenu(menu.getAttribute('aria-expanded') !== 'true'));
nav.addEventListener('click', () => showMenu(false));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    showMenu(false);
    menu.focus();
  }
});

function openHash() {
  const panel = document.getElementById(location.hash.slice(1));
  if (panel instanceof HTMLDetailsElement) panel.open = true;
}
window.addEventListener('hashchange', openHash);
openHash();

// Every preview opens the corresponding full-size page of the same printable packet.
const preview = document.querySelector('.preview');
const book = preview.querySelector('a');
const caption = preview.querySelector('figcaption span');
const pages = [
  [1, 'Packet cover', 'cover.png?v=3'],
  [6, 'First lesson', 'lesson.png?v=3'],
  [19, 'Garden records', 'records.png?v=3'],
  [27, 'Student writing sheet', 'writing.png?v=3']
];
let current = 0;
function showPreview(index) {
  current = (index + pages.length) % pages.length;
  const [page, title, file] = pages[current];
  book.hash = 'page=' + page;
  book.querySelector('img').src = '/assets/fieldwork/' + file;
  book.querySelector('img').alt = 'View ' + title.toLowerCase() + ' on page ' + page + ' (PDF)';
  caption.textContent = title + '  ·  ' + (current + 1) + ' of ' + pages.length;
}
preview.querySelectorAll('button').forEach((button, index) => {
  button.hidden = false;
  button.addEventListener('click', () => showPreview(current + (index ? 1 : -1)));
});
showPreview(0);
