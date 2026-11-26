/* VQIELTS — pure functions. Official rounding: average of the four bands,
   rounded to the nearest half band; .25 rounds up to the half, .75 up to the
   next whole band. Raw-score tables are the published indicative conversions
   (individual test versions vary by a mark or two). */
(function (root) {
  function overallBand(l, r, w, s) {
    var avg = (l + r + w + s) / 4;
    return Math.floor(avg * 2 + 0.5) / 2;
  }
  var TABLES = {
    listening: [[39, 9.0], [37, 8.5], [35, 8.0], [32, 7.5], [30, 7.0], [26, 6.5], [23, 6.0], [18, 5.5], [16, 5.0], [13, 4.5], [10, 4.0]],
    academic: [[39, 9.0], [37, 8.5], [35, 8.0], [33, 7.5], [30, 7.0], [27, 6.5], [23, 6.0], [19, 5.5], [15, 5.0], [13, 4.5], [10, 4.0]],
    gt: [[40, 9.0], [39, 8.5], [37, 8.0], [36, 7.5], [34, 7.0], [32, 6.5], [30, 6.0], [28, 5.5], [23, 5.0], [19, 4.5], [15, 4.0]]
  };
  function rawToBand(section, correct) {
    if (correct < 0 || correct > 40 || isNaN(correct)) return null;
    var t = TABLES[section]; if (!t) return null;
    for (var i = 0; i < t.length; i++) if (correct >= t[i][0]) return t[i][1];
    return null; // below 4.0: no published conversion
  }
  function requiredFourth(target, known3) {
    // smallest 4th-skill band (0..9 step 0.5) making overall >= target; null if impossible
    for (var v = 0; v <= 9.001; v += 0.5) {
      if (overallBand(known3[0], known3[1], known3[2], v) >= target - 1e-9) return Math.round(v * 2) / 2;
    }
    return null;
  }
  function cefr(band) {
    if (band >= 8.5) return 'C2';
    if (band >= 7) return 'C1';
    if (band >= 5.5) return 'B2';
    if (band >= 4) return 'B1';
    if (band >= 2.5) return 'A2';
    return 'A1';
  }
  var api = { overallBand: overallBand, rawToBand: rawToBand, requiredFourth: requiredFourth, cefr: cefr };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQIELTS = api;
})(typeof window !== 'undefined' ? window : globalThis);
