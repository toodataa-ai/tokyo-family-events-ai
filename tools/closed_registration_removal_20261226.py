#!/usr/bin/env python3
"""Withdraw 2 listings whose registration closed (capacity reached) (2026-12-26).

Standing user rule (2026-12-05, RUNBOOK 3.72 / 3.111): a listing whose official page shows the application is closed,
or whose application period/deadline has passed, may be withdrawn without asking, with a removal-ledger entry,
an `excluded` decision and an omitted-list row. Found by the daily re-check of reservation-required listings.
Each withdrawal is backed by the saved official page (research/2026-11-20-thin-wards/pages/cl26_*.html).
"""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '316473157832caed6d2323e7883ac8eaae354895'   # data-production after closed-registration-removal-20261225 (937 active week records)
RUN_ID = 'closed-registration-removal-20261226'
GENERATED = '2026-12-26T11:30:00+09:00'
CHECKED = '2026-12-26'
PRIOR, AFTER = 937, 935
W1 = '2027-01-09'

REMOVALS = [
    dict(week=W1, shard='2027-01-09-events-lead70-20261211.json', id='verified-20270109-setagaya-kasuya-jidokan-mochitsuki', ward='世田谷区', date='2027-01-09',
         title='粕谷児童館 かすやこどもキッチン「新春 餅つき！」', page='cl26_kasuya_mochi.html', url='https://www.city.setagaya.lg.jp/03085/36984.html',
         proof=r'【定員に達したため受付を終了しました】',
         reason='公式ページに「【受付終了】」「定員に達したため受付を終了しました」と表示されたため取り下げた。'),
    dict(week=W1, shard='2027-01-09-events-lead70-20261211.json', id='verified-20270109-setagaya-kamiyoga-jidokan-komatsuna', ward='世田谷区', date='2027-01-09',
         title='上用賀児童館 1月の土曜にこにこひろば「小松菜とり体験」', page='cl26_kamiyoga_komatsuna.html', url='https://www.city.setagaya.lg.jp/03074/36631.html',
         proof=r'定員に達したため申込受付を終了しています',
         reason='公式ページに「定員に達したため申込受付を終了しています」と表示されたため取り下げた。'),
]
REMOVED_IDS = [r['id'] for r in REMOVALS]


def _week(d, week, rows):
    k = len(rows)
    ids = {r['id'] for r in rows}
    for shard in sorted({r['shard'] for r in rows}):
        data = S.jload(d / shard)
        want = {r['id'] for r in rows if r['shard'] == shard}
        if not want <= {x.get('id') for x in data}:
            raise ValueError('record not found in ' + shard)
        S.jdump(d / shard, [x for x in data if x.get('id') not in want])
    w = S.jload(d / f'{week}.json')
    c = w['coverage']
    c['published_count'] -= k
    c['excluded_count'] = (c.get('excluded_count') or 0) + k
    for row in (c.get('wards') or []) + (c.get('municipalities') or []):
        n = sum(1 for r in rows if r['ward'] == row.get('ward'))
        if n:
            row['published_count'] -= n
            row['note'] = (row.get('note') or '') + f' {CHECKED} 申込受付が終了した{n}件を取り下げ（決定記録あり）。'
    S.jdump(d / f'{week}.json', w)
    v = S.jload(d / f'{week}-verification.json')
    gone = [e for e in v['events'] if e.get('id') in ids]
    if len(gone) != k:
        raise ValueError('verification rows missing in ' + week)
    v['events'] = [e for e in v['events'] if e.get('id') not in ids]
    summary = dict(v['summary'], total=v['summary']['total'] - k)
    for e in gone:
        st = e.get('verification_status') or e.get('status')
        if st not in ('verified', 'announced'):
            raise ValueError('unknown verification status ' + repr(st))
        summary[st] -= 1
    v['summary'] = summary
    S.jdump(d / f'{week}-verification.json', v)
    dec = S.jload(d / f'{week}-decisions.json')
    by = {r['id']: r for r in rows}
    seen = 0
    for row in dec['decisions']:
        r = by.get(row.get('candidate_id'))
        if not r:
            continue
        seen += 1
        row['decision'] = 'excluded'
        row['exclusion_type'] = 'soft'
        row['reasons'] = [r['reason']]
        row['reason_codes'] = ['reservation_unavailable']
        row['primary_reason_code'] = 'reservation_unavailable'
        row['negative_signals'] = ['reservation_unavailable']
        row['evidence'] = [{'url': r['url'], 'kind': 'official_event_page', 'checked_at': CHECKED}]
        fit = row.get('family_fit')
        if isinstance(fit, dict):
            fit['overall'] = fit['grade'] = 'D'
            fit['reason'] = r['reason']
            if isinstance(fit.get('axes'), dict):
                fit['axes']['reservation'] = {'grade': 'D', 'reason': f'事前申込の受付は終了（公式ページの表示、{CHECKED}確認）。'}
        row.pop('override_reason', None)
    if seen != k:
        raise ValueError('decision rows missing in ' + week)
    s = dec['summary']
    codes = dict(s.get('reason_counts') or {})
    codes['reservation_unavailable'] = codes.get('reservation_unavailable', 0) + k
    dec['summary'] = dict(s, published=s['published'] - k, excluded=s['excluded'] + k,
                          soft_excluded=(s.get('soft_excluded') or 0) + k, reason_counts=codes)
    S.jdump(d / f'{week}-decisions.json', dec)
    run = S.jload(d / f'{week}-run.json')
    rs = dict(run['summary'])
    rs.update(published=rs['published'] - k, excluded=rs['excluded'] + k, soft_excluded=(rs.get('soft_excluded') or 0) + k,
              verified=summary['verified'], announced=summary['announced'])
    run['summary'] = rs
    S.jdump(d / f'{week}-run.json', run)
    return k


def build(data_dir):
    d = pathlib.Path(data_dir)
    weeks = {}
    for r in REMOVALS:
        weeks.setdefault(r['week'], []).append(r)
    counts = {wk: _week(d, wk, rows) for wk, rows in weeks.items()}
    m = S.jload(d / 'manifest.json')
    for x in m['weekends']:
        x['count'] -= counts.get(x['sat'], 0)
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': RUN_ID, 'run_type': 'manual_closed_registration_removal', 'status': 'excluded_decisions_recorded', 'as_of_jst': CHECKED,
        'executed_at': GENERATED, 'base_data_production_sha': BASE, 'target_weekends': sorted(weeks),
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': AFTER, 'added_weekly_records': 0,
        'new_event_ids': [], 'excluded_decisions_recorded': REMOVED_IDS,
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': '毎日の事前申込制の確かめ直しで見つけた、定員に達して受付が終わった2件（粕谷児童館 餅つき、上用賀児童館 小松菜とり体験。いずれも2027-01-09開催）を、公式ページで確認し、決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
