/* VQHistory — shared snippet used by the IELTS and PTE calculators.
   Client-side only: entries live in this browser's localStorage, nothing
   is uploaded. Each calculator uses its own storage key. */
(function (root) {
  function load(key) {
    try { var h = JSON.parse(localStorage.getItem(key) || '[]'); return Array.isArray(h) ? h : []; }
    catch (e) { return []; }
  }
  function save(key, entry) {
    var h = load(key);
    h.unshift(entry);
    if (h.length > 10) h.length = 10;
    try { localStorage.setItem(key, JSON.stringify(h)); } catch (e) {}
    return h;
  }
  function clear(key) { try { localStorage.removeItem(key); } catch (e) {} }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function render(key, el) {
    if (!el) return;
    var h = load(key);
    if (!h.length) {
      el.innerHTML = '<p class="muted">No calculations yet — your recent results will appear here. Stored only in this browser, never uploaded.</p>';
      return;
    }
    el.innerHTML = '<ul class="hist">' + h.map(function (e) {
      return '<li><b>' + esc(e.overall) + '</b> — ' + esc(e.detail) +
        ' <span class="muted">' + esc(e.time) + '</span></li>';
    }).join('') + '</ul>';
  }
  root.VQHistory = { load: load, save: save, clear: clear, render: render };
})(typeof window !== 'undefined' ? window : globalThis);
