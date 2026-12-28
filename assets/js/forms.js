/* Sends the Contact and Health Check forms to /forms/send.php without leaving the page,
   so a visitor never loses their answers if something goes wrong. Without this script the forms still post normally. */
(function () {
  'use strict';
  if (!window.fetch || !window.FormData) return;
  Array.prototype.forEach.call(document.querySelectorAll('form[action="/forms/send.php"]'), function (form) {
    var btn = form.querySelector('button[type="submit"]'), label = btn.textContent, busy = false;
    var err = document.createElement('p');
    err.setAttribute('role', 'alert');
    err.style.cssText = 'margin:0;color:#9B1C1C;font-weight:600';
    btn.parentNode.insertBefore(err, btn);
    function fail(text) {
      busy = false; btn.textContent = label; btn.removeAttribute('aria-disabled'); err.textContent = text;
      if (window.grecaptcha && window.grecaptcha.reset) { try { window.grecaptcha.reset(); } catch (e) { /* not loaded yet */ } }
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      busy = true; err.textContent = ''; btn.textContent = 'Sending…'; btn.setAttribute('aria-disabled', 'true');
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (d) { if (d.ok) location.href = d.redirect; else fail(d.message); })
        .catch(function () { fail('Your message was not sent. Please check your connection and try again, or use the contact details at the bottom of this page.'); });
    });
  });
})();
