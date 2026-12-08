#!/usr/bin/env python3
"""List pairs of published records that may be the same programme (for a human to read).

Looks across every week for the same ward and overlapping dates, then compares names (ignoring spaces,
brackets and year/回 labels), venue, start time and URL. It never changes data."""
import argparse, difflib, itertools, json, pathlib, re, unicodedata


def norm(s):
    s = unicodedata.normalize('NFKC', s or '').lower()
    s = re.sub(r'令和\d年度?|第\d+回|2026|2027', '', s)
    return re.sub(r'[\s「」『』【】()・!?〜~\-:、。,.&’\'"“”☆★♪◆■]', '', s)


def venue(s):
    s = re.sub(r'[（(][^）)]*[区市][^）)]*[）)]', '', s or '')
    return re.sub(r'丁目|番地?|号', '', norm(s))


def first_time(s):
    s = unicodedata.normalize('NFKC', s or '').replace('午前', 'am').replace('午後', 'pm')
    m = re.search(r'(am|pm)?\s*(\d{1,2})(?::|時)(\d{2})?', s)
    if not m:
        return None
    h = int(m[2]) + (12 if m[1] == 'pm' and int(m[2]) < 12 else 0)
    return f'{h}:{m[3] or "00"}'


def ratio(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def likely(a, b):
    if a['ward'] != b['ward'] or a['date_end'] < b['date_start'] or b['date_end'] < a['date_start']:
        return False
    na, nb = norm(a.get('name')), norm(b.get('name'))
    r, vr = ratio(na, nb), ratio(venue(a.get('venue')), venue(b.get('venue')))
    ta = first_time(a.get('time'))
    same_time = ta is not None and ta == first_time(b.get('time'))
    same_url = a.get('url') == b.get('url')
    return bool((same_url and (r > 0.4 or (vr > 0.5 and same_time))) or r > 0.72
                or (vr > 0.6 and same_time and r > 0.35) or na in nb or nb in na)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data_dir')
    ap.add_argument('--only-id', action='append', default=[], help='show only pairs containing this id (repeatable)')
    a = ap.parse_args()
    d = pathlib.Path(a.data_dir)
    load = lambda n: json.loads((d / n).read_text(encoding='utf-8'))
    n = 0
    for w in load('manifest.json')['weekends']:
        rows = [e for f in load(w['file']).get('event_files') or [] for e in load(f)]
        for x, y in itertools.combinations(rows, 2):
            if a.only_id and not {x['id'], y['id']} & set(a.only_id):
                continue
            if likely(x, y):
                n += 1
                print(f"--- {w['sat']} {x['ward']}")
                for e in (x, y):
                    print(f"  {e['id']} | {e.get('name')} | {e.get('time')} | {e.get('venue')}")
    print(f'{n} candidate pair(s)')


if __name__ == '__main__':
    main()
