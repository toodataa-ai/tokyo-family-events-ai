#!/usr/bin/env python3
"""Gate: the candidate is exactly the pinned rebuild of the 1 closed-registration withdrawals, each backed by its saved official page."""
import argparse, json, pathlib, re, shutil, subprocess, sys, tempfile, html
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import closed_registration_removal_20261229 as L

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); ap.add_argument('--pages-dir'); ap.add_argument('--base-ref', required=True)
    a = ap.parse_args(); d = pathlib.Path(a.data_dir); errors = []
    if a.base_ref != L.BASE: errors.append('base-ref is not the pinned data-production sha')
    pages = pathlib.Path(a.pages_dir) if a.pages_dir else HERE.parent / 'research/2026-11-20-thin-wards/pages'
    for r in L.REMOVALS:
        raw = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', (pages / r['page']).read_text(encoding='utf-8', errors='ignore'), flags=re.S)
        text = re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', raw)))
        if not re.search(r['proof'], text):
            errors.append('official page does not show the closed registration: ' + r['id'])
    names = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', a.base_ref, 'site/data'], text=True).split()
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for n in names:
            p = t / pathlib.Path(n).relative_to('site/data'); p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(subprocess.check_output(['git', 'show', f'{a.base_ref}:{n}']))
        L.build(t)
        # Only the event data is pinned. The deploy job overlays app-owned files (prompts, sources) on site/data.
        event_data = lambda n: n.startswith(('2026-', '2027-')) or n in ('manifest.json', 'update_history.json')
        want = {str(p.relative_to(t)): p.read_bytes() for p in t.rglob('*') if p.is_file() and event_data(str(p.relative_to(t)))}
        got = {str(p.relative_to(d)): p.read_bytes() for p in d.rglob('*') if p.is_file() and event_data(str(p.relative_to(d)))}
    if set(want) != set(got): errors.append(f'file set differs: {sorted(set(want) ^ set(got))[:10]}')
    bad = [n for n in set(want) & set(got) if want[n] != got[n]]
    if bad: errors.append(f'files differ from pinned rebuild: {sorted(bad)}')
    total = sum(w['count'] for w in json.loads((d / 'manifest.json').read_text(encoding='utf-8'))['weekends'])
    if total != L.AFTER: errors.append(f'total {total} != {L.AFTER}')
    if errors:
        for e in errors: print('ERROR:', e)
        print('CLOSED REGISTRATION REMOVAL FAILED'); return 1
    print(f'CLOSED REGISTRATION REMOVAL PASS: {len(L.REMOVALS)} withdrawals recorded; nothing else changed.'); return 0
sys.exit(main())
