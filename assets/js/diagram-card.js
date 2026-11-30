// Diagram cards (layouts/_shortcodes/diagram-card.html).
//
// Zoom mode (default): clicking a step draws that step's detail, tiny, inside
// its box, then flies the SVG's viewBox (its "camera") into the box until the
// detail fills the card. It is one continuous move: the box's label fades as
// the detail inside it becomes readable, and the zoomed diagram *is* the detail
// view (no swap). Back, or Esc, flies out again. A link inside a detail (GKR →
// LigeroProve) pans the camera across to the other box.
// Drawer mode (fallback for narrow cards and prefers-reduced-motion): the
// detail opens below the diagram.
// Deep link: #<card>-<step>, e.g. #example-commit, opens that step.
(function () {
  var MS = 900, PAN_MS = 750;
  var NS = 'http://www.w3.org/2000/svg';
  var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  var ramp = function (t, a, b) { t = Math.min(1, Math.max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t); };

  function reduced() { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; }

  function init(card) {
    var stage = card.querySelector('.dcard-stage');
    var drawer = card.querySelector('.dcard-drawer');
    var title = card.querySelector('.dcard-title');
    var current = null;   // open step id
    var mode = null;      // 'zoom' | 'drawer' while a step is open
    var z = null;         // zoom state: {panel, svg, vb0, mw0, frames: {id: {step, inner, vb}}}
    var busy = false;

    // Zoom chrome: a back button in the head, a crumb after the title, a caption under the diagram.
    var back = document.createElement('button');
    back.type = 'button'; back.className = 'dcard-back'; back.hidden = true;
    card.querySelector('.dcard-head').appendChild(back);
    var crumb = document.createElement('span');
    crumb.className = 'dcard-crumb';
    title.appendChild(crumb);
    var zcap = document.createElement('div');
    zcap.className = 'dcard-zcap';
    zcap.innerHTML = '<div><p></p></div>';
    stage.after(zcap);

    function canZoom() { return !reduced() && stage.clientWidth >= 600 && 'animate' in Element.prototype; }
    function activePanel() { return stage.querySelector(':scope > [data-view-panel]:not([hidden])'); }
    function viewLabel() { var b = card.querySelector('[data-view][aria-pressed="true"]'); return b ? (b.dataset.label || b.textContent) : 'diagram'; }
    function detailOf(id) { return drawer.querySelector('[data-detail="' + id + '"]'); }

    function mark(id) {
      card.querySelectorAll('.dcard-stage > [data-view-panel] [data-step]:not(.link)').forEach(function (s) {
        s.classList.toggle('on', s.dataset.step === id && mode === 'drawer');
        s.setAttribute('aria-expanded', s.dataset.step === id);
      });
      card.classList.toggle('expanded', !!id);
    }
    function pick(id) {
      card.querySelectorAll('[data-detail]').forEach(function (d) { d.hidden = d.dataset.detail !== id; });
    }

    // ---- camera ----
    function vbOf(svg) { var b = svg.viewBox.baseVal; return [b.x, b.y, b.width, b.height]; }
    function setVb(svg, v) { svg.setAttribute('viewBox', v.map(function (n) { return +n.toFixed(3); }).join(' ')); }
    function lerp(a, b, t) { return a + (b - a) * t; }
    // Width interpolates geometrically (a zoom feels uniform that way); the
    // centre follows the width's progress so the target stays put on screen.
    function between(a, b, e) {
      var w = a[2] * Math.pow(b[2] / a[2], e);
      var u = a[2] === b[2] ? e : (a[2] - w) / (a[2] - b[2]);
      var ar = lerp(a[2] / a[3], b[2] / b[3], e), h = w / ar;
      var cx = lerp(a[0] + a[2] / 2, b[0] + b[2] / 2, u), cy = lerp(a[1] + a[3] / 2, b[1] + b[3] / 2, u);
      return [cx - w / 2, cy - h / 2, w, h];
    }

    // Put a copy of step id's detail drawing inside its box. Returns the frame
    // (in the diagram's coordinates) that shows exactly that drawing.
    function frameFor(id, stepEl) {
      if (z.frames[id]) return z.frames[id];
      var src = detailOf(id).querySelector('svg.dsvg');
      var dvb = vbOf(src), ar = dvb[2] / dvb[3];
      var box = (stepEl.querySelector('.sh') || stepEl).getBBox(), m = 5;
      var w = Math.min(box.width - 2 * m, (box.height - 2 * m) * ar), h = w / ar;
      var inner = document.createElementNS(NS, 'svg');
      inner.setAttribute('viewBox', dvb.join(' '));
      inner.setAttribute('x', box.x + (box.width - w) / 2);
      inner.setAttribute('y', box.y + (box.height - h) / 2);
      inner.setAttribute('width', w); inner.setAttribute('height', h);
      inner.setAttribute('class', 'dcard-inner');
      inner.style.opacity = 0;
      Array.prototype.forEach.call(src.childNodes, function (n) { inner.appendChild(n.cloneNode(true)); });
      z.svg.appendChild(inner);
      var x = +inner.getAttribute('x'), y = +inner.getAttribute('y');
      return (z.frames[id] = { step: stepEl, inner: inner, vb: [x, y, w, h] });
    }

    // How far into a frame we are, 0 (whole diagram) .. 1 (the detail fills the card).
    function depth(f, vb) { return Math.log(z.vb0[2] / vb[2]) / Math.log(z.vb0[2] / f.vb[2]); }
    // Paint one camera position: label fades out, detail fades in, by depth.
    function paint(vb) {
      setVb(z.svg, vb);
      Object.keys(z.frames).forEach(function (id) {
        var f = z.frames[id], d = depth(f, vb);
        // only the frame the camera is over gets revealed
        var over = vb[0] + vb[2] / 2 > f.vb[0] - f.vb[2] && vb[0] + vb[2] / 2 < f.vb[0] + 2 * f.vb[2];
        var show = over ? ramp(d, .25, .7) : 0;
        f.inner.style.opacity = show;
        f.step.style.setProperty('--dz-label', 1 - ramp(d, .1, .45));
      });
      var dc = Math.min(1, Math.max(0, depth(z.frames[current], vb)));
      z.svg.style.maxWidth = lerp(z.mw0, 900, dc) + 'px';
      // the grey lanes fade out too, so a zoomed detail sits on the plain card
      z.svg.style.setProperty('--dz-lane', 1 - ramp(dc, .3, .8));
    }
    function fly(from, to, ms) {
      return new Promise(function (done) {
        var t0 = performance.now();
        (function frame(now) {
          var t = Math.min(1, (now - t0) / ms);
          paint(between(from, to, ease(t)));
          if (t < 1) requestAnimationFrame(frame); else done();
        })(t0);
      });
    }

    function chrome(on, id) {
      card.classList.toggle('zoomed', on);
      back.hidden = !on;
      if (on) {
        back.textContent = '← Back to ' + viewLabel().toLowerCase();
        crumb.textContent = ' › ' + detailOf(id).querySelector('.dcard-detail-title').textContent;
        zcap.querySelector('p').textContent = detailOf(id).querySelector('.dcard-caption').textContent;
      }
      zcap.classList.toggle('open', on);
    }

    function startZoom(stepEl) {
      var panel = activePanel(), svg = panel.querySelector('svg.dsvg');
      z = { panel: panel, svg: svg, vb0: vbOf(svg), mw0: svg.getBoundingClientRect().width, frames: {} };
      card.classList.add('zmode');
      svg.style.minWidth = '0';
    }

    function zoomIn(id, stepEl) {
      busy = true; mode = 'zoom'; current = id;
      startZoom(stepEl);
      mark(id);
      var f = frameFor(id, stepEl);
      card.classList.add('flying');
      chrome(true, id);
      fly(z.vb0, f.vb, MS).then(function () {
        card.classList.remove('flying'); busy = false;
        back.focus({ preventScroll: true });
      });
    }

    function zoomOut() {
      busy = true;
      var f = z.frames[current];
      card.classList.add('flying');
      chrome(false);
      fly(vbOf(z.svg), z.vb0, MS).then(function () {
        var step = f.step;
        reset(); busy = false;
        step.focus({ preventScroll: true });
      });
    }

    function panTo(id) {
      // From one zoomed detail to another (a link inside a detail): pull back
      // far enough to see both boxes, then into the new one.
      var stepEl = z.panel.querySelector('[data-step="' + id + '"]:not(.link)');
      if (!stepEl) return;
      busy = true;
      var a = vbOf(z.svg), f = frameFor(id, stepEl), prev = current;
      current = id; mark(id); chrome(true, id);
      var x0 = Math.min(a[0], f.vb[0]), x1 = Math.max(a[0] + a[2], f.vb[0] + f.vb[2]);
      var w = Math.min(z.vb0[2], (x1 - x0) * 1.15), h = w * z.vb0[3] / z.vb0[2];
      var mid = [(x0 + x1) / 2 - w / 2, z.vb0[1] + z.vb0[3] / 2 - h / 2, w, h];
      card.classList.add('flying');
      fly(a, mid, PAN_MS / 2).then(function () { return fly(mid, f.vb, PAN_MS / 2); }).then(function () {
        z.frames[prev].inner.style.opacity = 0;
        card.classList.remove('flying'); busy = false;
      });
    }

    // Back to the plain diagram, no animation.
    function reset() {
      if (z) {
        Object.keys(z.frames).forEach(function (id) { z.frames[id].inner.remove(); z.frames[id].step.style.removeProperty('--dz-label'); });
        setVb(z.svg, z.vb0);
        z.svg.style.maxWidth = ''; z.svg.style.minWidth = ''; z.svg.style.removeProperty('--dz-lane');
      }
      card.classList.remove('zmode', 'flying');
      chrome(false);
      drawer.classList.remove('open');
      current = null; mode = null; z = null;
      mark(null); pick(null);
    }

    // ---- drawer fallback ----
    function drawerShow(id) {
      if (id === current) id = null;
      current = id; mode = id ? 'drawer' : null;
      mark(id);
      if (id) { pick(id); drawer.classList.add('open'); }
      else drawer.classList.remove('open'); // keep the detail visible while it folds away
    }

    function open(id, stepEl) {
      if (busy) return;
      if (mode === 'zoom') return id === current ? zoomOut() : panTo(id);
      if (mode === 'drawer') return drawerShow(id);
      if (stepEl && !stepEl.classList.contains('link') && canZoom()) return zoomIn(id, stepEl);
      drawerShow(id);
    }
    function close() {
      if (busy) return;
      if (mode === 'zoom') zoomOut(); else if (mode === 'drawer') drawerShow(null);
    }

    function view(id) {
      var keep = mode === 'drawer' ? current : null;
      if (mode === 'zoom') reset();
      card.querySelectorAll('[data-view-panel]').forEach(function (p) { p.hidden = p.dataset.viewPanel !== id; });
      card.querySelectorAll('[data-view]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.view === id); });
      if (keep) { current = null; drawerShow(keep); }
    }

    card.addEventListener('click', function (e) {
      if (e.target.closest('.dcard-back, .dcard-close')) return close();
      var s = e.target.closest('[data-step]');
      if (s) return open(s.dataset.step, s);
      var v = e.target.closest('[data-view]');
      // in a stepper, clicking the active step again goes back to the first view ("All")
      if (v) return view(v.matches('.st-step[aria-pressed="true"]') ? card.querySelector('[data-view]').dataset.view : v.dataset.view);
    });
    card.addEventListener('keydown', function (e) {
      var s = e.target.closest('[data-step]');
      if (s && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); open(s.dataset.step, s); }
      if (e.key === 'Escape' && current) close();
    });

    function fromHash() {
      var h = decodeURIComponent(location.hash.slice(1)), pre = card.dataset.dcard + '-';
      if (h.indexOf(pre) !== 0) return;
      var id = h.slice(pre.length);
      if (!detailOf(id)) return;
      reset();
      var panel = activePanel(), stepEl = panel && panel.querySelector('[data-step="' + id + '"]:not(.link)');
      if (stepEl && canZoom()) {
        // Arrive already zoomed in.
        mode = 'zoom'; current = id;
        startZoom(stepEl); mark(id);
        paint(frameFor(id, stepEl).vb);
        chrome(true, id);
      } else drawerShow(id);
      card.scrollIntoView({ block: 'start' });
    }
    fromHash();
    window.addEventListener('hashchange', fromHash);
  }
  document.querySelectorAll('[data-dcard]').forEach(init);
})();
