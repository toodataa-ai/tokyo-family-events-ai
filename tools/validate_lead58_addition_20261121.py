#!/usr/bin/env python3
"""Gate for `verified-lead58-addition-20261121` (single URL correction, no records added or removed)."""
import argparse, json, pathlib, subprocess, sys
sys.dont_write_bytecode = True
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', default='site/data'); ap.add_argument('--pages-dir', required=True)
    ap.add_argument('--base-ref', required=True); ap.add_argument('--tools-dir', default=str(pathlib.Path(__file__).resolve().parent))
    a = ap.parse_args(); sys.path.insert(0, a.tools_dir); import lead58_addition_20261121 as L
    assert a.base_ref == L.BASE, 'unexpected base'
    page = (pathlib.Path(a.pages_dir) / 'l57_cocomelon2.html').read_text(encoding='utf-8', errors='ignore')
    assert f'rel="canonical" href="{L.NEW}"' in page and 'CoComelon' in page, 'evidence page mismatch'
    diff = set(subprocess.check_output(['git', 'diff', '--name-only', a.base_ref, 'HEAD'], text=True).split())
    assert diff == {f'site/data/{f}' for f in L.FILES + ['update_history.json']}, f'unexpected paths {diff}'
    show = lambda f: subprocess.check_output(['git', 'show', f'{a.base_ref}:site/data/{f}'], text=True)
    d = pathlib.Path(a.data_dir)
    for f in L.FILES:
        assert (d / f).read_text(encoding='utf-8') == show(f).replace(L.OLD, L.NEW), f'{f}: more than the URL changed'
    h = json.loads((d / 'update_history.json').read_text(encoding='utf-8')); b = json.loads(show('update_history.json'))
    assert h['history'] == b['history'] + [L.ENTRY] and {k: v for k, v in h.items() if k != 'history'} == {k: v for k, v in b.items() if k != 'history'}
    print('LEAD58 CORRECTION PASS: 1 URL corrected; 0 added, 0 removed.'); return 0
if __name__ == '__main__':
    sys.exit(main())
