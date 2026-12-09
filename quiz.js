/* Shared quiz engine. Each page loads quizzes/<doc>.js which defines window.QUIZ_DATA:
   { key: 'brand-manager', sections: { section1: [ {q, o:[...], a:0, why:''} ] }, final: [ ... ] } */
(function () {
  var D = window.QUIZ_DATA; if (!D) return;
  var PASS = 0.8;
  var store = {
    get: function (k) { try { return localStorage.getItem('qz:' + D.key + ':' + k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem('qz:' + D.key + ':' + k, v); } catch (e) {} }
  };
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function need(n) { return Math.ceil(n * PASS - 1e-9); }
  function esc(s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; }

  function build(id, qs, title, intro, onPass) {
    var card = document.createElement('div');
    card.className = 'card quiz-card';
    card.id = 'quiz-' + id;
    function render() {
      var order = shuffle(qs.map(function (_, i) { return i; }));
      var html = '<h2>' + esc(title) + '</h2><p class="quiz-intro">' + intro + ' Pass mark: ' + need(qs.length) + ' of ' + qs.length + ' (80%). You can retake it any time.</p><form class="quiz-form" novalidate>';
      order.forEach(function (qi, n) {
        var q = qs[qi];
        var opts = shuffle(q.o.map(function (t, i) { return { t: t, c: i === q.a }; }));
        html += '<fieldset class="quiz-q" data-qi="' + qi + '"><legend><span class="quiz-n">' + (n + 1 < 10 ? '0' : '') + (n + 1) + '</span>' + esc(q.q) + '</legend>';
        opts.forEach(function (o, k) {
          html += '<label class="quiz-opt" data-c="' + (o.c ? 1 : 0) + '"><input type="radio" name="q' + qi + '" value="' + k + '"><span>' + esc(o.t) + '</span></label>';
        });
        html += '<div class="quiz-why" hidden>' + esc(q.why) + '</div></fieldset>';
      });
      html += '<div class="quiz-actions"><button type="submit" class="quiz-btn">Check answers</button></div><div class="quiz-result" hidden></div></form>';
      card.innerHTML = html;
      var form = card.querySelector('form');
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var fs = form.querySelectorAll('.quiz-q'), score = 0, unanswered = 0;
        fs.forEach(function (f) { if (!f.querySelector('input:checked')) unanswered++; });
        if (unanswered) { var r = form.querySelector('.quiz-result'); r.hidden = false; r.className = 'quiz-result warn'; r.textContent = 'Answer all ' + qs.length + ' questions first (' + unanswered + ' left).'; return; }
        fs.forEach(function (f) {
          var chosen = f.querySelector('input:checked').closest('.quiz-opt');
          var ok = chosen.getAttribute('data-c') === '1';
          if (ok) score++;
          f.querySelectorAll('.quiz-opt').forEach(function (l) {
            l.querySelector('input').disabled = true;
            if (l.getAttribute('data-c') === '1') l.classList.add('right');
          });
          if (!ok) chosen.classList.add('wrong');
          f.classList.add(ok ? 'is-right' : 'is-wrong');
          var w = f.querySelector('.quiz-why'); w.hidden = false; w.textContent = (ok ? 'Correct. ' : 'Not quite. ') + w.textContent;
        });
        var passed = score >= need(qs.length);
        var res = form.querySelector('.quiz-result');
        res.hidden = false; res.className = 'quiz-result ' + (passed ? 'pass' : 'fail');
        res.innerHTML = '<strong>' + score + ' / ' + qs.length + '</strong> ' + (passed ? 'Passed. Nice work.' : 'Not passed yet. Re-read the section and try again.');
        form.querySelector('.quiz-btn').outerHTML = '<button type="button" class="quiz-btn quiz-retry">Retake quiz</button>';
        form.querySelector('.quiz-retry').addEventListener('click', function () { render(); card.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
        if (passed) { store.set(id, '1'); onPass && onPass(); }
        res.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      });
    }
    render();
    return card;
  }

  function mark() {
    var ids = Object.keys(D.sections), done = 0;
    ids.forEach(function (id) {
      var btn = document.querySelector('.section-tab[data-tab="' + id + '"]');
      var ok = store.get(id) === '1';
      if (ok) done++;
      if (btn) btn.classList.toggle('quiz-done', ok);
    });
    var fb = document.querySelector('.section-tab[data-tab="finalquiz"]');
    if (fb) fb.classList.toggle('quiz-done', store.get('final') === '1');
    var p = document.getElementById('quiz-progress');
    if (p) p.textContent = done + ' of ' + ids.length + ' section quizzes passed';
  }

  Object.keys(D.sections).forEach(function (id) {
    var host = document.getElementById(id); if (!host) return;
    var card = build(id, D.sections[id], 'Check your understanding', 'Quick quiz to confirm you read this section.', mark);
    host.appendChild(card);
    var jl = document.getElementById('jump-' + id);
    if (jl) { var a = document.createElement('a'); a.href = '#quiz-' + id; a.textContent = 'Quiz'; jl.appendChild(a); }
  });

  if (D.final && D.final.length) {
    var nav = document.querySelector('nav.side'), main = document.querySelector('main');
    var btn = document.createElement('button');
    btn.className = 'section-tab'; btn.setAttribute('data-tab', 'finalquiz');
    btn.innerHTML = '<span class="tab-num">★</span><span>Final Quiz</span>';
    btn.setAttribute('onclick', "showTab('finalquiz', this)");
    nav.appendChild(btn);
    var pane = document.createElement('div');
    pane.className = 'tab-content'; pane.id = 'finalquiz';
    var head = document.createElement('div');
    head.className = 'card quiz-card quiz-head';
    head.innerHTML = '<h2>Final quiz</h2><p>Covers the whole role summary. Finish every section first.</p><p class="quiz-progress" id="quiz-progress"></p>';
    pane.appendChild(head);
    pane.appendChild(build('final', D.final, 'Final quiz', 'Covers every section of this document.', mark));
    main.appendChild(pane);
  }
  mark();
})();
