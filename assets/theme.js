// Theme picker shared by every page: system | light | dark, kept in localStorage. The <head> snippet sets it before paint.
(function () {
  var d = document.documentElement;
  var btns = document.querySelectorAll('[data-theme-set]');
  function set(v) {
    d.dataset.theme = v;
    btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.themeSet === v)); });
  }
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      set(b.dataset.themeSet);
      try { localStorage.setItem('theme', b.dataset.themeSet); } catch (e) {}
    });
  });
  set(d.dataset.theme || 'system');
})();
