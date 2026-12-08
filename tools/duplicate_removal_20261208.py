#!/usr/bin/env python3
"""Remove 23 duplicate listings (user-approved in chat, 2026-12-08).

The same programme had been added twice by different addition runs (different id, spelling or source URL).
The more informative record is kept; the other is withdrawn with an auditable `duplicate` decision."""
import argparse, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '7720d616f2caef2f3dd195666e0418c38ae8aafd'   # data-production after lead65 (1240 active week records)
RUN_ID = 'duplicate-removal-20261208'
PRIOR = 1240
# (removed id, kept id)
PAIRS = [
    ('verified-20261123-edogawa-kasai-super-fes', 'gap-20261123-edogawa-kasai-super-fes'),
    ('verified-20261123-edogawa-walking-festa', 'gap-20261123-edogawa-walking'),
    ('verified-20261121-meguro-shinobu-playpark', 'verified-20261121-meguro-shinobu-waiwai'),
    ('verified-20261121-suginami-suginoko-nouen-matsuri', 'final-20261121-suginami-28512'),
    ('verified-20261121-meguro-kodomo-ongakusai', 'primary-20261121-meguro-child-music'),
    ('verified-20261121-nerima-minamioizumi-nofesta', 'remaining-20261121-minamioizumi-farm'),
    ('all-reviewed-20261122-sugi-598', 'verified-20261122-suginami-koukaido-tree-tento'),
    ('all-reviewed-20261122-sugi-730', 'verified-20261122-suginami-boyscout-akimatsuri'),
    ('verified-20261123-arakawa-hoshizora-rocket', 'verified-20261123-arakawa-film-rocket-stars'),
    ('partial-20261129-setagaya-languages', 'verified-20261129-setagaya-celulas-multilingual'),
    ('verified-20261129-kokofes-indonesia-nerima-2026', 'remaining-20261129-nerima-indonesia'),
    ('verified-20261129-suginami-asagaya-xmas-market', 'all-reviewed-20261129-sugi-489'),
    ('verified-20261129-suginami-beach-sports', 'all-reviewed-20261129-sugi-630'),
    ('verified-20261129-suginami-nishiogi-oshanashi', 'all-reviewed-20261129-sugi-828'),
    ('verified-20261128-suginami-unesco-tsudoi', 'all-reviewed-20261128-sugi-803-exhibit'),
    ('verified-20261205-suginami-higashihara-xmas-market', 'all-reviewed-20261205-sugi-227'),
    ('verified-20261206-suginami-bremen-concert', 'all-reviewed-20261206-sugi-600'),
    ('verified-20261205-inagi-giants-hometown-fes', 'verified-20261205-inagi-giants-hometown-fes-2026'),
    ('verified-20261205-tachikawa-xmas-takamatsuri-eigakai', 'verified-20261205-tachikawa-takamatsu-xmas-eigakai'),
    ('verified-20261213-ariake-quest-3', 'verified-20261213-ariake-quest'),
    ('verified-20261213-suginami-motoamanuma-noel', 'all-reviewed-20261213-sugi-470'),
    ('verified-20261219-edogawa-kodomomirai-shimenawa', 'verified-20261219-edogawa-mirai-shimenawa-oyako'),
    ('verified-20261219-koto-oshima-jidokan-xmas', 'verified-20261219-koto-oshima-xmas-party'),
]
KEPT = dict(PAIRS)
REMOVED_IDS = sorted(KEPT)
REASON = '同じ催し（日付・時間・会場が一致）が2件掲載されていたため、情報の詳しい方を残して重複を取り下げた（利用者承認 2026-12-08）。'


def evidence_url(ev):
    for k in ('official_url', 'url', 'source_url', 'source'):
        v = ev.get(k)
        if isinstance(v, str) and v.startswith('http'):
            return v
    raise ValueError('no official url for ' + str(ev.get('id')))


def locate(m, load_week, load_shard):
    """week -> {removed id: (shard, record)}"""
    found = {}
    for x in m['weekends']:
        for sh in load_week(x['sat']).get('event_files') or []:
            for r in load_shard(sh):
                if r.get('id') in KEPT:
                    found.setdefault(x['sat'], {})[r['id']] = (sh, r)
    ids = [i for w in found.values() for i in w]
    if sorted(ids) != REMOVED_IDS:
        raise ValueError('each removal must be published exactly once')
    return found


def build(data_dir):
    d = pathlib.Path(data_dir)
    m = S.jload(d / 'manifest.json')
    found = locate(m, lambda w: S.jload(d / f'{w}.json'), lambda s: S.jload(d / s))
    for week, gone in found.items():
        k = len(gone)
        for sh in sorted({s for s, _ in gone.values()}):
            S.jdump(d / sh, [r for r in S.jload(d / sh) if r.get('id') not in gone])
        w = S.jload(d / f'{week}.json')
        c = w['coverage']
        c['published_count'] -= k
        c['duplicate_removed'] = (c.get('duplicate_removed') or 0) + k
        per = collections.Counter(r['ward'] for _, r in gone.values())
        for row in c['wards'] + (c.get('municipalities') or []):
            n = per.pop(row['ward'], 0)
            if n:
                row['published_count'] -= n
                row['note'] = (row.get('note') or '') + f' 2026-12-08 同一イベントの二重掲載{n}件を重複として取り下げ（決定記録あり）。'
        if per:
            raise ValueError('ward row missing: ' + str(dict(per)))
        S.jdump(d / f'{week}.json', w)
        v = S.jload(d / f'{week}-verification.json')
        st = collections.Counter(e['status'] for e in v['events'] if e.get('id') in gone)
        if sum(st.values()) != k:
            raise ValueError('verification rows missing in ' + week)
        v['events'] = [e for e in v['events'] if e.get('id') not in gone]
        v['summary'] = dict(v['summary'], total=v['summary']['total'] - k, **{s: v['summary'][s] - n for s, n in st.items()})
        S.jdump(d / f'{week}-verification.json', v)
        dec = S.jload(d / f'{week}-decisions.json')
        hit = 0
        for row in dec['decisions']:
            cid = row.get('candidate_id')
            if cid in gone:
                hit += 1
                row['decision'] = 'duplicate'
                row['duplicate_of'] = KEPT[cid]
                row['reasons'] = [REASON]
                row['evidence'] = [{'url': evidence_url(gone[cid][1]), 'kind': 'official_event_page', 'checked_at': '2026-12-08'}]
                row.pop('family_fit', None)
        if hit != k:
            raise ValueError('decision rows missing in ' + week)
        dec['summary'] = dict(dec['summary'], published=dec['summary']['published'] - k, duplicate=dec['summary'].get('duplicate', 0) + k)
        S.jdump(d / f'{week}-decisions.json', dec)
        run = S.jload(d / f'{week}-run.json')
        run['summary'] = dict(run['summary'], published=run['summary']['published'] - k, **{s: run['summary'][s] - n for s, n in st.items()})
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] -= k
    m['generated'] = '2026-12-08T15:00:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': RUN_ID, 'run_type': 'manual_duplicate_removal', 'status': 'duplicate_decisions_recorded', 'as_of_jst': '2026-12-08',
        'executed_at': m['generated'], 'base_data_production_sha': BASE, 'target_weekends': sorted(found),
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': PRIOR - len(PAIRS), 'added_weekly_records': 0,
        'new_event_ids': [], 'duplicate_decisions_recorded': REMOVED_IDS, 'duplicate_of': KEPT,
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': f'二重掲載{len(PAIRS)}件を、利用者の承認により決定記録（duplicate・重複元ID・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
