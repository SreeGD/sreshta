// Certificate page: redirects away if the visitor hasn't passed, otherwise renders
// a printable certificate with the entered name, date, and score.
document.addEventListener('DOMContentLoaded', function () {
  var result = Progress.getOverallResult();
  if (!result.passesThreshold) {
    window.location.href = 'summary.html';
    return;
  }

  var lang = 'en';
  try { lang = localStorage.getItem('hdg_lang') || 'en'; } catch (e) {}

  var LABELS = {
    cert_title: {
      en: 'Certificate of Completion',
      kn: 'ಪೂರ್ಣಗೊಳಿಸಿದ ಪ್ರಮಾಣಪತ್ರ',
      te: 'పూర్తి చేసిన ధృవీకరణ పత్రం'
    },
    presented_to: { en: 'This certifies that', kn: 'ಇದು ಪ್ರಮಾಣೀಕರಿಸುತ್ತದೆ', te: 'ఇది ధృవీకరిస్తుంది' },
    body: {
      en: 'has completed the HDG Awareness course on the life of Srila Prabhupada with a score of',
      kn: 'ಶ್ರೀಲ ಪ್ರಭುಪಾದರ ಜೀವನದ ಕುರಿತ HDG ಅರಿವಿನ ಕೋರ್ಸ್ ಅನ್ನು ಈ ಕೆಳಗಿನ ಅಂಕಗಳೊಂದಿಗೆ ಪೂರ್ಣಗೊಳಿಸಿದ್ದಾರೆ',
      te: 'శ్రీల ప్రభుపాదుల జీవితంపై HDG అవగాహన కోర్సును ఈ క్రింది స్కోరుతో పూర్తి చేశారు'
    },
    date_label: { en: 'Date', kn: 'ದಿನಾಂಕ', te: 'తేదీ' }
  };

  function t(key) { return LABELS[key][lang] || LABELS[key].en; }

  var form = document.getElementById('certificate-form');
  var nameInput = document.getElementById('certificate-name');
  var nameError = document.getElementById('name-error');
  var root = document.getElementById('certificate-root');
  var printBtn = document.getElementById('print-certificate');

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = nameInput.value.trim();
    if (!name) {
      nameError.hidden = false;
      return;
    }
    nameError.hidden = true;

    var date = new Date().toLocaleDateString(lang === 'en' ? 'en-US' : lang === 'kn' ? 'kn-IN' : 'te-IN', {
      year: 'numeric', month: 'long', day: 'numeric'
    });

    root.innerHTML =
      '<p class="cert-title">' + t('cert_title') + '</p>' +
      '<p>' + t('presented_to') + '</p>' +
      '<p class="cert-name">' + escapeHtml(name) + '</p>' +
      '<p>' + t('body') + ' <strong>' + result.percentage + '%</strong> (' + result.totalCorrect + ' / ' + result.totalQuestions + ')</p>' +
      '<p class="cert-meta">' + t('date_label') + ': ' + date + '</p>';
    root.hidden = false;
    printBtn.hidden = false;
    root.scrollIntoView({ behavior: 'smooth' });
  });

  printBtn.addEventListener('click', function () {
    window.print();
  });

  function escapeHtml(s) {
    var div = document.createElement('div');
    div.textContent = s;
    return div.innerHTML;
  }
});
