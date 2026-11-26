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
  var api = { convert: convert, reverse: reverse, sgpa: sgpa, cgpaFromSgpa: cgpaFromSgpa, attendance: attendance };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQCGPA = api;
})(typeof window !== 'undefined' ? window : globalThis);
