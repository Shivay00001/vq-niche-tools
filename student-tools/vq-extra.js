/* VQExtra — shared extras for student-tools pages: history (localStorage only),
   copy result + WhatsApp share. No network, no tracking. */
(function (root) {
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  var Hist = {
    key: function (slug) { return 'vq-hist-' + slug; },
    load: function (slug) {
      try { return JSON.parse(localStorage.getItem(this.key(slug))) || []; } catch (e) { return []; }
    },
    record: function (slug, text) {
      try {
        var h = this.load(slug);
        if (h.length && h[0].x === text) return; // don't double-log the same result
        h.unshift({ t: Date.now(), x: text });
        localStorage.setItem(this.key(slug), JSON.stringify(h.slice(0, 8)));
      } catch (e) { /* private mode etc: history just stays empty */ }
      this.render(slug);
    },
    render: function (slug) {
      var el = document.getElementById('hist-list');
      if (!el) return;
      var h = this.load(slug);
      el.innerHTML = h.length
        ? h.map(function (i) {
            return '<li style="padding:6px 0;border-bottom:1px solid #eef2f8;font-size:15px">' + esc(i.x) + ' <span class="muted">— ' + new Date(i.t).toLocaleString() + '</span></li>';
          }).join('')
        : '<li style="padding:6px 0;font-size:15px" class="muted">No calculations yet — your recent results will appear here.</li>';
    },
    clear: function (slug) {
      try { localStorage.removeItem(this.key(slug)); } catch (e) {}
      this.render(slug);
    }
  };
  var Share = {
    copy: function (text, btn) {
      if (!text) return false;
      function done(ok) {
        if (btn) {
          var old = btn.getAttribute('data-label') || btn.textContent;
          btn.setAttribute('data-label', old);
          btn.textContent = ok ? 'Copied ✓' : 'Copy failed — select the text';
          setTimeout(function () { btn.textContent = old; }, 1800);
        }
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
      } else {
        var ta = document.createElement('textarea');
        ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        var ok = false;
        try { ok = document.execCommand('copy'); } catch (e) {}
        document.body.removeChild(ta); done(ok);
      }
      return true;
    },
    whatsapp: function (text) {
      if (!text) return false;
      window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank', 'noopener');
      return true;
    }
  };
  root.VQHist = Hist;
  root.VQShare = Share;
})(typeof window !== 'undefined' ? window : globalThis);
