// Home page: sticky header border on scroll, assistant sample chats (theme picker: theme.js; each language is its own page).
(function () {
  var top = document.querySelector('.top');
  addEventListener('scroll', function () { top.classList.toggle('scrolled', scrollY > 8); }, { passive: true });

  var asks = document.querySelectorAll('.ask .qs button'), chats = document.querySelectorAll('.ask .qa');
  asks.forEach(function (button, i) {
    button.addEventListener('click', function () {
      asks.forEach(function (b, j) { b.setAttribute('aria-pressed', i === j); chats[j].hidden = i !== j; });
      chats[i].scrollIntoView({ block: 'nearest', behavior: 'smooth' }); // on a phone the answer is below the questions
    });
  });
})();
