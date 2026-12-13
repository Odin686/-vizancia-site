// Worksheet fields are local to this document. The print copy is temporary.
(function () {
  'use strict';
  const sheet = document.querySelector('.worksheet');
  const fields = sheet.querySelectorAll('textarea');
  const clear = sheet.querySelector('[data-clear]');
  const status = sheet.querySelector('[role="status"]');
  clear.hidden = false;
  clear.addEventListener('click', () => {
    if (!window.confirm('Clear all answers on this page? This cannot be undone.')) return;
    fields.forEach(field => { field.value = ''; });
    status.textContent = 'Answers cleared from this page.';
  });
  sheet.addEventListener('input', () => { status.textContent = ''; });
  // A native textarea may print only its visible lines.
  window.addEventListener('beforeprint', () => {
    fields.forEach(field => {
      if (field.nextElementSibling?.classList.contains('print-answer')) return;
      const answer = document.createElement('div');
      answer.className = 'print-answer';
      answer.textContent = field.value;
      field.after(answer);
    });
  });
  window.addEventListener('afterprint', () => {
    sheet.querySelectorAll('.print-answer').forEach(answer => answer.remove());
  });
}());
