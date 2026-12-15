// Renders the combined quiz summary: either a list of chapters still to finish,
// or the final score with a link to the certificate page (if eligible).
document.addEventListener('DOMContentLoaded', function () {
  var root = document.getElementById('summary-root');
  if (!root) return;

  var lang = 'en';
  try { lang = localStorage.getItem('hdg_lang') || 'en'; } catch (e) {}

  var result = Progress.getOverallResult();

  var LABELS = {
    incomplete_heading: { en: 'A few chapters left', kn: '಼ಕೆಲವು ಅಧ್ಯಾಯಗಳು ಬಾಕಿ ಇವೆ', te: 'కొన్ని అధ్యాయాలు మిగిలి ఉన్నాయి' },
    incomplete_body: {
      en: 'Finish the quiz for each chapter below to see your combined score.',
      kn: 'ನಿಮ್ಮ ಒಟ್ಟು ಅಂಕಗಳನ್ನು ನೋಡಲು ಕೆಳಗಿನ ಪ್ರತಿ ಅಧ್ಯಾಯದ ಕ್ವಿಜ್ ಅನ್ನು ಪೂರ್ಣಗೊಳಿಸಿ.',
      te: 'మీ మొత్తం స్కోరు చూడటానికి దిగువ ప్రతి అధ్యాయం క్విజ్ పూర్తి చేయండి.'
    },
    score_label: { en: 'Your combined score', kn: 'ನಿಮ್ಮ ಒಟ್ಟು ಅಂಕಗಳು', te: 'మీ మొత్తం స్కోరు' },
    pass_msg: {
      en: 'Congratulations! You can now generate your certificate of completion.',
      kn: 'ಅಭಿನಂದನೆಗಳು! ಈಗ ನೀವು ನಿಮ್ಮ ಪೂರ್ಣಗೊಳಿಸಿದ ಪ್ರಮಾಣಪತ್ರವನ್ನು ರಚಿಸಬಹುದು.',
      te: 'అభినందనలు! ఇప్పుడు మీరు మీ పూర్తి చేసిన ధృవీకరణ పత్రాన్ని రూపొందించవచ్చు.'
    },
    fail_msg: {
      en: 'You need at least 70% to earn the certificate. Retake any chapter quiz to improve your score.',
      kn: 'ಪ್ರಮಾಣಪತ್ರ ಪಡೆಯಲು ಕನಿಷ್ಠ 70% ಅಗತ್ಯವಿದೆ. ನಿಮ್ಮ ಅಂಕಗಳನ್ನು ಸುಧಾರಿಸಲು ಯಾವುದೇ ಅಧ್ಯಾಯದ ಕ್ವಿಜ್ ಅನ್ನು ಮತ್ತೆ ತೆಗೆದುಕೊಳ್ಳಿ.',
      te: 'ధృవీకరణ పత్రం పొందడానికి కనీసం 70% అవసరం. మీ స్కోరు మెరుగుపరచడానికి ఏదైనా అధ్యాయం క్విజ్‌ను మళ్ళీ తీసుకోండి.'
    },
    get_certificate: { en: 'Get your certificate →', kn: 'ನಿಮ್ಮ ಪ್ರಮಾಣಪತ್ರ ಪಡೆಯಿರಿ →', te: 'మీ ధృవీకరణ పత్రం పొందండి →' },
    retake: { en: 'Retake quiz', kn: 'ಕ್ವಿಜ್ ಮತ್ತೆ ತೆಗೆದುಕೊಳ್ಳಿ', te: 'క్విజ్ మళ్ళీ తీసుకోండి' }
  };

  function t(key) { return LABELS[key][lang] || LABELS[key].en; }

  if (!result.allCompleted) {
    var items = result.missing.map(function (ch) {
      var title = ch.title[lang] || ch.title.en;
      return '<li><a href="' + ch.quizUrl + '">' + title + '</a></li>';
    }).join('');
    root.innerHTML =
      '<div class="summary-card">' +
      '<h2>' + t('incomplete_heading') + '</h2>' +
      '<p>' + t('incomplete_body') + '</p>' +
      '<ul class="summary-missing-list">' + items + '</ul>' +
      '</div>';
    return;
  }

  var passClass = result.passesThreshold ? 'summary-pass' : 'summary-fail';
  var message = result.passesThreshold ? t('pass_msg') : t('fail_msg');
  var cta = result.passesThreshold
    ? '<a class="button" href="certificate.html">' + t('get_certificate') + '</a>'
    : '<a class="button" href="' + (window.QUIZ_CHAPTERS[0] ? window.QUIZ_CHAPTERS[0].quizUrl : 'index.html') + '">' + t('retake') + '</a>';

  root.innerHTML =
    '<div class="summary-card">' +
    '<p>' + t('score_label') + '</p>' +
    '<p class="summary-score">' + result.totalCorrect + ' / ' + result.totalQuestions + ' (' + result.percentage + '%)</p>' +
    '<p class="' + passClass + '">' + message + '</p>' +
    cta +
    '</div>';
});
