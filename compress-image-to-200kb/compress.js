/* VQCompress — client-side exact-KB image compression.
   Strategy: binary-search JPEG quality at full size; if even q=0.05 is too
   big, shrink dimensions by 10% and repeat. Never upscales. The pure search
   (searchQuality) is node-testable with an injected async measure fn. */
(function (root) {
  async function searchQuality(measure, targetBytes) {
    // measure(q) -> Promise<bytes at quality q>. Returns best q with size <= target, or null.
    var lo = 0.05, hi = 0.95, best = null;
    if ((await measure(0.05)) > targetBytes) return null;
    for (var i = 0; i < 10; i++) {
      var mid = (lo + hi) / 2;
      var size = await measure(mid);
      if (size <= targetBytes) { best = mid; lo = mid; } else { hi = mid; }
      if (hi - lo < 0.01) break;
    }
    return best;
  }
  function planScales(w, h) {
    var scales = [];
    for (var s = 1.0; s >= 0.1; s = Math.round((s - 0.1) * 100) / 100) scales.push(s);
    return scales;
  }
  async function compressToTarget(img, targetBytes, onProgress, maxW, maxH) {
    // img: HTMLImageElement (already loaded). maxW/maxH cap the pixel size (exam-form presets). Returns {blob, width, height, quality, scale, bytes} or {error}.
    var canvas = document.createElement('canvas');
    var ctx = canvas.getContext('2d');
    var baseW = img.naturalWidth, baseH = img.naturalHeight;
    if (maxW && baseW > maxW) { baseH = Math.round(baseH * maxW / baseW); baseW = maxW; }
    if (maxH && baseH > maxH) { baseW = Math.round(baseW * maxH / baseH); baseH = maxH; }
    var scales = planScales(baseW, baseH);
    for (var si = 0; si < scales.length; si++) {
      var scale = scales[si];
      var w = Math.max(1, Math.round(baseW * scale));
      var h = Math.max(1, Math.round(baseH * scale));
      canvas.width = w; canvas.height = h;
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, w, h);
      ctx.drawImage(img, 0, 0, w, h);
      var measure = function (q) {
        return new Promise(function (res) {
          canvas.toBlob(function (b) { res(b ? b.size : Infinity); }, 'image/jpeg', q);
        });
      };
      var q = await searchQuality(measure, targetBytes);
      if (q !== null) {
        var blob = await new Promise(function (res) { canvas.toBlob(res, 'image/jpeg', q); });
        return { blob: blob, width: w, height: h, quality: q, scale: scale, bytes: blob.size };
      }
      if (onProgress) onProgress(scale);
    }
    return { error: 'Even at minimum size and quality this image cannot reach the target. Smallest tried was above the target.' };
  }
  var api = { searchQuality: searchQuality, planScales: planScales, compressToTarget: compressToTarget };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQCompress = api;
})(typeof window !== 'undefined' ? window : globalThis);
