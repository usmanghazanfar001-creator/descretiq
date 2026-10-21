# Mobile performance & accessibility

## Results (Lighthouse 13, mobile emulation, simulated slow-4G, 3 runs each, medians)
Measured on a local copy with identical conditions for old and new code (AdSense script stubbed, consent banner showing).
**Not your live site and not real ad weight** (see "What I could not measure").

| | Performance | Accessibility | Best Practices | FCP | LCP | Transfer / requests |
|---|---|---|---|---|---|---|
| Home, before | 73 | 87 | 100 | 3.9 s | 4.5 s | 415 KB / 13 |
| Home, after | **96** | **100** | 100 | 1.4 s | 2.6 s | 220 KB / 9 |
| /boolean-algebra, before | 73 | 76 | 100 | 3.9 s | 4.5 s | 418 KB / 13 |
| /boolean-algebra, after | **92** (92–96) | **100** | 100 | 1.7 s | 2.7 s | 237 KB / 10 |

CLS is 0.00 before and after. LCP is still ~0.07–0.2 s above the 2.5 s "good" line in this lab model.

## What was wrong (top issues)
1. **6 render-blocking requests on 3 third-party origins** (Bootstrap CSS + JS, icon CSS, two Google Fonts requests): 2.6–2.9 s of delay.
2. 43 KB unused CSS; 81 KB Bootstrap JS bundle for a single plugin (Tab); a 130 KB icon font holding ~2,000 icons for the 64 used.
3. Accessibility: unnamed menu button, 146/148 form controls with unlinked labels, no `<main>`/landmarks, links distinguished by colour only,
   low-contrast inline code, invalid `<dl>` in the glossary, faint/removed focus rings.

## What changed
- All CSS/JS/fonts are first-party (`scripts/build_assets.py`): purged Bootstrap (227 → 55 KB), Tab-only Bootstrap JS (81 → ~16 KB, deferred),
  icon font subset (130 → 6 KB), self-hosted Inter / Space Grotesk / JetBrains Mono (`font-display: swap`, key fonts preloaded,
  latin + greek with `unicode-range`, so rendering is unchanged), size-adjusted fallback font against layout shift.
- Saved theme is applied by a tiny head snippet, so dark-mode users get no flash.
- Static files: `Cache-Control: public, max-age=31536000, s-maxage=31536000, immutable` (hashed URLs), gzip fallback in the app
  (skips anything already compressed), security headers (nosniff, X-Frame-Options, Referrer-Policy).
- Hero glow uses a gradient instead of a 60 px blur filter (cheaper to paint).
- Accessibility: `<main>`/`<nav>`/`<header>` landmarks, skip link, labels for every control, names for icon buttons, decorative icons hidden,
  underlined in-text links, 4.5:1+ code colour in both themes, 48 px touch targets, visible `:focus-visible` rings, closed mobile menu is
  no longer keyboard-reachable, valid glossary markup.
- **Bugs found while testing and fixed:** the cookie banner was always white (it used CSS variables that don't exist), unreadable in dark
  mode; the predicate-logic translation table was black-on-dark in dark mode; "Evaluate/Clear" buttons wrapped letter by letter on phones.
- Verification: 228 `pytest` tests; axe-core reports 0 violations on 30 pages × light + real dark theme (and with the banner showing);
  all 54 calculator form submissions give output identical to the original; no console errors; no horizontal overflow.

## What I could not measure
- **Your live site.** My sandbox cannot reach `descretiq.online`. Run it yourself, all categories (note `--preset=perf` measures Performance only):
  `npx lighthouse https://descretiq.online --form-factor=mobile --only-categories=performance,accessibility,best-practices`
  or use PageSpeed Insights.
- **Real AdSense/Analytics cost.** Your live Performance (59) and Best Practices (81) are lower than my 73–76 / 100 baseline because the real
  Google scripts add main-thread work, third-party-cookie and console messages that I cannot reproduce. Expect the same fixes to help,
  but the live score will land below my lab numbers. I deliberately did not delay or dynamically inject the AdSense tag: AdSense reviews
  the page source for it, and your site is under review.
- Real devices; I verified layout with a 390 px emulated phone only.

## If the live score is still short
- Inline the above-the-fold CSS (saves one round trip, worth ~0.1–0.2 s of LCP).
- After AdSense approval, review Auto ads density and consider "lazy load ads" in the AdSense settings.
- Look at the "Issues" panel in Chrome DevTools on the live site for the exact Best Practices items.

## Maintenance
- After editing `static/css/style.css`, `static/js/main.js`, or adding Bootstrap classes/icons:
  `cd tools && npm ci && cd ..` (once), `pip install -r requirements-dev.txt`, then `python scripts/build_assets.py`. A test fails if you forget,
  and another fails if a class/icon the templates use was purged.
- `tools/node_modules` is not deployed (`.vercelignore`); the built files in `static/` are.
