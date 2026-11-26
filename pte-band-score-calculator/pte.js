/* VQPTE — pure functions.
   Overall score: PTE reports the mean of the four communicative skills
   (10–90 each) as a whole number. Pearson does not publish its exact
   internal rounding, so the standard approximation (mean rounded to the
   nearest whole number) is used and labelled as an estimate on the page.
   IELTS equivalence: Pearson's published concordance between the enhanced
   PTE Academic and IELTS Academic (July 2025, Table 8, overall scores).
   A concordance is approximate — it does not change any organisation's
   own score requirements.
   Australia points: Superior English (20 pts) needs 79+ in EVERY skill,
   Proficient (10 pts) needs 65+ in every skill, Competent (0 pts, meets
   the competent-English threshold) needs 50+ in every skill. */
(function (root) {
  function overallScore(l, r, w, s) {
    return Math.round((l + r + w + s) / 4);
  }
  // [lowest PTE overall in the range, IELTS band] — Pearson July 2025.
  var CONCORDANCE = [
    [90, 9.0], [86, 8.5], [79, 8.0], [71, 7.5], [63, 7.0],
    [55, 6.5], [47, 6.0], [39, 5.5], [31, 5.0], [24, 4.5]
  ];
  function ieltsEquivalent(pte) {
    if (isNaN(pte) || pte < 10 || pte > 90) return null;
    for (var i = 0; i < CONCORDANCE.length; i++) {
      if (pte >= CONCORDANCE[i][0]) return CONCORDANCE[i][1];
    }
    return null; // below 24: under IELTS 4.5, not in Pearson's table
  }
  function cefr(pte) {
    if (pte >= 86) return 'C2';
    if (pte >= 79) return 'C1–C2';
    if (pte >= 71) return 'B2–C1';
    if (pte >= 63) return 'B2';
    if (pte >= 55) return 'B1–B2';
    if (pte >= 47) return 'B1';
    if (pte >= 39) return 'A2–B1';
    if (pte >= 31) return 'A2';
    if (pte >= 24) return 'A1–A2';
    return 'Below A2';
  }
  function requiredFourth(target, known3) {
    // smallest 4th-skill score (10..90) making the overall >= target; null if impossible
    for (var v = 10; v <= 90; v++) {
      if (overallScore(known3[0], known3[1], known3[2], v) >= target) return v;
    }
    return null;
  }
  function australiaPoints(l, r, w, s) {
    var m = Math.min(l, r, w, s);
    if (m >= 79) return { points: 20, level: 'Superior English' };
    if (m >= 65) return { points: 10, level: 'Proficient English' };
    if (m >= 50) return { points: 0, level: 'Competent English' };
    return null; // below competent: no points, threshold not met
  }
  var api = {
    overallScore: overallScore,
    ieltsEquivalent: ieltsEquivalent,
    cefr: cefr,
    requiredFourth: requiredFourth,
    australiaPoints: australiaPoints
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQPTE = api;
})(typeof window !== 'undefined' ? window : globalThis);
