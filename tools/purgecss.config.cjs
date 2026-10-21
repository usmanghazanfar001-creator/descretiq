// Keeps only the Bootstrap rules the site actually uses.
// Scanned for class names: every template, the page JS, and the Python files that
// can emit HTML (routes, engines), so classes added dynamically are never purged.
module.exports = {
  content: [
    "templates/**/*.html",
    "static/js/main.js",
    "routes/*.py",
    "logic_engine/*.py",
    "content/*.py",
    "app.py",
  ],
  css: ["tools/node_modules/bootstrap/dist/css/bootstrap.min.css"],
  safelist: {
    standard: ["show", "active", "fade", "collapse", "collapsing", "disabled", "was-validated",
               "is-valid", "is-invalid", "tab-pane", "tab-content", "nav-link", "dropdown-menu"],
    greedy: [/data-bs-theme/, /^toast/, /^tooltip/, /^popover/, /^modal/],
  },
  keyframes: false,
  variables: false,
  fontFace: false,
};
