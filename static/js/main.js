// ===== CSRF: attach token to every same-origin state-changing fetch() =====
// The server (Flask-WTF) requires an X-CSRFToken header on every
// POST/PUT/PATCH/DELETE request. Rather than editing every calculator
// template's fetch() call individually, this patches the single global
// fetch() function once -- since it runs before any click-triggered fetch
// call can fire, every postJSON() call, every admin-panel action, quiz
// submission, and PDF export automatically gets the header for free.
(function initCsrfFetch() {
  const tokenMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = tokenMeta ? tokenMeta.getAttribute('content') : null;
  if (!csrfToken) return;

  const originalFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    const method = ((init && init.method) || 'GET').toUpperCase();
    const isStateChanging = !['GET', 'HEAD', 'OPTIONS', 'TRACE'].includes(method);
    const url = typeof input === 'string' ? input : (input && input.url) || '';
    const isSameOrigin = url.startsWith('/') || url.startsWith(window.location.origin);

    if (isStateChanging && isSameOrigin) {
      init = init || {};
      const headers = new Headers(init.headers || {});
      headers.set('X-CSRFToken', csrfToken);
      init = { ...init, headers };
    }
    return originalFetch(input, init);
  };
})();

// ===== Theme (dark/light mode) =====
(function initTheme(){
  const saved = localStorage.getItem('dmc-theme') || 'light';
  document.documentElement.setAttribute('data-theme', saved);
})();

document.addEventListener('DOMContentLoaded', () => {
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');

  function syncIcon(){
    const theme = document.documentElement.getAttribute('data-theme');
    themeIcon.className = theme === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
  }
  syncIcon();

  themeToggle?.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('dmc-theme', next);
    syncIcon();
    themeToggle.classList.add('spin');
    setTimeout(() => themeToggle.classList.remove('spin'), 400);
  });

  // ===== Sidebar toggle (mobile) =====
  const sidebar = document.getElementById('sidebar');
  document.getElementById('sidebarToggle')?.addEventListener('click', (e) => {
    sidebar.classList.toggle('open');
    const open = sidebar.classList.contains('open');
    e.currentTarget.setAttribute('aria-expanded', open ? 'true' : 'false');
    e.currentTarget.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
  });

  // ===== Username (stored client-side for quiz/history attribution) =====
  // This widget only renders in the DOM for signed-out visitors (see
  // base.html) -- a logged-in user's real account name is shown instead,
  // right next to where this used to always appear. So usernameDisplay
  // may legitimately be null here; every use of it below is guarded.
  let username = localStorage.getItem('dmc-username');
  const usernameDisplay = document.getElementById('usernameDisplay');
  function renderUsername(){
    if (!usernameDisplay) return;
    if (username) {
      usernameDisplay.innerHTML = `<i class="bi bi-person-circle" aria-hidden="true"></i> ${username} <a href="#" id="changeUserLink" class="ms-1">(change)</a>`;
    } else {
      usernameDisplay.innerHTML = `<a href="#" id="setUserLink"><i class="bi bi-person-circle" aria-hidden="true"></i> Set your name</a>`;
    }
  }
  renderUsername();
  usernameDisplay?.addEventListener('click', (e) => {
    if (e.target.id === 'setUserLink' || e.target.id === 'changeUserLink') {
      e.preventDefault();
      const name = prompt('Enter a display name (used for quiz scores & history):', username || '');
      if (name && name.trim()) {
        username = name.trim();
        localStorage.setItem('dmc-username', username);
        renderUsername();
      }
    }
  });

  // ===== Global search =====
  const searchInput = document.getElementById('globalSearch');
  const searchResults = document.getElementById('searchResults');
  let searchTimeout;
  searchInput?.addEventListener('input', () => {
    clearTimeout(searchTimeout);
    const q = searchInput.value.trim();
    if (!q) { searchResults.style.display = 'none'; return; }
    searchTimeout = setTimeout(async () => {
      const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
      const data = await res.json();
      if (data.length === 0) {
        searchResults.innerHTML = '<div class="p-2 text-body-secondary" style="font-size:0.85rem;">No modules found.</div>';
      } else {
        searchResults.innerHTML = data.map(m =>
          `<a href="/${m.slug}" class="d-block p-2 border-bottom text-decoration-none" style="font-size:0.85rem;">
             <i class="bi ${m.icon}" aria-hidden="true"></i> ${m.title}
           </a>`
        ).join('');
      }
      searchResults.style.display = 'block';
    }, 200);
  });
  document.addEventListener('click', (e) => {
    if (searchResults && !searchResults.contains(e.target) && e.target !== searchInput) {
      searchResults.style.display = 'none';
    }
  });

  // ===== Scroll-reveal: the one orchestrated stagger moment on a page
  // (typically the module grid on the home page). Cards fade/lift into
  // place as they enter the viewport, in document order, rather than
  // every element on the page animating independently on load. =====
  const revealEls = document.querySelectorAll('.reveal');
  if (revealEls.length) {
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((entries) => {
        entries.forEach((entry, i) => {
          if (entry.isIntersecting) {
            setTimeout(() => entry.target.classList.add('in-view'), i * 45);
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
      revealEls.forEach(el => io.observe(el));
    } else {
      revealEls.forEach(el => el.classList.add('in-view'));
    }
  }

  // ===== Stat counters: animate each .stat-tile .value from 0 up to
  // its real number once, when it scrolls into view. =====
  const statEls = document.querySelectorAll('.stat-tile .value[data-count]');
  if (statEls.length && 'IntersectionObserver' in window) {
    const countIo = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        const target = parseInt(el.dataset.count, 10) || 0;
        const duration = 900;
        const start = performance.now();
        function tick(now) {
          const progress = Math.min((now - start) / duration, 1);
          const eased = 1 - Math.pow(1 - progress, 3);
          el.textContent = Math.round(eased * target).toLocaleString();
          if (progress < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
        countIo.unobserve(el);
      });
    }, { threshold: 0.4 });
    statEls.forEach(el => countIo.observe(el));
  }
});

// ===== Shared helper functions used across module pages =====

function getUsername(){
  return localStorage.getItem('dmc-username') || 'guest';
}

async function postJSON(url, body){
  const res = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body)
  });
  const data = await res.json();
  return {status: res.status, data};
}

function stepsHTML(steps, title){
  if (!steps || !steps.length) return '';
  const items = steps.map(s => `<li class="mono" style="margin-bottom:4px;">${s}</li>`).join('');
  return `<details class="mt-2" open><summary style="cursor:pointer; font-weight:600;">${title || 'Step-by-step'}</summary>
    <ol style="font-size:0.85rem; padding-left:1.2rem; margin-top:0.5rem;">${items}</ol>
  </details>`;
}

function boolBadge(value){
  return value
    ? '<span class="badge badge-true">TRUE</span>'
    : '<span class="badge badge-false">FALSE</span>';
}

function copyResultText(elementId){
  const el = document.getElementById(elementId);
  if (!el) return;
  const text = el.innerText;
  navigator.clipboard.writeText(text).then(() => {
    flashToast('Copied result to clipboard');
  });
}

function resetForm(formId, resultPanelId){
  const form = document.getElementById(formId);
  if (form) form.reset();
  const panel = document.getElementById(resultPanelId);
  if (panel) panel.innerHTML = '';
}

function printResult(elementId){
  const el = document.getElementById(elementId);
  if (!el) return;
  const printWindow = window.open('', '_blank');
  printWindow.document.write(`
    <html><head><title>Print Result</title>
    <style>body{font-family: sans-serif; padding: 2rem;} table{border-collapse:collapse;width:100%;}
    td,th{border:1px solid #ccc; padding:6px;}</style>
    </head><body>${el.innerHTML}</body></html>
  `);
  printWindow.document.close();
  printWindow.focus();
  printWindow.print();
}

async function exportResultPDF(elementId, title){
  const el = document.getElementById(elementId);
  if (!el) return;
  const lines = el.innerText.split('\n').map(l => l.trim()).filter(Boolean);
  const res = await fetch('/api/export/pdf', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({title: title || 'Result', lines})
  });
  if (!res.ok) {
    // Say what actually went wrong: PDF export needs a (free) account, which is a 401 from the server.
    let msg = 'PDF export failed. Please try again.';
    if (res.status === 401) msg = 'Please log in (it is free) to export PDFs.';
    else if (res.status === 400) msg = 'Your session expired. Please refresh the page and try again.';
    flashToast(msg, true);
    return;
  }
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'discrete_math_result.pdf';
  a.click();
  window.URL.revokeObjectURL(url);
}

function flashToast(message, isError){
  let toast = document.createElement('div');
  toast.textContent = message;
  toast.style.position = 'fixed';
  toast.style.bottom = '1.25rem';
  toast.style.right = '1.25rem';
  toast.style.background = isError ? '#B23A3A' : '#2E6F6E';
  toast.style.color = '#fff';
  toast.style.padding = '0.6rem 1rem';
  toast.style.borderRadius = '4px';
  toast.style.fontSize = '0.85rem';
  toast.style.zIndex = 9999;
  toast.style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2200);
}

function resultToolbarHTML(panelId, title){
  return `
    <div class="result-toolbar">
      <button class="btn btn-sm btn-outline-ledger" onclick="copyResultText('${panelId}')"><i class="bi bi-clipboard" aria-hidden="true"></i> Copy</button>
      <button class="btn btn-sm btn-outline-ledger" onclick="printResult('${panelId}')"><i class="bi bi-printer" aria-hidden="true"></i> Print</button>
      <button class="btn btn-sm btn-outline-ledger" onclick="exportResultPDF('${panelId}', '${title}')"><i class="bi bi-file-earmark-pdf" aria-hidden="true"></i> Export PDF</button>
    </div>`;
}
