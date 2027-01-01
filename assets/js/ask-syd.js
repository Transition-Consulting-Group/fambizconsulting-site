/* Ask Syd chat window. Answers come from /api/ask-syd: syd/ask.php on GoDaddy, netlify/functions/ask-syd.mjs on the preview. */
(function () {
  'use strict';
  // Syd stays hidden everywhere except the Netlify preview until LIVE is true.
  // To try him elsewhere first, open any page with ?syd=test at the end of its address; it lasts until the tab closes.
  // Turn LIVE on only once claude_key is in tcg-config.php on GoDaddy and he has been tested there.
  var LIVE = true, testing = /[?&]syd=test(&|$)/.test(location.search);
  try { if (testing) sessionStorage.setItem('ask-syd-test', '1'); testing = testing || sessionStorage.getItem('ask-syd-test') === '1'; } catch (e) { /* private browsing */ }
  if (!LIVE && !testing && !/--fambizconsulting-site\.netlify\.app$/.test(location.hostname)) return;

  var STARTERS = ['When should we start planning for succession?', 'What’s fair when only some of our children work in the business?', 'What is the Multi-Roles Model?', 'How does TCG work with families?'];
  var WHO = { q: 'Who was Syd?', a: { paras: ['Sydney Karofsky was Paul’s father, David’s grandfather, and Adam’s great-grandfather. He was trained as an architect, then joined the wallpaper business that his mother-in-law, Anne Dulman, had started. In 1947 he launched his own company, Northeastern Wallpaper, which he later transitioned to his son, Paul Karofsky.', 'Paul sold the business in 1988 and founded TCG in 1991. Today, his son David and grandson Adam carry on that work with other families.', 'I share Syd’s name, but I’m an AI, so I don’t speak for him.'], links: [{ label: 'Our Story', path: '/about/' }, { label: 'Our Family', path: '/about/team/' }] } };
  var MAX = 30, KEY = 'ask-syd';
  var log = [], busy = false, run = 0;
  try { log = JSON.parse(sessionStorage.getItem(KEY)) || []; } catch (e) { log = []; }
  if (!Array.isArray(log)) log = [];
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(log)); } catch (e) { /* private browsing */ } }

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'text') n.textContent = attrs[k]; else if (k === 'on') n.addEventListener('click', attrs[k]); else n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { n.appendChild(c); });
    return n;
  }
  function icon(d) {
    var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    s.setAttribute('viewBox', '0 0 20 20'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('class', 'syd__icon'); p.setAttribute('d', d); s.appendChild(p); return s;
  }
  function mark() { return el('img', { src: '/assets/img/tcg-mark-reverse.svg?v=2', alt: '', width: '42', height: '42' }); }

  // The button sits in the header beside "Schedule a conversation" and stays at the top right as the page scrolls;
  // on small screens it floats at the bottom right. The slot holds its place in the header.
  var launch = el('button', { type: 'button', class: 'syd-launch', 'aria-expanded': 'false', 'aria-controls': 'syd', text: 'Ask Syd AI', on: function () { if (panel.hidden) open(); else close(); } });
  var again = el('button', { type: 'button', class: 'syd__again', text: 'Start over', on: function () { run++; busy = false; log = []; save(); draw(); input.focus(); } });
  var body = el('div', { class: 'syd__body', tabindex: '0', role: 'log', 'aria-label': 'Conversation with Syd' });
  var input = el('input', { type: 'text', id: 'syd-q', maxlength: '800', autocomplete: 'off', placeholder: 'Ask Syd a question' });
  var form = el('form', { class: 'syd__form' }, [el('label', { for: 'syd-q', class: 'sr-only', text: 'Your question for Syd' }), input,
    el('button', { type: 'submit', class: 'syd__send', 'aria-label': 'Send question' }, [icon('M10 16V4M5 9l5-5 5 5')])]);
  var note = el('p', { class: 'syd__note', text: 'Syd is AI and can make mistakes. Please don’t share names or confidential details. ' });
  note.appendChild(el('a', { href: '/privacy/', text: 'Privacy' }));
  var panel = el('section', { id: 'syd', class: 'syd', role: 'dialog', 'aria-label': 'Ask Syd - The Family Business AI', hidden: '' }, [
    el('div', { class: 'syd__head' }, [mark(), el('div', { class: 'syd__title' }, [el('h2', { text: 'Ask Syd' }), el('p', { text: 'The Family Business AI' })]), again,
      el('button', { type: 'button', class: 'syd__close', 'aria-label': 'Close chat', on: close }, [icon('M4 4l12 12M16 4L4 16')])]),
    body,
    el('div', { class: 'syd__foot' }, [form, el('button', { type: 'button', class: 'syd__link', text: 'Talk to David or Adam', on: human }), note])]);
  var slot = el('div', { class: 'syd-slot' }, [launch]);
  (document.querySelector('.site-header .wrap') || document.body).appendChild(slot); document.body.appendChild(panel);
  document.documentElement.classList.add('has-syd'); // makes room for the button

  var phone = window.matchMedia('(max-width: 600px)');
  function setInert() {
    var on = phone.matches && !panel.hidden;
    Array.prototype.forEach.call(document.body.children, function (n) { if (n !== panel && n.tagName !== 'SCRIPT') n.inert = on; });
    document.documentElement.classList.toggle('syd-open', on);
  }
  if (phone.addEventListener) phone.addEventListener('change', setInert);
  var small = window.matchMedia('(max-width: 780px)');
  function follow() {
    var r = slot.getBoundingClientRect(), on = !small.matches && r.top < 16;
    if (on && !launch.classList.contains('is-floating')) { slot.style.width = launch.getBoundingClientRect().width + 'px'; slot.style.height = launch.offsetHeight + 'px'; r = slot.getBoundingClientRect(); }
    if (!on) slot.style.width = slot.style.height = '';
    launch.classList.toggle('is-floating', on);
    launch.style.right = on ? document.documentElement.clientWidth - r.right + 'px' : '';
  }
  window.addEventListener('scroll', follow, { passive: true });
  window.addEventListener('resize', function () { launch.classList.remove('is-floating'); slot.style.width = slot.style.height = ''; follow(); });
  follow();
  // Opens just under the header button and lines up with its right edge.
  function place() {
    var b = launch.getBoundingClientRect();
    if (small.matches) b = { bottom: window.innerHeight - 774, right: document.documentElement.clientWidth - 16 };
    panel.style.setProperty('--syd-top', Math.max(16, Math.round(b.bottom + 14)) + 'px');
    panel.style.setProperty('--syd-right', Math.max(16, Math.round(document.documentElement.clientWidth - b.right)) + 'px');
  }
  window.addEventListener('resize', function () { if (!panel.hidden) place(); });
  function open() { place(); panel.hidden = false; launch.setAttribute('aria-expanded', 'true'); setInert(); draw(); (phone.matches ? panel.querySelector('.syd__close') : input).focus(); }
  function close() { panel.hidden = true; launch.setAttribute('aria-expanded', 'false'); setInert(); launch.focus({ preventScroll: true }); }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) close(); });

  function card() {
    function person(name, tel, shown, mail) {
      return el('div', {}, [el('p', { class: 'syd__person', text: name }), el('a', { href: 'tel:' + tel, text: shown }), el('a', { href: 'mailto:' + mail, text: mail })]);
    }
    return el('div', { class: 'syd__card' }, [person('David Karofsky', '+16176997899', '(617) 699-7899', 'David@FamBizConsulting.com'),
      person('Adam Karofsky', '+15083085591', '(508) 308-5591', 'Adam@FamBizConsulting.com'), el('a', { class: 'btn btn--solid', href: '/contact/', text: 'Schedule a conversation' })]);
  }
  function draw() {
    // Redrawing removes a focused button (a suggested question), so keep focus in the conversation.
    if (body.contains(document.activeElement)) body.focus({ preventScroll: true });
    body.textContent = ''; again.hidden = !log.length;
    if (!log.length) {
      body.appendChild(el('p', { class: 'syd__hello', text: 'Hi, I’m Syd. What’s on your family’s mind?' }));
      body.appendChild(el('p', { class: 'syd__intro', text: 'I’m an AI assistant named after Sydney Karofsky, the second generation in the Karofsky family’s five-generation family business history. I can help you search this site, or even think a situation through and suggest ways David and Adam could address it.' }));
      body.appendChild(el('button', { type: 'button', class: 'syd__link', text: WHO.q, on: function () { add(WHO.q, WHO.a); } }));
      body.appendChild(el('div', { class: 'syd__starters' }, STARTERS.map(function (q) {
        return el('button', { type: 'button', on: function () { ask(q); } }, [el('span', { text: q }), icon('M4 10h12M11 5l5 5-5 5')]);
      })));
      body.scrollTop = 0; return;
    }
    var last;
    log.forEach(function (t) {
      last = el('p', { class: 'syd__you' }, [el('span', { class: 'sr-only', text: 'You asked: ' }), document.createTextNode(t.q)]); body.appendChild(last);
      if (!t.a) { body.appendChild(el('p', { class: 'syd__wait', text: 'Syd is thinking it over…' })); return; }
      var out = el('div', { class: 'syd__answer' }, [el('p', { class: 'syd__who', text: 'Syd' })]);
      var list = null; // lines that start with a dash are options, shown as one list
      t.a.paras.forEach(function (p) {
        var item = /^[-•]\s+/.test(p);
        if (!item) { list = null; out.appendChild(el('p', { text: p })); return; }
        if (!list) { list = el('ul', {}); out.appendChild(list); }
        list.appendChild(el('li', { text: p.replace(/^[-•]\s+/, '') }));
      });
      if (t.a.links && t.a.links.length) out.appendChild(el('div', { class: 'syd__more' }, [el('p', { text: 'Read more on our site' })].concat(t.a.links.map(function (l) {
        return el('a', { href: /^\/[a-z0-9\/-]*$/.test(l.path) ? l.path : '/', text: l.label });
      }))));
      if (t.a.contact) out.appendChild(card());
      body.appendChild(out);
    });
    body.scrollTop = last.offsetTop - 16;
  }
  function add(q, a, skip) { if (busy) return; log.push({ q: q, a: a, skip: !!skip }); save(); draw(); }
  function human() { add('I’d like to talk to David or Adam.', { paras: ['Of course. You can reach either of them directly.'], contact: true }, true); }
  function ask(q) {
    if (busy) return;
    var past = log.filter(function (t) { return t.a && !t.skip; });
    if (past.length >= MAX) { add(q, { paras: ['We’ve covered a lot here. David and Adam can take it further, or choose “Start over” to begin a new conversation.'], contact: true }, true); return; }
    var messages = [];
    past.forEach(function (t) { messages.push({ role: 'user', content: t.q }, { role: 'assistant', content: t.a.paras.join('\n\n').slice(0, 3900) }); });
    messages.push({ role: 'user', content: q });
    var turn = { q: q }, id = ++run; busy = true; log.push(turn); draw();
    function done(a, skip) { if (id !== run) return; busy = false; turn.a = a; turn.skip = !!skip; save(); draw(); }
    fetch('/api/ask-syd', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ messages: messages }) })
      .then(function (r) {
        if (r.status === 429) { done({ paras: ['I’m getting a lot of questions right now. Please try again in a minute.'] }, true); return; }
        if (!r.ok) throw new Error(r.status);
        return r.json().then(function (a) { if (!Array.isArray(a.paras)) throw new Error('shape'); done(a); });
      })
      .catch(function () { done({ paras: ['I can’t answer right now, but David and Adam can.'], contact: true }, true); });
  }
  form.addEventListener('submit', function (e) { e.preventDefault(); var q = input.value.trim(); if (!q || busy) return; input.value = ''; ask(q); });
  // A question still waiting when the visitor left the page has no answer to show.
  log = log.filter(function (t) { return t && t.q && t.a && Array.isArray(t.a.paras); });
})();
