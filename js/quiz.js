// Quiz page behavior: restore in-progress answers, validate, score, and reveal feedback.
document.addEventListener('DOMContentLoaded', function () {
  var section = document.querySelector('.quiz');
  if (!section) return;

  var chapterId = section.dataset.chapterId;
  var totalQuestions = parseInt(section.dataset.totalQuestions, 10);
  var fieldsets = Array.prototype.slice.call(section.querySelectorAll('fieldset[data-question-id]'));
  var existing = Progress.getAttempt(chapterId);
  var answers = (existing && existing.answers) ? existing.answers : {};
  var alreadyCompleted = !!(existing && existing.completed);

  fieldsets.forEach(function (fs) {
    var qid = fs.dataset.questionId;
    var savedKey = answers[qid];
    if (savedKey) {
      var input = fs.querySelector('input[value="' + savedKey + '"]');
      if (input) input.checked = true;
    }
    fs.addEventListener('change', function () {
      var checked = fs.querySelector('input:checked');
      if (checked) {
        answers[qid] = checked.value;
        Progress.saveAnswer(chapterId, qid, checked.value, totalQuestions);
      }
    });
  });

  var submitBtn = document.getElementById('submit-quiz');
  var errorEl = document.getElementById('quiz-error');
  var resultEl = document.getElementById('quiz-result');
  var scoreEl = document.getElementById('quiz-score');
  var continueNav = document.getElementById('quiz-continue-nav');
  var continueLink = document.getElementById('continue-link');
  var meta = (window.QUIZ_CHAPTERS || []).find(function (ch) { return ch.id === chapterId; });
  if (meta && continueLink) continueLink.setAttribute('href', meta.continueUrl);

  function revealAnswers(correctCount) {
    fieldsets.forEach(function (fs) {
      var correctKey = fs.dataset.correctKey;
      var given = answers[fs.dataset.questionId];
      fs.classList.add(given === correctKey ? 'correct' : 'incorrect');
      fs.querySelectorAll('input').forEach(function (i) { i.disabled = true; });
    });
    scoreEl.textContent = correctCount + ' / ' + totalQuestions;
    resultEl.hidden = false;
    submitBtn.hidden = true;
    continueNav.hidden = false;
  }

  function scoreAndComplete() {
    var correct = 0;
    fieldsets.forEach(function (fs) {
      if (answers[fs.dataset.questionId] === fs.dataset.correctKey) correct++;
    });
    Progress.completeAttempt(chapterId, correct, totalQuestions);
    return correct;
  }

  if (alreadyCompleted) {
    revealAnswers(existing.correctCount);
  }

  submitBtn.addEventListener('click', function () {
    if (Object.keys(answers).length < totalQuestions) {
      errorEl.hidden = false;
      return;
    }
    errorEl.hidden = true;
    var correct = scoreAndComplete();
    revealAnswers(correct);
  });
});
