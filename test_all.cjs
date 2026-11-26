#!/usr/bin/env node
// Tests for vq-niche-tools pure logic. Run: node test_all.mjs
const assert = require('assert');
const CGPA = require('./student-tools/cgpa.js');
const IELTS = require('./ielts-band-score-calculator/ielts.js');
const COMP = require('./compress-image-to-100kb/compress.js');

let pass = 0, fail = 0;
function t(name, fn) { try { fn(); pass++; } catch (e) { fail++; console.log('FAIL', name, '-', e.message); } }
const eq = (a, b, eps = 1e-9) => assert.ok(Math.abs(a - b) < eps, `expected ${b}, got ${a}`);

// --- CGPA formulas (verified values, 26 Nov 2026) ---
t('VTU 8.2 old scheme -> 74.5', () => eq(CGPA.convert(8.2, '(cgpa - 0.75) * 10'), 74.5));
t('VTU 8.2 2022 scheme -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('Mumbai 8.2 -> 69.22', () => eq(CGPA.convert(8.2, 'cgpa * 7.1 + 11'), 69.22));
t('GTU 8.2 -> 77.0', () => eq(CGPA.convert(8.2, '(cgpa - 0.5) * 10'), 77.0));
t('SPPU CBCS 8.2 -> 74.5', () => eq(CGPA.convert(8.2, 'cgpa * 10 - 7.5'), 74.5));
t('SPPU old 8.2 -> 72.16', () => eq(CGPA.convert(8.2, 'cgpa * 8.8'), 72.16));
t('AKTU revised 8.2 -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('Anna 8.2 -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('KTU 8.2 -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('MAKAUT 8.25 DGPA -> 75.0 (published table point)', () => eq(CGPA.convert(8.25, '(cgpa - 0.75) * 10'), 75.0));
t('JNTUH 8.2 -> 77.0', () => eq(CGPA.convert(8.2, '(cgpa - 0.5) * 10'), 77.0));
t('DU UGCF 8.2 -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('DU CBCS 8.2 -> 77.9', () => eq(CGPA.convert(8.2, 'cgpa * 9.5'), 77.9));
t('RGPV 8.2 -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('BPUT 8.2 -> 77.0', () => eq(CGPA.convert(8.2, '(cgpa - 0.5) * 10'), 77.0));
t('Calcutta 8.2 -> 82.0', () => eq(CGPA.convert(8.2, 'cgpa * 10'), 82.0));
t('CBSE 8.6 -> 81.7', () => eq(CGPA.convert(8.6, 'cgpa * 9.5'), 81.7));
t('VTU reverse 60% -> 6.75 CGPA', () => eq(CGPA.reverse(60, '(cgpa - 0.75) * 10'), 6.75));
t('Mumbai reverse 60% -> 6.90', () => eq(CGPA.reverse(60, 'cgpa * 7.1 + 11'), 6.90, 0.01));
t('SGPA 10/9/8 x 4/3/3 -> 9.1', () => eq(CGPA.sgpa([10, 9, 8], [4, 3, 3]), 9.1));
t('SGPA bad input -> null', () => assert.strictEqual(CGPA.sgpa([11], [4]), null));
t('CGPA from SGPAs weighted -> 8.75', () => eq(CGPA.cgpaFromSgpa([8.5, 9.0], [20, 20]), 8.75));
t('CGPA from SGPAs simple avg -> 8.75', () => eq(CGPA.cgpaFromSgpa([8.5, 9.0], [null, null]), 8.75));
t('Attendance 60/80 -> 75% bunks 0', () => { const r = CGPA.attendance(60, 80, 75); eq(r.pct, 75); assert.strictEqual(r.bunks, 0); });
t('Attendance 70/80 -> 87.5% bunks 13', () => { const r = CGPA.attendance(70, 80, 75); eq(r.pct, 87.5); assert.strictEqual(r.bunks, 13); });
t('Attendance 50/80 -> 62.5% need 40', () => { const r = CGPA.attendance(50, 80, 75); eq(r.pct, 62.5); assert.strictEqual(r.need, 40); });

// --- IELTS ---
t('IELTS task example 7.5/7/6.5/7 -> 7.0', () => eq(IELTS.overallBand(7.5, 7, 6.5, 7), 7.0));
t('IELTS 6.5/6.5/5/7 avg 6.25 -> 6.5', () => eq(IELTS.overallBand(6.5, 6.5, 5, 7), 6.5));
t('IELTS 7/7/6.5/6.5 avg 6.75 -> 7.0', () => eq(IELTS.overallBand(7, 7, 6.5, 6.5), 7.0));
t('IELTS 6.5/6.5/6.5/6 avg 6.375 -> 6.5', () => eq(IELTS.overallBand(6.5, 6.5, 6.5, 6), 6.5));
t('IELTS 6/6/6/6.5 avg 6.125 -> 6.0', () => eq(IELTS.overallBand(6, 6, 6, 6.5), 6.0));
t('IELTS 8/8/7.5/7.5 avg 7.75 -> 8.0', () => eq(IELTS.overallBand(8, 8, 7.5, 7.5), 8.0));
t('IELTS raw listening 30 -> 7.0', () => eq(IELTS.rawToBand('listening', 30), 7.0));
t('IELTS raw listening 35 -> 8.0', () => eq(IELTS.rawToBand('listening', 35), 8.0));
t('IELTS raw listening 16 -> 5.0', () => eq(IELTS.rawToBand('listening', 16), 5.0));
t('IELTS raw listening 9 -> null (no published band)', () => assert.strictEqual(IELTS.rawToBand('listening', 9), null));
t('IELTS raw academic 33 -> 7.5', () => eq(IELTS.rawToBand('academic', 33), 7.5));
t('IELTS raw academic 30 -> 7.0', () => eq(IELTS.rawToBand('academic', 30), 7.0));
t('IELTS raw GT 34 -> 7.0', () => eq(IELTS.rawToBand('gt', 34), 7.0));
t('IELTS raw GT 30 -> 6.0', () => eq(IELTS.rawToBand('gt', 30), 6.0));
t('IELTS raw GT 40 -> 9.0', () => eq(IELTS.rawToBand('gt', 40), 9.0));
t('IELTS planner: need 7.0 with 7,7,6.5 -> 6.5', () => eq(IELTS.requiredFourth(7.0, [7, 7, 6.5]), 6.5));
t('IELTS planner: need 8.0 with 7,7,7 -> null', () => assert.strictEqual(IELTS.requiredFourth(8.0, [7, 7, 7]), null));
t('IELTS CEFR 7.5 -> C1', () => assert.strictEqual(IELTS.cefr(7.5), 'C1'));
t('IELTS CEFR 6.0 -> B2', () => assert.strictEqual(IELTS.cefr(6.0), 'B2'));

// --- Compressor search (mock measure: size grows with quality) ---
(async () => {
  const mock = (base) => async (q) => Math.round(base * Math.pow(q, 1.5));
  let q = await COMP.searchQuality(mock(200000), 100 * 1024);
  t('searchQuality finds q with size<=100KB', () => { assert.ok(q !== null && q > 0.5 && q < 0.7, 'q=' + q); });
  const sizeAtQ = await mock(200000)(q);
  t('size at found q is <= target', () => assert.ok(sizeAtQ <= 100 * 1024, 'size=' + sizeAtQ));
  const q2 = await COMP.searchQuality(mock(200000), 1024); // impossible target
  t('searchQuality returns null when even q=0.05 too big', () => assert.strictEqual(q2, null));
  t('planScales descends 1.0 -> 0.1', () => { const s = COMP.planScales(1000, 800); assert.strictEqual(s[0], 1.0); assert.strictEqual(s[s.length - 1], 0.1); });
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
