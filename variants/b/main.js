(function () {
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('main-nav');

  function links() {
    return Array.prototype.filter.call(nav.querySelectorAll('a, button'), function (el) {
      return el.offsetParent !== null;
    });
  }
  function setOpen(open) {
    nav.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) { var l = links(); if (l.length) l[0].focus(); }
  }

  if (toggle && nav) {
    toggle.addEventListener('click', function () { setOpen(!nav.classList.contains('open')); });
    document.addEventListener('keydown', function (e) {
      if (!nav.classList.contains('open')) return;
      if (e.key === 'Escape') { setOpen(false); toggle.focus(); return; }
      if (e.key !== 'Tab') return;
      // Keep keyboard focus inside the open menu (the Menu button plus its links)
      var l = links(); if (!l.length) return;
      var first = toggle, last = l[l.length - 1];
      if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    });
  }

  // Menu groups: each has a button that opens and closes it. On phones the
  // current section starts open; on desktop groups are dropdowns.
  var mobile = window.matchMedia('(max-width: 1023px)');
  var toggles = document.querySelectorAll('.sub-toggle');
  function setGroup(btn, open) {
    btn.parentNode.classList.toggle('open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  toggles.forEach(function (btn) {
    if (mobile.matches && btn.parentNode.classList.contains('active')) setGroup(btn, true);
    btn.addEventListener('click', function () {
      var open = !btn.parentNode.classList.contains('open');
      if (!mobile.matches) toggles.forEach(function (b) { if (b !== btn) setGroup(b, false); });
      setGroup(btn, open);
    });
  });
  document.addEventListener('click', function (e) {
    if (mobile.matches || e.target.closest('.main-nav')) return;
    toggles.forEach(function (b) { setGroup(b, false); });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || mobile.matches) return;
    toggles.forEach(function (b) {
      if (b.parentNode.classList.contains('open')) { setGroup(b, false); if (b.parentNode.contains(document.activeElement)) b.focus(); }
    });
  });

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
