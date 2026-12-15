// Persists the chosen language (en/kn/te) across pages via localStorage.
(function () {
  var KEY = 'hdg_lang';
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}

  if (saved) {
    var input = document.getElementById('lang-' + saved);
    if (input) input.checked = true;
  }

  document.addEventListener('change', function (e) {
    if (e.target && e.target.name === 'lang') {
      try { localStorage.setItem(KEY, e.target.value); } catch (err) {}
    }
  });
})();
