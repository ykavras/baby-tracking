// Home page: sticky header border on scroll (theme picker: theme.js; each language is its own page).
(function () {
  var top = document.querySelector('.top');
  addEventListener('scroll', function () { top.classList.toggle('scrolled', scrollY > 8); }, { passive: true });
})();
