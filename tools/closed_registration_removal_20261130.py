#!/usr/bin/env python3
"""Withdraw 5 Chiyoda disaster-festival lottery listings whose registration closed (user-approved in chat, 2026-11-30).

The official page shows 受付終了 for all five advance-lottery programmes (application period 11/9-11/29).
The same-day walk-in booth listing stays published. Each withdrawal is recorded as an auditable
`excluded` decision with the official URL."""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'aaf9f0fcf73c80be45d0ddf93eea840119bdbf41'   # data-production after lead52 (1052 active week records)
RUN_ID = 'closed-registration-removal-20261130'
GENERATED = '2026-11-30T12:56:01+09:00'
WEEK = '2026-12-12'
SHARD = '2026-12-12-events-non-tamemap-next-20261114.json'
PAGE = 'chiyoda_closed_20261130.html'
URL = 'https://www.chiyoda-bosai.tokyo/'
KEPT = 'next-primary-20261213-chiyoda-bosai-booths'
# removed id -> programme heading on the official page
PROGRAMS = {
    'next-primary-20261213-chiyoda-bosai-vr': 'VR防災体験車 乗車体験',
    'next-primary-20261213-chiyoda-bosai-ladder': 'はしご車 乗車体験',
    'next-primary-20261213-chiyoda-bosai-horse': '警視庁騎馬隊 乗馬体験',
    'next-primary-20261213-chiyoda-bosai-baby': 'ベビーキッズ防災講座',
    'next-primary-20261213-chiyoda-bosai-attraction': '映像で体感！防災アトラクション',
}
REMOVED_IDS = sorted(PROGRAMS)
RESIDENT = {i for i in PROGRAMS if not i.endswith('attraction')}
PRIOR, AFTER = 1052, 1047


def reason(cid):
    r = f'公式ページで「{PROGRAMS[cid]}」の事前申込（受付期間11/9〜11/29・抽選）が「受付終了」と表示されたため取り下げた。'
    if cid in RESIDENT:
        r += '申込条件が千代田区内在住に限られる点も、住民限定を載せない方針の対象。'
    return r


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
        if row['ward'] == '千代田区':
            row['published_count'] -= k
            row['note'] = (row.get('note') or '') + f' 2026-11-30 申込受付が終了した事前抽選{k}件を取り下げ（決定記録あり）。'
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
        row['evidence'] = [{'url': URL, 'kind': 'official_event_page', 'checked_at': '2026-11-30'}]
        fit = row['family_fit']
        fit['overall'] = fit['grade'] = 'D'
        fit['reason'] = reason(cid)
        fit['axes']['reservation'] = {'grade': 'D', 'reason': '事前申込の受付は終了（公式ページの表示、2026-11-30確認）。'}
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
        'run_id': RUN_ID, 'run_type': 'manual_closed_registration_removal', 'status': 'excluded_decisions_recorded', 'as_of_jst': '2026-11-30',
        'executed_at': GENERATED, 'base_data_production_sha': BASE, 'target_weekends': [WEEK],
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': AFTER, 'added_weekly_records': 0,
        'new_event_ids': [], 'excluded_decisions_recorded': REMOVED_IDS,
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': '千代田区防災フェスタの事前抽選5件は公式ページで受付終了。利用者の承認により決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。当日参加の防災ブースは掲載を継続。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
