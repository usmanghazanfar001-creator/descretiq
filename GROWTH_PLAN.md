# Growth plan for descretiq.online

## 1. What your Search Console numbers say
- **3 months: 666 impressions, 35 clicks, average position 30.9.** Your first snapshot said 665 and 34. Since then the site gained
  **1 impression and 1 click**, and the chart is flat near zero for roughly the last month. Google has been showing the site almost nowhere.
- Every query has only 3–12 impressions. The only one that earned clicks is **“predicate logic translator” (2 clicks / 3 impressions)**.
  People searching it want a tool that converts English to logic, so that is now a real tool: `/predicate-logic-translator`.
- Possible causes I cannot tell apart from here: (a) the early “new site” burst ended while Google evaluates the site, (b) pages were dropped or
  merged as duplicates (the old site had http/https/www copies, one meta description on every page and two H1s; all fixed in code, but Google must re-crawl),
  (c) a technical problem such as a redirect loop or server errors. **Diagnose first; more content will not help if (c) is the cause.**

## 2. Diagnose (30 minutes)
1. **Is the site reachable, with exactly one redirect?**
   `curl -sIL http://descretiq.online/ | grep -iE "^HTTP|^location"` and the same for `https://www.descretiq.online/`.
   Expect one `301` to `https://descretiq.online/` then `200`. “Too many redirects” means Vercel's domain setting and `CANONICAL_DOMAIN` disagree:
   make `descretiq.online` the primary domain in Vercel (www redirects to it), or set `CANONICAL_DOMAIN` to the www form.
2. **Search Console → Indexing → Pages.** How many pages are indexed? Open each “Why pages aren't indexed” reason. The important ones:
   *Crawled – currently not indexed* (Google saw it and judged it low value), *Discovered – currently not indexed*, *Duplicate, Google chose different canonical*,
   *Soft 404*, *Server error (5xx)*, *Redirect error*.
3. **URL Inspection** on `/` and `/boolean-algebra`: is it “on Google”? Last crawl date? Run **Test live URL** (must say “Page fetch: Successful”) and note the **Google-selected canonical**.
4. **Settings → Crawl stats:** any spike in 5xx errors or slow responses around the date impressions fell? (Your live Lighthouse run measured 553 ms server response, which is slow-ish for Vercel cold starts.)
5. **Security & Manual actions:** both should be empty.
6. **Sitemaps:** after you deploy, the sitemap should show Success and **34 discovered URLs**.
7. **Did the drop line up with a deploy?** Compare the date in the chart with your Vercel deployment history.

## 3. After deploying this version
- Search Console: resubmit `https://descretiq.online/sitemap.xml`, then **Request indexing** for: `/`, `/predicate-logic-translator`, `/boolean-algebra`,
  `/recurrence-relations`, `/propositional-logic`, `/how-to-find-a-recurrence-relation`. (Limited daily quota; do the most important first.)
- Bing: add the site in Bing Webmaster Tools (you can import it from Search Console), submit the sitemap, then run `python scripts/indexnow.py`
  after every deploy. Bing's index also feeds DuckDuckGo and several AI assistants.
- Judge progress by the **Pages report** (indexed count) for the first 2–4 weeks, not by clicks.

## 4. Off-site is the real bottleneck
A new site with no links ranks on page 3 even with good pages. Genuine, low-effort ways to earn links and visits (read each community's self-promotion rules first):
- **Answer real questions** on Mathematics Stack Exchange and Computer Science Stack Exchange (truth tables, recurrences, induction, K-maps). Link only where it directly helps.
- **Instructors:** email people who teach discrete math and offer the tools and guides as a free resource (draft below).
- **GitHub:** submit a pull request to “awesome” lists for CS/maths education resources, with a one-line honest description.
- **Student communities** such as r/learnmath: share one specific guide (not the home page) when it answers a question people are asking.
- **Republish** a guide on dev.to or Medium with the canonical tag pointing to your page.
- **Show HN / Product Hunt** once, with an honest description (draft below).

### Draft: email to an instructor
> Subject: Free step-by-step calculators for your discrete math course
>
> Hi Professor ___, I built a free site, descretiq.online, with calculators that show every step for logic, sets, graphs, Boolean algebra, number theory and automata,
> plus short written guides (truth tables, induction, recurrence relations). I thought it might be useful for your students to check their own working.
> If anything is wrong or missing I would be glad to fix it. — Usman

### Draft: Reddit / forum post
> I made a free English → predicate logic translator for the common sentence patterns (“All dogs are mammals”, “Every student has a mentor”…). It shows the formula, the
> predicates, a plain-English reading and the steps, and it refuses sentences it can't translate instead of guessing. Feedback on sentences it gets wrong is very welcome: descretiq.online/predicate-logic-translator

### Draft: Show HN
> Show HN: Discrete math calculators that show every step (no sign-up)
> I built calculators for logic, sets, graphs, number theory and automata where each result shows the working, with a study guide for each topic. Everything is
> deterministic Python, and the worked examples in the guides are recomputed by tests. Feedback on errors and missing topics welcome.

## 5. Content roadmap (one verified guide per week)
Gcd and the Euclidean algorithm · modular inverse step by step · De Morgan's laws · permutations vs combinations · Dijkstra by hand · designing a DFA ·
Hamming code worked example · Bayes' theorem examples. Each guide should answer one question, include 2–3 worked examples that tests can recompute, and link to its calculator.

## 6. What to track weekly
Indexed pages (Pages report) · impressions and average position for the six target queries · clicks and CTR · Bing Webmaster impressions.
New sites usually take months; nothing here guarantees a ranking.

---

## Update (late October)
The Search Console queries list is unchanged from two weeks earlier (same terms, same impression counts), so Google is still not showing the site more.
The new pages (`/transitive-closure-calculator`, `/predicate-logic-translator`, the four guides) need to be **discovered and indexed** before they can rank:
resubmit the sitemap, request indexing for each new URL, and run `python scripts/indexnow.py` after each deploy. Then check Indexing → Pages in a week:
if the new URLs show "Discovered – currently not indexed" or "Crawled – currently not indexed", Google has seen them and is waiting for stronger signals, which means links from other sites
(see section 4). If they do not appear at all, send me what URL Inspection says and I will look for a technical cause.
