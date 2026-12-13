// Shared mobile navigation for the Learning Hub and Mission pages.
(function () {
  'use strict';
  const toggle = document.getElementById('menuToggle');
  const links = document.getElementById('navLinks');
  function setOpen(open) {
    toggle.classList.toggle('active', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    document.body.classList.toggle('menu-open', open);
  }
  toggle.addEventListener('click', () => setOpen(toggle.getAttribute('aria-expanded') !== 'true'));
  links.addEventListener('click', () => setOpen(false));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      setOpen(false);
      toggle.focus();
    }
  });
  document.addEventListener('focusin', event => {
    if (!document.getElementById('navbar').contains(event.target)) setOpen(false);
  });
}());
