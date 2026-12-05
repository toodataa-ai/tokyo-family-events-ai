#!/usr/bin/env python3
"""Withdraw the Ota City bicycle class (12/12) whose registration closed (user-approved in chat, 2026-12-05).

The official page shows 受付終了 for round 7 (application period 11/26-12/3). The withdrawal is recorded
as an auditable `excluded` decision with the official URL."""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '86ba2093ef8e1e36ff9c0ba8a5016535085f0c55'   # data-production after lead61 (1177 active week records)
RUN_ID = 'closed-registration-removal-20261205'
GENERATED = '2026-12-05T13:29:36+09:00'
WEEK = '2026-12-12'
SHARD = '2026-12-12-events-current-verified.json'
PAGE = 'ota_bicycle_closed_20261205.html'
URL = 'https://www.city.ota.tokyo.jp/seikatsu/sumaimachinami/kotsuanzen/event/oyakojitensha.html'
CID = 'verified-20261212-ota-bicycle'
PROGRAMS = {CID: '親子で学ぶはじめての自転車教室（第7回）'}
REMOVED_IDS = [CID]
PRIOR, AFTER = 1177, 1176


def reason(cid):
    return '公式ページで第7回の申込（11/26〜12/3、先着順）が「受付終了」と表示されたため取り下げた。申込条件が大田区内在住に限られる点も、住民限定を載せない方針の対象。'


def build(data_dir):
    d = pathlib.Path(data_dir)
    k = len(PROGRAMS)
    rows = S.jload(d / SHARD)
    if not set(PROGRAMS) <= {r.get('id') for r in rows}:
        raise ValueError('record not found in ' + SHARD)
    S.jdump(d / SHARD, [r for r in rows if r.get('id') not in PROGRAMS])
    w = S.jload(d / f'{WEEK}.json')
    c = w['coverage']
    c['published_count'] -= k
    c['excluded_count'] = (c.get('excluded_count') or 0) + k
    for row in c['wards']:
        if row['ward'] == '大田区':
            row['published_count'] -= k
            row['note'] = (row.get('note') or '') + f' 2026-12-05 申込受付が終了した{k}件を取り下げ（決定記録あり）。'
    S.jdump(d / f'{WEEK}.json', w)
    v = S.jload(d / f'{WEEK}-verification.json')
    gone = [e for e in v['events'] if e.get('id') in PROGRAMS]
    if len(gone) != k:
        raise ValueError('verification rows missing')
    v['events'] = [e for e in v['events'] if e.get('id') not in PROGRAMS]
    summary = dict(v['summary'], total=v['summary']['total'] - k)
    for e in gone:
        st = e.get('verification_status') or e.get('status')
        if st not in ('verified', 'announced'):
            raise ValueError('unknown verification status ' + repr(st))
        summary[st] -= 1
    v['summary'] = summary
    S.jdump(d / f'{WEEK}-verification.json', v)
    dec = S.jload(d / f'{WEEK}-decisions.json')
    seen = 0
    for row in dec['decisions']:
        cid = row.get('candidate_id')
        if cid not in PROGRAMS:
            continue
        seen += 1
        row['decision'] = 'excluded'
        row['exclusion_type'] = 'soft'
        row['reasons'] = [reason(cid)]
        row['reason_codes'] = ['reservation_unavailable']
        row['primary_reason_code'] = 'reservation_unavailable'
        row['negative_signals'] = ['reservation_unavailable']
        row['evidence'] = [{'url': URL, 'kind': 'official_event_page', 'checked_at': '2026-12-05'}]
        fit = row['family_fit']
        fit['overall'] = fit['grade'] = 'D'
        fit['reason'] = reason(cid)
        fit['axes']['reservation'] = {'grade': 'D', 'reason': '事前申込の受付は終了（公式ページの表示、2026-12-05確認）。'}
        row.pop('override_reason', None)
    if seen != k:
        raise ValueError('decision rows missing')
    s = dec['summary']
    codes = dict(s.get('reason_counts') or {})
    codes['reservation_unavailable'] = codes.get('reservation_unavailable', 0) + k
    dec['summary'] = dict(s, published=s['published'] - k, excluded=s['excluded'] + k, soft_excluded=s['soft_excluded'] + k, reason_counts=codes)
    S.jdump(d / f'{WEEK}-decisions.json', dec)
    run = S.jload(d / f'{WEEK}-run.json')
    rs = dict(run['summary'])
    rs.update(published=rs['published'] - k, excluded=rs['excluded'] + k, soft_excluded=rs['soft_excluded'] + k,
              verified=summary['verified'], announced=summary['announced'])
    run['summary'] = rs
    S.jdump(d / f'{WEEK}-run.json', run)
    m = S.jload(d / 'manifest.json')
    for x in m['weekends']:
        if x['sat'] == WEEK:
            x['count'] -= k
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': RUN_ID, 'run_type': 'manual_closed_registration_removal', 'status': 'excluded_decisions_recorded', 'as_of_jst': '2026-12-05',
        'executed_at': GENERATED, 'base_data_production_sha': BASE, 'target_weekends': [WEEK],
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': AFTER, 'added_weekly_records': 0,
        'new_event_ids': [], 'excluded_decisions_recorded': REMOVED_IDS,
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': '大田区の自転車教室（第7回）は公式ページで受付終了。利用者の承認により決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
