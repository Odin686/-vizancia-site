// Navigation stays visible when scripts are disabled.
const menu = document.getElementById('proMenu');
const nav = document.getElementById('proNav');
menu.hidden = false;
function showMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.textContent = open ? 'Close' : 'Menu';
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
