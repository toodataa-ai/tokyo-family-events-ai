# 2026-12-11 January rollover source evidence

- Source: GitHub Actions run 48772766561 (read-only 23-ward crawl, base data-production 557d5c2c).
- Files copied unchanged from the run artifact: requests.json, summary.json, plan.json.
- SHA-256 (pinned in tools/lead70_addition_20261121.py):
  - requests.json 25a6e6b921f346f398db7bdd059421e9f2de9706e7f7dc137446c3e4ddf596fb
  - summary.json 0009ffd1b4c6ae61b91cdd290bfdbe382f5c22f1932328f8d59481e38a8b16f4
  - plan.json bbfe7fbabbb28451fb9e39a0b7d953373b6bb226c109aa9bc2d310d10bef6143
- 667 requests, 662 checked. Five required-source failures stay recorded as failures
  (tamemap_nakano x3 HTTP 403, itabashi_times_event page/2 HTTP 403, shinjuku_sankaku_hiroba parse error).
- plan.json holiday_targets (2027-01-01, 2027-01-11) were computed from the Cabinet Office holiday CSV.
