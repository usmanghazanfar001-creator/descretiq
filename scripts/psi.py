"""
Run Google PageSpeed Insights several times and report the MEDIAN, plus where the script time comes from.

A single PageSpeed run is noisy, especially on pages that serve ads (each load runs a fresh ad auction), so one run
can differ from the next by 10 points or more. The median of 3-5 runs is a fair number to compare.

    python scripts/psi.py                                   # home page, mobile, 3 runs
    python scripts/psi.py https://descretiq.online/ https://descretiq.online/boolean-algebra --runs 5
    python scripts/psi.py --strategy desktop --key YOUR_API_KEY

Needs only Python and an internet connection. An API key is optional (free, from Google Cloud console) and avoids
rate limiting if you run it often. Mind that PageSpeed's servers fetch your live site: it measures what is deployed.
"""
import argparse, json, statistics, sys, time, urllib.error, urllib.parse, urllib.request
from collections import defaultdict

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
DEFAULT_URLS = ["https://descretiq.online/"]
FIRST_PARTY = ("descretiq.online",)
METRICS = [("first-contentful-paint", "FCP", 1000, "s"), ("largest-contentful-paint", "LCP", 1000, "s"),
           ("total-blocking-time", "TBT", 1, "ms"), ("cumulative-layout-shift", "CLS", 1, ""), ("speed-index", "SI", 1000, "s")]


def parse_result(data):
    """Pull what we need out of one PageSpeed API response (a dict). Pure function, unit tested."""
    lh = data["lighthouseResult"]
    audits = lh["audits"]
    scores = {k: round((v.get("score") or 0) * 100) for k, v in lh["categories"].items()}
    metrics = {name: audits[key]["numericValue"] / div for key, name, div, _ in METRICS if key in audits}
    by_host = defaultdict(float)
    for item in audits.get("bootup-time", {}).get("details", {}).get("items", []):
        url = item.get("url", "")
        host = urllib.parse.urlparse(url).hostname or "(inline / unattributable)"
        by_host[host] += item.get("total", 0)
    field = (data.get("loadingExperience") or {}).get("overall_category")
    return {"scores": scores, "metrics": metrics, "script_ms_by_host": dict(by_host), "field_data": field}


def summarise(runs):
    """Median of every number across runs, and the share of script time that is third party."""
    out = {"runs": len(runs), "scores": {}, "metrics": {}, "script_ms_by_host": {}}
    for cat in runs[0]["scores"]:
        vals = [r["scores"][cat] for r in runs if cat in r["scores"]]
        out["scores"][cat] = {"all": vals, "median": statistics.median(vals)}
    for name in runs[0]["metrics"]:
        out["metrics"][name] = statistics.median(r["metrics"][name] for r in runs if name in r["metrics"])
    hosts = set().union(*[r["script_ms_by_host"].keys() for r in runs])
    for h in hosts:
        out["script_ms_by_host"][h] = statistics.median(r["script_ms_by_host"].get(h, 0) for r in runs)
    total = sum(out["script_ms_by_host"].values())
    mine = sum(v for h, v in out["script_ms_by_host"].items() if h.endswith(FIRST_PARTY))
    out["script_total_ms"], out["script_first_party_ms"] = total, mine
    out["third_party_share"] = (1 - mine / total) if total else 0.0
    out["field_data"] = next((r["field_data"] for r in runs if r["field_data"]), None)
    return out


def fetch(url, strategy, key, timeout=150, retries=3):
    q = [("url", url), ("strategy", strategy), ("category", "performance"), ("category", "accessibility"),
         ("category", "best-practices"), ("category", "seo")]
    if key:
        q.append(("key", key))
    req = API + "?" + urllib.parse.urlencode(q)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < retries - 1:
                time.sleep(10 * (attempt + 1)); continue
            raise
    raise RuntimeError("unreachable")


def report(url, summary):
    s = summary
    print(f"\n{url}   ({s['runs']} runs, median)")
    print("  scores   " + "  ".join(f"{k}: {v['median']:.0f} {v['all']}" for k, v in s["scores"].items()))
    fmt = {n: (div, unit) for _, n, div, unit in METRICS}
    print("  metrics  " + "  ".join(f"{n} {v:.2f}{fmt[n][1]}" if n in ("FCP", "LCP", "SI") else f"{n} {v:.0f}{fmt[n][1]}" if n == "TBT" else f"{n} {v:.3f}"
                                    for n, v in s["metrics"].items()))
    print(f"  script time: {s['script_total_ms']:.0f} ms total, {s['script_first_party_ms']:.0f} ms yours, "
          f"{s['third_party_share']*100:.0f}% third party")
    for h, v in sorted(s["script_ms_by_host"].items(), key=lambda x: -x[1])[:5]:
        print(f"     {h[:44]:44} {v:7.0f} ms" + ("   <- your site" if h.endswith(FIRST_PARTY) else ""))
    print(f"  real-user (CrUX) data: {s['field_data'] or 'none yet (not enough traffic)'}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*", default=DEFAULT_URLS)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--strategy", choices=["mobile", "desktop"], default="mobile")
    ap.add_argument("--key", help="PageSpeed API key (optional)")
    a = ap.parse_args(argv)
    for url in a.urls:
        runs = []
        for i in range(a.runs):
            print(f"  {url}: run {i + 1}/{a.runs} ...", file=sys.stderr, flush=True)
            runs.append(parse_result(fetch(url, a.strategy, a.key)))
        report(url, summarise(runs))


if __name__ == "__main__":
    main()
