#!/usr/bin/env python3
"""Withdraw the cancelled Umi-no-Mori paper plane event (12/6), user-approved in chat 2026-12-06 (button answer).

The official news page announces cancellation due to the rain forecast. The withdrawal is recorded
as an auditable `excluded` decision with the official URL."""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '70d274888e8526eccd1df80d2f45d7336826bceb'   # data-production after lead62 (1187 active week records)
RUN_ID = 'cancelled-event-removal-20261206'
GENERATED = '2026-12-06T13:00:00+09:00'
WEEK = '2026-12-05'
SHARD = '2026-12-05-events-lead52-20261130.json'
PAGE = 'uminomori_cancel_20261206.html'
URL = 'https://uminomoripark.com/news/%e3%80%9012-6%e3%80%80%e3%80%8c%e3%83%92%e3%82%b3%e3%83%bc%e3%82%ad%e3%82%92%e9%a3%9b%e3%81%b0%e3%81%9d%e3%81%86%ef%bc%81%e3%80%8d%e4%b8%ad%e6%ad%a2%e3%81%ab%e3%81%a4%e3%81%8d%e3%81%be%e3%81%97/'
CID = 'verified-20261206-uminomori-hikoki'
PROGRAMS = {CID: 'ヒコーキを飛ばそう！（海の森公園・12/6）'}
REMOVED_IDS = [CID]
PRIOR, AFTER = 1187, 1186


def reason(cid):
    return '公式のお知らせで、12/6の開催は雨天予報により中止と案内されたため取り下げた。'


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
        if row['ward'] == '江東区':
            row['published_count'] -= k
            row['note'] = (row.get('note') or '') + f' 2026-12-06 中止になった{k}件を取り下げ（決定記録あり）。'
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
        row['exclusion_type'] = 'hard'
        row['hard_exclusion'] = 'cancelled_or_postponed'
        row['reasons'] = [reason(cid)]
        row['reason_codes'] = ['cancelled_or_postponed']
        row['primary_reason_code'] = 'cancelled_or_postponed'
        row['negative_signals'] = ['cancelled_or_postponed']
        row['evidence'] = [{'url': URL, 'kind': 'official_event_page', 'checked_at': '2026-12-06'}]
        fit = row['family_fit']
        fit['overall'] = fit['grade'] = 'D'
        fit['reason'] = reason(cid)
        fit['axes']['reservation'] = {'grade': 'D', 'reason': '開催中止（公式のお知らせ、2026-12-06確認）。'}
        row.pop('override_reason', None)
    if seen != k:
        raise ValueError('decision rows missing')
    s = dec['summary']
    codes = dict(s.get('reason_counts') or {})
    codes['cancelled_or_postponed'] = codes.get('cancelled_or_postponed', 0) + k
    dec['summary'] = dict(s, published=s['published'] - k, excluded=s['excluded'] + k, hard_excluded=s.get('hard_excluded', 0) + k, reason_counts=codes)
    S.jdump(d / f'{WEEK}-decisions.json', dec)
    run = S.jload(d / f'{WEEK}-run.json')
    rs = dict(run['summary'])
    rs.update(published=rs['published'] - k, excluded=rs['excluded'] + k, hard_excluded=rs.get('hard_excluded', 0) + k,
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
        'run_id': RUN_ID, 'run_type': 'manual_cancelled_event_removal', 'status': 'excluded_decisions_recorded', 'as_of_jst': '2026-12-06',
        'executed_at': GENERATED, 'base_data_production_sha': BASE, 'target_weekends': [WEEK],
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': AFTER, 'added_weekly_records': 0,
        'new_event_ids': [], 'excluded_decisions_recorded': REMOVED_IDS,
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': '海の森公園の「ヒコーキを飛ばそう！」（12/6）は公式で中止。利用者の承認により決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
