// The language switch: by the link (#cs, #sk, #en), else by the browser, else English.
(function () {
  var root = document.documentElement;
  root.classList.remove('no-js');
  var buttons = Array.prototype.slice.call(document.querySelectorAll('.langs button'));
  var sections = Array.prototype.slice.call(document.querySelectorAll('section[lang]'));
  if (!sections.length) return;
  var have = sections.map(function (s) { return s.getAttribute('lang'); });

  function show(lang, fromUser) {
    if (have.indexOf(lang) < 0) lang = have.indexOf('en') >= 0 ? 'en' : have[0];
    sections.forEach(function (s) {
      s.classList.toggle('active', s.getAttribute('lang') === lang);
    });
    buttons.forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.lang === lang));
    });
    root.setAttribute('lang', lang);
    if (fromUser) {
      history.replaceState(null, '', '#' + lang);
      var heading = document.querySelector('section[lang="' + lang + '"] h2, section[lang="' + lang + '"] h1');
      if (heading) {
        heading.setAttribute('tabindex', '-1');
        heading.focus();
      }
    }
  }

  function initial() {
    var hash = location.hash.replace('#', '');
    if (have.indexOf(hash) >= 0) return hash;
    var prefs = navigator.languages || [navigator.language || ''];
    for (var i = 0; i < prefs.length; i++) {
      var base = String(prefs[i]).slice(0, 2).toLowerCase();
      if (have.indexOf(base) >= 0) return base;
    }
    return 'en';
  }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () { show(b.dataset.lang, true); });
  });
  window.addEventListener('hashchange', function () { show(initial(), false); });
  show(initial(), false);
})();
