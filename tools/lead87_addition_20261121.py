#!/usr/bin/env python3
"""Daily update 2026-12-17 (lead87): withdraw the Kasuya children's centre winter concert (12/26) whose official page shows 受付終了.

Authority: user instruction of 2026-12-05 (scheduled-task prompt) - records whose official page shows 受付終了 may be withdrawn without further confirmation.
The withdrawal is recorded as an auditable excluded decision with the official URL. No new records are added."""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '86a7f9c30a96d6bde1118441cb19b1de5fc08cb5'   # data-production after lead86 (663 active week records)
RUN_ID = 'lead87-addition-20261217'
GENERATED = '2026-12-17T12:00:00+09:00'
WEEK = '2026-12-26'
SHARD = '2026-12-26-events-lead46-20261126.json'
PAGE = 'l87_kasuya_closed.html'
URL = 'https://www.city.setagaya.lg.jp/03085/36964.html'
CID = 'verified-20261226-kasuya-winter-concert-2026'
PROGRAMS = {CID: '粕谷児童館 ウィンターホリデーコンサート（東京交響楽団メンバー）'}
REMOVED_IDS = [CID]
PRIOR, AFTER = 663, 662


def reason(cid):
    return '公式ページで12/26のコンサートが「定員に達したため受付を終了しました」と表示されたため取り下げた（利用者指定の受付終了の取り下げ）。'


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
        if row['ward'] == '世田谷区':
            row['published_count'] -= k
            row['note'] = (row.get('note') or '') + f' 2026-12-17 申込受付が終了した{k}件を取り下げ（決定記録あり）。'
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
        row['evidence'] = [{'url': URL, 'kind': 'official_event_page', 'checked_at': '2026-12-17'}]
        fit = row['family_fit']
        fit['overall'] = fit['grade'] = 'D'
        fit['reason'] = reason(cid)
        fit['axes']['reservation'] = {'grade': 'D', 'reason': '事前申込の受付は終了（公式ページの表示、2026-12-17確認）。'}
        row.pop('override_reason', None)
    if seen != k:
        raise ValueError('decision rows missing')
    s = dec['summary']
    codes = dict(s.get('reason_counts') or {})
    codes['reservation_unavailable'] = codes.get('reservation_unavailable', 0) + k
    dec['summary'] = dict(s, published=s['published'] - k, excluded=s['excluded'] + k, soft_excluded=(s.get('soft_excluded') or 0) + k, reason_counts=codes)
    S.jdump(d / f'{WEEK}-decisions.json', dec)
    run = S.jload(d / f'{WEEK}-run.json')
    rs = dict(run['summary'])
    rs.update(published=rs['published'] - k, excluded=rs['excluded'] + k, soft_excluded=(rs.get('soft_excluded') or 0) + k,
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
        'run_id': RUN_ID, 'run_type': 'manual_verified_lead87_addition', 'status': 'excluded_decisions_recorded', 'as_of_jst': '2026-12-17',
        'executed_at': GENERATED, 'base_data_production_sha': BASE, 'target_weekends': [WEEK],
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': AFTER, 'added_weekly_records': 0,
        'new_event_ids': [], 'excluded_decisions_recorded': REMOVED_IDS,
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': '世田谷区の粕谷児童館ウィンターホリデーコンサート（12/26）は公式ページで定員到達により受付終了。利用者指定（2026-12-05）により決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
