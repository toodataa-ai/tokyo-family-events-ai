# 2026-12-28 window advance source evidence

- Source: GitHub Actions run 52202816071 (read-only 23-ward crawl, workflow audit-rerun-20261228, plan as-of 2026-12-21 = horizon 12/26-1/30, base data-production fb0c604f).
- Files copied unchanged from the run output (branch research/audit-20261228): requests.json, summary.json, plan.json.
- 667 requests, 664 checked. Three required-source failures stay recorded as failures (tamemap_nakano x3 HTTP 403).
- plan.json holiday_targets (2027-01-01, 2027-01-11) were computed from the Cabinet Office holiday CSV.
- The plan's as_of_jst is 2026-12-21 (the horizon the plan was written for); the crawl itself ran on 2026-12-28 (see requests checked_at).
