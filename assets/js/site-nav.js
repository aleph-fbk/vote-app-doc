// Desktop navigation burger (layouts/_partials/navbar-title.html).
// On screens >= 768px the left sidebar is hidden and slides in over the page
// from the burger; a click outside or Esc closes it. Phones keep Hextra's own
// menu. On pages without a desktop sidebar (home) the panel shows the full
// site navigation.
//
// Links inside the panel: a section (an item with a toggle arrow, e.g.
// a section page) opens its page and the panel stays open
// there, showing that section expanded, as Hextra's fixed sidebar would. A
// plain page closes the panel so it can be read.
(function () {
  var KEEP = 'site-nav-keep-open';
  var btn = document.querySelector('.site-nav-toggle');
  var side = document.querySelector('.hextra-sidebar-container');
  var root = document.documentElement;
  if (!btn || !side) { root.classList.remove('site-nav-burger', 'site-nav-open'); return; }
  // site-nav-burger (and site-nav-open when kept open) are set by an inline
  // script in the head, before the first paint (layouts/partials/custom/head-end.html).
  // Pages where Hextra hides the sidebar on desktop (the home page): the panel
  // shows the full site navigation Hextra builds for phones instead.
  if (side.classList.contains('hx:md:hidden')) root.classList.add('site-nav-full');
  var desk = window.matchMedia('(min-width: 768px)');
  var scrim = document.createElement('div');
  scrim.className = 'site-nav-scrim';
  document.body.appendChild(scrim);

  function isOpen() { return root.classList.contains('site-nav-open'); }
  function set(open, focus) {
    root.classList.toggle('site-nav-open', open);
    btn.setAttribute('aria-expanded', open);
    if (open) {
      var cur = Array.prototype.find.call(side.querySelectorAll('.hextra-sidebar-active-item'),
        function (a) { return a.getBoundingClientRect().height > 0; });
      if (cur) cur.scrollIntoView({ block: 'center' });
      if (focus !== false) (cur || side.querySelector('a')).focus({ preventScroll: true });
    } else if (side.contains(document.activeElement)) btn.focus();
  }
  btn.addEventListener('click', function () { set(!isOpen()); });
  scrim.addEventListener('click', function () { set(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && isOpen()) set(false); });
  desk.addEventListener('change', function () { set(false); });

  side.addEventListener('click', function (e) {
    var a = e.target.closest('a[href]');
    if (!a || !desk.matches) return;
    var section = a.parentElement.querySelector('.hextra-sidebar-collapsible-button');
    if (section) sessionStorage.setItem(KEEP, '1');   // reopen on the next page
    else set(false);
  });

  // Arriving from a section link: the head script already opened the panel
  // without the slide; finish (scroll to the current page) and re-enable it.
  if (isOpen()) {
    set(true, false);
    requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.remove('site-nav-instant'); }); });
  }
  sessionStorage.removeItem(KEEP);
})();
