// Home page: TR/EN copy (theme picker: theme.js). Turkish lives in the HTML; English here.
(function () {
  var d = document.documentElement;
  var EN = {
    'nav.features': 'Features', 'nav.premium': 'Premium', 'nav.download': 'Download',
    'theme.label': 'Theme', 'theme.system': 'System', 'theme.light': 'Light', 'theme.dark': 'Dark',
    'hero.eyebrow': 'The baby tracker for new parents',
    'hero.title': 'Everything for your baby, <mark>in one app.</mark>',
    'hero.lead': 'Log feeds, sleep, diapers and growth with one tap. See the next nap before it happens, start solids with confidence and follow your baby month by month.',
    'store.ios': 'Download on the', 'store.play': 'Get it on',
    'facts.free': 'Free to download', 'facts.langs': '9 languages', 'facts.sync': 'Syncs across devices',
    'feat.kicker': 'Features', 'feat.title': 'One hand, even at 3\u00a0a.m.',
    'feat.sub': 'Everything you need from day one to the first birthday: simple, fast and easy to read at night.',
    'f1.t': 'Solids guide', 'f1.d': '240+ foods, 9 allergens tracked and age-appropriate recipes. See tried foods and reactions in one place.',
    'f2.t': 'Sleep plan', 'f2.d': 'Nap and bedtime times recalculated every day from your baby’s own logs.',
    'f3.t': 'Soothing sounds', 'f3.d': 'Shush, womb, white and brown noise, rain, ocean: 8 calming sounds that work offline.',
    'f4.t': 'One-tap tracking', 'f4.d': 'Left and right feeding timer, bottle, diapers, sleep, weight and height. A reminder that predicts the next feed.',
    'f5.t': 'Development Book', 'f5.d': '4 chapters and a short video for every month of the first year. Month 1 text is free.',
    'f6.t': 'Family sharing', 'f6.d': 'Invite your partner and caregivers with a code. Everyone sees the same day as it happens; members join free.',
    's1.k': 'Solids', 's1.t': 'Start solids with confidence.',
    's1.a': 'When to offer each food, how to cut it and allergen notes', 's1.b': 'Tried foods: liked it, any reaction, how many tried', 's1.c': 'Age-appropriate recipes and a shopping list',
    's2.k': 'Sleep', 's2.t': 'Know the next nap before it happens.',
    's2.a': 'Nap count and wake windows for your baby’s age', 's2.b': 'A reminder when it is time to sleep', 's2.c': 'A dark theme that is easy on tired eyes',
    's3.k': 'Development Book', 's3.t': 'What changes this month?',
    's3.a': 'Movement, language, feeding and sleep, health and safety', 's3.b': 'A short video every month', 's3.c': '15 reports and a PDF for doctor visits',
    'p.t': 'For parents who want more.',
    'p.d': 'Logs, reminders, reports, PDF, food pages, allergen tracking and the book’s first month are free for everyone. Premium unlocks the following.',
    'p.1': 'Sleep plan', 'p.2': 'Solids plan', 'p.3': 'All recipes', 'p.4': 'Shopping list', 'p.5': 'Family sharing', 'p.6': 'Development Book, 12 months',
    'g.t': 'Start today.', 'g.d': 'Download Bebeğim for free and make your first log in seconds.', 'g.qr': 'Scan with your phone camera',
    'ft.contact': 'Contact', 'ft.privacy': 'Privacy Policy', 'ft.terms': 'Terms of Use', 'ft.delete': 'Delete Account',
    'ft.medical': 'Bebeğim is not a medical device; talk to your doctor about health questions. © 2026'
  };
  var ALT = { home: ['Ana sayfa', 'Home screen'], solids: ['Ek Gıda ekranı', 'Solids screen'], 'sleep-plan': ['Uyku planı ekranı', 'Sleep plan screen'], book: ['Gelişim Kitabı ekranı', 'Development Book screen'] };
  var TR = {};
  var q = function (s) { return document.querySelectorAll(s); };
  q('[data-i18n]').forEach(function (e) { TR[e.dataset.i18n] = e.textContent; });
  q('[data-i18n-html]').forEach(function (e) { TR[e.dataset.i18nHtml] = e.innerHTML; });
  q('[data-i18n-label]').forEach(function (e) { TR[e.dataset.i18nLabel] = e.getAttribute('aria-label'); });

  function setLang(l) {
    var t = l === 'en' ? EN : TR;
    d.lang = l;
    q('[data-i18n]').forEach(function (e) { e.textContent = t[e.dataset.i18n]; });
    q('[data-i18n-html]').forEach(function (e) { e.innerHTML = t[e.dataset.i18nHtml]; });
    q('[data-i18n-label]').forEach(function (e) { e.setAttribute('aria-label', t[e.dataset.i18nLabel]); });
    q('img[data-shot]').forEach(function (e) { e.src = 'assets/' + l + '-' + e.dataset.shot + '.jpg'; e.alt = ALT[e.dataset.shot][l === 'en' ? 1 : 0]; });
    document.getElementById('qr').src = l === 'en' ? 'assets/qr-download.png' : 'assets/qr-indir.png';
    q('[data-lang]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.lang === l)); });
  }
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  q('[data-lang]').forEach(function (b) { b.addEventListener('click', function () { setLang(b.dataset.lang); save('lang', b.dataset.lang); }); });
  setLang(d.lang === 'en' ? 'en' : 'tr');

  var top = document.querySelector('.top');
  addEventListener('scroll', function () { top.classList.toggle('scrolled', scrollY > 8); }, { passive: true });
})();
