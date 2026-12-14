#!/usr/bin/env python3
"""Gate for operation `verified-lead75-addition-20261121` (window advance, 2026-12-14).

The whole candidate site/data is rebuilt from the base data-production commit with
tools/lead75_addition_20261121.py, the unchanged official pages and the SHA-256-pinned
crawl receipts, and must be JSON-equal to the candidate. In addition:
* only the pinned paths may change; retired week files stay identical to base;
* carried event records are unchanged except the one user-approved withdrawal, two carried
  announcements are re-verified, and history is append-only with exactly one entry;
* the manifest holidays and the six target weeks equal the plan computed in Actions from
  the official Cabinet Office holiday CSV (research/2026-12-14-source-evidence/plan.json);
* the failed required-source receipts are still recorded as failures.
"""
import argparse
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tempfile

BASE = '96434e3d6fb8444ead77fbd520e2862b80628494'
NEW = ('2027-01-23',)
CARRIED = ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16')
ALLOWED = {'site/data/manifest.json', 'site/data/update_history.json'}
for _w in NEW:
    ALLOWED |= {f'site/data/{_w}.json', f'site/data/{_w}-verification.json', f'site/data/{_w}-decisions.json',
                f'site/data/{_w}-run.json', f'site/data/{_w}-events-lead75-20261214.json'}
ALLOWED |= {f'site/data/{_w}.json' for _w in CARRIED} | {f'site/data/{_w}-run.json' for _w in CARRIED}
ALLOWED |= {'site/data/2026-12-26-verification.json', 'site/data/2026-12-26-decisions.json',
            'site/data/2026-12-26-events-non-ng-verified-only-20261117.json'}


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def show(ref, p):
    return json.loads(subprocess.check_output(['git', 'show', f'{ref}:{p}'], text=True))


def records(data_dir, week_file):
    w = load(pathlib.Path(data_dir) / week_file)
    out = list(w.get('events') or [])
    for f in w.get('event_files') or []:
        out += load(pathlib.Path(data_dir) / f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default='site/data')
    ap.add_argument('--pages-dir', required=True)
    ap.add_argument('--base-ref', required=True)
    ap.add_argument('--tools-dir', default=str(pathlib.Path(__file__).resolve().parent))
    ap.add_argument('--evidence-dir', default='')
    a = ap.parse_args()
    errors = []
    err = errors.append
    d = pathlib.Path(a.data_dir)
    evidence_dir = pathlib.Path(a.evidence_dir or pathlib.Path(a.tools_dir).resolve().parent / 'research' / '2026-12-14-source-evidence')
    sys.path.insert(0, a.tools_dir)
    spec = importlib.util.spec_from_file_location('lead75_addition_20261121', pathlib.Path(a.tools_dir) / 'lead75_addition_20261121.py')
    lg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lg)
    if a.base_ref != BASE or lg.BASE != BASE:
        err(f'unexpected base ref {a.base_ref}')

    diff = set(subprocess.check_output(['git', 'diff', '--name-only', a.base_ref, 'HEAD'], text=True).splitlines())
    if diff != ALLOWED:
        err(f'changed paths differ: extra={sorted(diff - ALLOWED)} missing={sorted(ALLOWED - diff)}')

    # 1. Exact rebuild from the base commit.
    with tempfile.TemporaryDirectory() as tmp:
        tar = subprocess.check_output(['git', 'archive', a.base_ref, 'site/data'])
        subprocess.run(['tar', '-x', '-C', tmp], input=tar, check=True)
        rebuilt = pathlib.Path(tmp) / 'site' / 'data'
        try:
            lg.build(str(rebuilt), a.pages_dir, str(evidence_dir))
        except (ValueError, OSError) as exc:
            err(f'rebuild failed: {exc}')
        else:
            for p in sorted(ALLOWED):
                name = pathlib.Path(p).name
                if not (d / name).exists():
                    err(f'missing candidate file {p}')
                elif load(d / name) != load(rebuilt / name):
                    err(f'{p}: differs from the deterministic rebuild')

    # 2. Plan (official holiday CSV, computed in Actions) agrees with the manifest.
    plan = load(evidence_dir / 'plan.json')
    manifest = load(d / 'manifest.json')
    if [(w['sat'], w['horizon_index'], w['publication_tier']) for w in plan['weekends']] != [tuple(t) for t in lg.TARGETS]:
        err('target weeks differ from the receipt plan')
    if [(w['sat'], w['horizon_index'], w['publication_tier']) for w in manifest['weekends']] != [tuple(t) for t in lg.TARGETS]:
        err('manifest weeks differ from the targets')
    if sorted(h['date'] for h in manifest.get('holidays') or []) != sorted(h['date'] for h in plan['holiday_targets']):
        err('manifest holidays differ from the official-CSV plan')
    if sorted(plan.get('retired_week_starts') or []) != sorted(lg.RETIRED):
        err('retired weeks differ from the receipt plan')
    for h in manifest.get('holidays') or []:
        sats = [w['sat'] for w in manifest['weekends']]
        if h['weekend_sat'] not in sats or not (h['weekend_sat'] < h['date']):
            err(f"holiday {h['date']} must attach to a preceding published weekend")

    # 3. Earlier event records are unchanged; retired weeks are untouched.
    base_manifest = show(a.base_ref, 'site/data/manifest.json')
    for wk in base_manifest['weekends']:
        f = wk['file']
        if load(d / f) is None:
            err(f'{f} missing')
        if wk['sat'] in lg.RETIRED:
            for suffix in ('.json', '-verification.json', '-decisions.json', '-run.json'):
                name = f"{wk['sat']}{suffix}"
                if load(d / name) != show(a.base_ref, f'site/data/{name}'):
                    err(f'retired week file changed: {name}')
        else:
            base_w = show(a.base_ref, f'site/data/{f}')
            old = list(base_w.get('events') or [])
            for s in base_w.get('event_files') or []:
                old += show(a.base_ref, f'site/data/{s}')
            if records(d, f) != [r for r in old if not (wk['sat'] == lg.WD_WEEK and r.get('id') == lg.WD_ID)]:
                err(f"{wk['sat']}: carried event records changed")
            dec = f"{wk['sat']}-decisions.json"
            if wk['sat'] != lg.WD_WEEK and load(d / dec) != show(a.base_ref, f'site/data/{dec}'):
                err(f'{dec}: decisions changed')
    for sat in CARRIED:
        v, bv = load(d / f'{sat}-verification.json'), show(a.base_ref, f'site/data/{sat}-verification.json')
        bmap = {r['id']: r for r in bv['events']}
        if [r['id'] for r in v['events']] != [r['id'] for r in bv['events'] if r['id'] != lg.WD_ID]:
            err(f'{sat}: verification rows added/removed')
        for r in v['events']:
            if r != bmap.get(r['id']) and r['id'] not in lg.REVERIFY:
                err(f"{sat}: verification row changed outside the re-verification list: {r['id']}")
            if r['id'] in lg.REVERIFY and (bmap[r['id']].get('status') != 'announced' or r.get('status') != 'verified'):
                err(f"{sat}: {r['id']} must move announced -> verified")
        if v['summary']['verified'] + v['summary']['announced'] != v['summary']['total'] or v['summary']['total'] != len(v['events']):
            err(f'{sat}: verification summary not consistent')

    # 4. Failures stay failures.
    reqs = load(evidence_dir / 'requests.json')
    failed = sorted((r['kind'], r.get('source_id'), r['url']) for r in reqs if r.get('status') != 'checked')
    if failed != sorted(lg.KNOWN_FAILURES):
        err('failed receipt ledger changed')
    for sat in NEW:
        run = load(d / f'{sat}-run.json')
        blk = run.get('rollover_evidence_20261214') or {}
        bad = [x for x in blk.get('required_sources', []) if x.get('status') != 'checked']
        if len(bad) != len(lg.KNOWN_FAILURES) or any(x.get('status') == 'checked' for x in bad):
            err(f'{sat}: failed required sources must remain recorded as failed')
        if run['summary'].get('source_audit_complete') is not False or run['summary'].get('publication_ready') is not False:
            err(f'{sat}: run must not claim a complete source audit')

    # 5. History append-only.
    hist, base_hist = load(d / 'update_history.json'), show(a.base_ref, 'site/data/update_history.json')
    if hist['history'][:len(base_hist['history'])] != base_hist['history'] or len(hist['history']) != len(base_hist['history']) + 1:
        err('history must be append-only with exactly one new entry')
    else:
        last = hist['history'][-1]
        if (last.get('run_type') != 'manual_verified_lead75_week_rollover' or last.get('base_data_production_sha') != BASE
                or set(last.get('new_event_ids') or []) != set(lg.NEW_IDS)
                or last.get('existing_event_records_physically_deleted') != 0
                or last.get('global_source_audit_complete') is not False
                or last.get('source_failures_remain_unverified') is not True):
            err('history entry fields wrong')

    if errors:
        for x in errors:
            print('ERROR:', x)
        return 1
    print(f'LEAD75 WEEK ROLLOVER PASS: {len(lg.NEW_IDS)} weekly records added in {len(NEW)} new week; '
          f'{len(lg.REVERIFY)} carried announcements re-verified; one approved withdrawal; retired week files and all other records preserved; '
          f'{len(lg.KNOWN_FAILURES)} source failures remain recorded as failures.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
