(function () {
  // Section tabs: turn "Section 3: Title" into a big numeral + title
  document.querySelectorAll('.section-tab').forEach(function (b) {
    var m = b.textContent.trim().match(/^Section\s+(\d+)\s*:\s*(.*)$/);
    if (!m) return;
    var n = m[1].length < 2 ? '0' + m[1] : m[1];
    b.innerHTML = '<span class="tab-num">' + n + '</span><span>' + m[2] + '</span>';
  });
  // Scroll reveal
  var els = document.querySelectorAll('.role-card, .section-heading, .stage, .collab-item, .phase-block, .framework-banner a');
  if (!('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { threshold: 0.08 });
  els.forEach(function (el, i) {
    el.classList.add('reveal');
    el.style.transitionDelay = Math.min(i % 4, 3) * 70 + 'ms';
    io.observe(el);
  });
})();
