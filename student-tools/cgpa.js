/* VQCGPA — pure functions (shared by student-tools pages). Node-testable:
   node -e "const c=require('./cgpa.js'); ..." via module.exports guard. */
(function (root) {
  function ev(expr, cgpa) {
    // expr is one of the verified forms: "cgpa * N", "(cgpa - A) * N", "cgpa * A + B", "cgpa * N - C"
    var m;
    if ((m = /^cgpa \* ([0-9.]+) \+ ([0-9.]+)$/.exec(expr))) return cgpa * +m[1] + +m[2];
    if ((m = /^cgpa \* ([0-9.]+) - ([0-9.]+)$/.exec(expr))) return cgpa * +m[1] - +m[2];
    if ((m = /^\(cgpa - ([0-9.]+)\) \* ([0-9.]+)$/.exec(expr))) return (cgpa - +m[1]) * +m[2];
    if ((m = /^cgpa \* ([0-9.]+)$/.exec(expr))) return cgpa * +m[1];
    return NaN;
  }
  function convert(cgpa, expr) { var p = ev(expr, cgpa); return isNaN(p) ? NaN : Math.min(100, Math.max(0, p)); }
  function reverse(pct, expr) {
    // invert the linear formula; null when unreachable
    var m;
    if ((m = /^cgpa \* ([0-9.]+) \+ ([0-9.]+)$/.exec(expr))) return (pct - +m[2]) / +m[1];
    if ((m = /^cgpa \* ([0-9.]+) - ([0-9.]+)$/.exec(expr))) return (pct + +m[2]) / +m[1];
    if ((m = /^\(cgpa - ([0-9.]+)\) \* ([0-9.]+)$/.exec(expr))) return pct / +m[2] + +m[1];
    if ((m = /^cgpa \* ([0-9.]+)$/.exec(expr))) return pct / +m[1];
    return null;
  }
  function sgpa(gps, crs) {
    var num = 0, den = 0;
    for (var i = 0; i < gps.length; i++) {
      var g = gps[i], c = crs[i];
      if (isNaN(g) || isNaN(c) || g < 0 || g > 10 || c <= 0) return null;
      num += g * c; den += c;
    }
    return den === 0 ? null : num / den;
  }
  function cgpaFromSgpa(sgpas, credits) {
    var num = 0, den = 0, n = 0;
    for (var i = 0; i < sgpas.length; i++) {
      var s = sgpas[i]; if (isNaN(s) || s < 0 || s > 10) continue;
      var c = credits && credits[i] != null ? credits[i] : null;
      if (c != null && !isNaN(c) && c > 0) { num += s * c; den += c; } else { num += s; den += 1; }
      n++;
    }
    return n === 0 ? null : num / den;
  }
  function attendance(att, tot, req) {
    var pct = tot > 0 ? (att / tot) * 100 : 0;
    if (pct >= req) {
      // max extra bunked classes b with att/(tot+b)*100 >= req
      var b = Math.floor(att * 100 / req - tot);
      return { pct: pct, status: 'ok', bunks: Math.max(0, b), need: 0 };
    }
    // classes to attend in a row: (att+n)/(tot+n)*100 >= req
    var need = Math.ceil((req * tot - 100 * att) / (100 - req));
    return { pct: pct, status: 'low', bunks: 0, need: Math.max(0, need) };
  }
  function requiredSgpa(curCgpa, doneCredits, nextCredits, targetCgpa) {
    // SGPA needed next semester to reach target CGPA: (target*(done+next) - cur*done)/next
    if (isNaN(curCgpa) || isNaN(doneCredits) || isNaN(nextCredits) || isNaN(targetCgpa)) return null;
    if (curCgpa < 0 || curCgpa > 10 || targetCgpa < 0 || targetCgpa > 10) return null;
    if (doneCredits < 0 || nextCredits <= 0) return null;
    return (targetCgpa * (doneCredits + nextCredits) - curCgpa * doneCredits) / nextCredits;
  }
  // SPPU Circular 332/2020: one equation per final grade (CBCS 2019, all faculties).
  // Bands: O >=9.50, A+ 8.25-9.50, A 6.75-8.25, B+ 5.75-6.75, B 5.25-5.75, C 4.75-5.25, D 4.00-4.75.
  function sppu(cgpa) {
    if (isNaN(cgpa) || cgpa < 4 || cgpa > 10) return null;
    if (cgpa >= 9.5) return 20 * cgpa - 100;
    if (cgpa >= 8.25) return 12 * cgpa - 25;
    if (cgpa >= 6.75) return 10 * cgpa - 7.5;
    if (cgpa >= 5.75) return 5 * cgpa + 26.25;
    if (cgpa >= 4.75) return 10 * cgpa - 2.5;
    return 6.6 * cgpa + 13.6;
  }
  function sppuRev(pct) {
    if (isNaN(pct) || pct < 40 || pct > 100) return null;
    var c;
    if (pct >= 90) { c = (pct + 100) / 20; if (c >= 9.5 && c <= 10) return c; }
    if (pct >= 74) { c = (pct + 25) / 12; if (c >= 8.25 && c < 9.5) return c; }
    if (pct >= 60) { c = (pct + 7.5) / 10; if (c >= 6.75 && c < 8.25) return c; }
    if (pct >= 55) { c = (pct - 26.25) / 5; if (c >= 5.75 && c < 6.75) return c; }
    if (pct >= 45) { c = (pct + 2.5) / 10; if (c >= 4.75 && c < 5.75) return c; }
    c = (pct - 13.6) / 6.6; if (c >= 4 && c < 4.75) return c;
    return null;
  }
  // Mumbai University engineering (Circular Exam/Engg/720 of 2015): 7.1x+12 below 7, 7.4x+12 at 7+, rounded UP.
  function mumbaiEng(cgpi) {
    if (isNaN(cgpi) || cgpi < 0 || cgpi > 10) return null;
    var p = cgpi < 7 ? 7.1 * cgpi + 12 : 7.4 * cgpi + 12;
    return Math.min(100, Math.ceil(p));
  }
  function mumbaiEngRev(pct) {
    if (isNaN(pct) || pct < 12 || pct > 100) return null;
    var c = pct < 7.1 * 7 + 12 ? (pct - 12) / 7.1 : (pct - 12) / 7.4;
    return (c >= 0 && c <= 10) ? c : null;
  }
  // Mumbai CBCS 10-point (Circular Exam/Com/97 of 2018): 7.25x+11, rounded UP. Repealed 1 Jan 2026 — pre-2026 transcripts only.
  function mumbaiCbcs(cgpi) {
    if (isNaN(cgpi) || cgpi < 0 || cgpi > 10) return null;
    return Math.min(100, Math.ceil(7.25 * cgpi + 11));
  }
  function mumbaiCbcsRev(pct) {
    if (isNaN(pct) || pct < 11 || pct > 100) return null;
    var c = (pct - 11) / 7.25;
    return (c >= 0 && c <= 10) ? c : null;
  }
  var api = { convert: convert, reverse: reverse, sgpa: sgpa, cgpaFromSgpa: cgpaFromSgpa, attendance: attendance, requiredSgpa: requiredSgpa, sppu: sppu, sppuRev: sppuRev, mumbaiEng: mumbaiEng, mumbaiEngRev: mumbaiEngRev, mumbaiCbcs: mumbaiCbcs, mumbaiCbcsRev: mumbaiCbcsRev };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQCGPA = api;
})(typeof window !== 'undefined' ? window : globalThis);
