(function () {

  var SKIP = ['g', 'tabhead', 'lede', 'finds', 'cards', 'fignote', 'tabwrap'];

  function skippable(el) {
    if (!el.classList) return false;
    for (var i = 0; i < SKIP.length; i++) if (el.classList.contains(SKIP[i])) return true;
    return false;
  }

  function isSection(el) {
    return el.classList && el.classList.contains('section');
  }

  function wrap(el) {
    var g = document.createElement('div'); g.className = 'g';
    var rail = document.createElement('div'); rail.className = 'rail';
    var body = document.createElement('div'); body.className = 'body';
    g.appendChild(rail); g.appendChild(body);
    el.parentNode.insertBefore(g, el);
    body.appendChild(el);
    return { g: g, rail: rail, body: body };
  }

  function note(rail, label, text) {
    if (!label && !text) return;
    var h = '<div class="mn">';
    if (label) h += '<b>' + label + '</b>';
    if (text) h += text;
    h += '</div>';
    rail.innerHTML = h;
  }

  function walk(container, c) {
    var kids = Array.prototype.slice.call(container.children);
    kids.forEach(function (el) {
      try {
        if (skippable(el)) return;

        // pandoc nests sections; go through them, don't wrap them
        if (isSection(el)) { walk(el, c); return; }

        var w = wrap(el), label = null, text = null;

        // --- an h2 or h3 carries its sub-number -------------------------
        if (el.tagName === 'H2') {
          c.sub++; c.sub3 = 0;
          note(w.rail, c.sec + '.' + c.sub, null);
          return;
        }
        if (el.tagName === 'H3') return;

        // --- a figure, plus the .fignote that follows it ------------------
        if (el.classList && el.classList.contains('fig')) {
          c.fig++;
          label = 'Figure ' + c.sec + '.' + c.fig;
          var nx = w.g.nextElementSibling;
          if (nx && nx.classList && nx.classList.contains('fignote')) {
            text = nx.textContent.trim();
            nx.parentNode.removeChild(nx);
          }
        }

        // --- every table in the block -------------------------------------
        var tables = (el.tagName === 'TABLE') ? [el]
                   : Array.prototype.slice.call(el.querySelectorAll('table'));
        tables.forEach(function (tbl, i) {
          if (tbl.closest('#calcout')) return;
          if (i === 0) { c.tab++; label = 'Table ' + c.sec + '.' + c.tab; }
          var cap = tbl.querySelector(':scope > caption');
          if (cap) {
            if (i === 0 && !text) text = cap.textContent.trim();
            cap.parentNode.removeChild(cap);
          }
          var host = tbl.parentNode;
          if (host && !(host.classList && (host.classList.contains('scroll') ||
                        host.classList.contains('tablewrap')))) {
            var sc = document.createElement('div'); sc.className = 'scroll';
            host.insertBefore(sc, tbl); sc.appendChild(tbl);
          }
        });

        note(w.rail, label, text);
      } catch (e) { /* leave this block in the normal flow */ }
    });
  }

  function run() {
    var panels = document.querySelectorAll('.tabpanel');
    if (!panels.length) panels = document.querySelectorAll('div.section.level1');
    if (!panels.length) return;
    panels.forEach(function (panel, i) {
      if (panel.dataset.railed) return;
      panel.dataset.railed = '1';
      walk(panel, { sec: i + 1, tab: 0, fig: 0, sub: 0 });
    });
  }

  try {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', function () { setTimeout(run, 0); });
    } else { setTimeout(run, 0); }
  } catch (e) { /* the layout pass is cosmetic; never block the page */ }
})();
