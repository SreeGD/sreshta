// Tracks per-chapter quiz attempts in sessionStorage and derives the overall result.
// Depends on window.QUIZ_CHAPTERS (see js/generated-quiz-meta.js).
var Progress = (function () {
  var STORAGE_KEY = 'hdg_quiz_progress';

  function read() {
    try {
      return JSON.parse(sessionStorage.getItem(STORAGE_KEY)) || {};
    } catch (e) {
      return {};
    }
  }

  function write(data) {
    try { sessionStorage.setItem(STORAGE_KEY, JSON.stringify(data)); } catch (e) {}
  }

  function getAttempt(chapterId) {
    var data = read();
    return data[chapterId] || null;
  }

  function saveAnswer(chapterId, questionId, key, totalQuestions) {
    var data = read();
    var attempt = data[chapterId] || { answers: {}, correctCount: 0, totalQuestions: totalQuestions, completed: false };
    attempt.answers[questionId] = key;
    attempt.completed = false;
    attempt.totalQuestions = totalQuestions;
    data[chapterId] = attempt;
    write(data);
  }

  function completeAttempt(chapterId, correctCount, totalQuestions) {
    var data = read();
    var attempt = data[chapterId] || { answers: {}, correctCount: 0, totalQuestions: totalQuestions, completed: false };
    attempt.correctCount = correctCount;
    attempt.totalQuestions = totalQuestions;
    attempt.completed = true;
    data[chapterId] = attempt;
    write(data);
  }

  function getOverallResult() {
    var chapters = window.QUIZ_CHAPTERS || [];
    var totalCorrect = 0, totalQuestions = 0;
    var missing = [];
    chapters.forEach(function (ch) {
      totalQuestions += ch.totalQuestions;
      var attempt = getAttempt(ch.id);
      if (attempt && attempt.completed) {
        totalCorrect += attempt.correctCount;
      } else {
        missing.push(ch);
      }
    });
    var allCompleted = missing.length === 0;
    var percentage = totalQuestions ? Math.round((totalCorrect / totalQuestions) * 100) : 0;
    return {
      totalCorrect: totalCorrect,
      totalQuestions: totalQuestions,
      percentage: percentage,
      allCompleted: allCompleted,
      missing: missing,
      passesThreshold: allCompleted && percentage >= 70
    };
  }

  return {
    getAttempt: getAttempt,
    saveAnswer: saveAnswer,
    completeAttempt: completeAttempt,
    getOverallResult: getOverallResult
  };
})();
