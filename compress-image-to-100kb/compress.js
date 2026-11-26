/* VQCompress — client-side exact-KB image compression.
   Strategy: binary-search JPEG/WebP quality at full size; if even the lowest
   quality is too big, shrink dimensions by 10% and repeat. Never upscales.
   Quality floor: a result is accepted at once when its quality is >= 0.6;
   otherwise smaller scales are tried too, because a slightly smaller image
   at decent quality looks far better than a full-size image at q=0.1. If no
   scale reaches the floor, the largest fitting result is returned. PNG is
   lossless, so it can only shrink by dimensions.
   The pure core (compressWithEncoder) is node-testable with an injected
   async encoder fn; compressToTarget wires it to a real canvas. */
(function (root) {
  var QUALITY_FLOOR = 0.6;

  async function searchQuality(measure, targetBytes, hi) {
    // measure(q) -> Promise<bytes at quality q>. Returns best q with size <= target, or null.
    hi = (typeof hi === 'number' && hi > 0 && hi <= 1) ? hi : 0.95;
    var lo = 0.05, best = null;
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

  function mimeFor(format) {
    if (format === 'webp') return 'image/webp';
    if (format === 'png') return 'image/png';
    return 'image/jpeg';
  }

  async function compressWithEncoder(encode, baseW, baseH, targetBytes, opts) {
    // encode(w, h, q, format) -> Promise<bytes>. Pure logic, no DOM.
    // Returns {width, height, quality, scale, bytes, format} or {error}.
    opts = opts || {};
    var format = opts.format === 'webp' ? 'webp' : (opts.format === 'png' ? 'png' : 'jpeg');
    var cap = (typeof opts.qualityCap === 'number' && opts.qualityCap > 0 && opts.qualityCap <= 1) ? opts.qualityCap : 0.95;
    var floor = Math.min(QUALITY_FLOOR, cap);
    var scales = planScales(baseW, baseH);
    var firstFit = null;
    for (var si = 0; si < scales.length; si++) {
      var scale = scales[si];
      var w = Math.max(1, Math.round(baseW * scale));
      var h = Math.max(1, Math.round(baseH * scale));
      if (format === 'png') {
        var pngBytes = await encode(w, h, 1, 'png');
        if (pngBytes <= targetBytes) {
          return { width: w, height: h, quality: 1, scale: scale, bytes: pngBytes, format: 'png' };
        }
      } else {
        var q = await searchQuality(function (qq) { return encode(w, h, qq, format); }, targetBytes, cap);
        if (q !== null) {
          var bytes = await encode(w, h, q, format);
          var fit = { width: w, height: h, quality: q, scale: scale, bytes: bytes, format: format };
          if (!firstFit) firstFit = fit;
          if (q >= floor) return fit;
        }
      }
      if (opts.onProgress) opts.onProgress(scale);
    }
    if (firstFit) return firstFit;
    return { error: 'Even at minimum size and quality this image cannot reach the target. Try a larger target, or crop the photo first — very detailed photos need more kilobytes.' };
  }

  async function compressToTarget(img, targetBytes, onProgress, maxW, maxH, opts) {
    // img: HTMLImageElement (already loaded). maxW/maxH cap the pixel size (exam-form presets).
    // opts: {format: 'jpeg'|'webp'|'png', qualityCap: 0..1}
    opts = opts || {};
    var canvas = document.createElement('canvas');
    var ctx = canvas.getContext('2d');
    var baseW = img.naturalWidth, baseH = img.naturalHeight;
    if (maxW && baseW > maxW) { baseH = Math.round(baseH * maxW / baseW); baseW = maxW; }
    if (maxH && baseH > maxH) { baseW = Math.round(baseW * maxH / baseH); baseH = maxH; }
    var format = opts.format === 'webp' ? 'webp' : (opts.format === 'png' ? 'png' : 'jpeg');
    var mime = mimeFor(format);
    var encode = function (w, h, q, fmt) {
      canvas.width = w; canvas.height = h;
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, w, h);
      ctx.drawImage(img, 0, 0, w, h);
      return new Promise(function (res) {
        canvas.toBlob(function (b) { res(b ? b.size : Infinity); }, mimeFor(fmt), q);
      });
    };
    var r = await compressWithEncoder(encode, baseW, baseH, targetBytes, {
      format: format,
      qualityCap: opts.qualityCap,
      onProgress: onProgress
    });
    if (r.error) return r;
    // Re-render at the winning size/quality to produce the final blob.
    canvas.width = r.width; canvas.height = r.height;
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, r.width, r.height);
    ctx.drawImage(img, 0, 0, r.width, r.height);
    var blob = await new Promise(function (res) { canvas.toBlob(res, mime, r.quality); });
    if (!blob) return { error: 'Your browser could not encode this image. Try JPEG format, or a different browser.' };
    r.blob = blob;
    r.bytes = blob.size;
    return r;
  }

  var api = {
    searchQuality: searchQuality,
    planScales: planScales,
    compressWithEncoder: compressWithEncoder,
    compressToTarget: compressToTarget,
    mimeFor: mimeFor,
    QUALITY_FLOOR: QUALITY_FLOOR
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.VQCompress = api;
})(typeof window !== 'undefined' ? window : globalThis);
