#!/usr/bin/env python3
"""Withdraw 4 listings whose registration closed (2026-12-24).

Standing user rule (2026-12-05, RUNBOOK 3.72): a listing whose official page shows the application is closed
may be withdrawn without asking, with a removal-ledger entry, an `excluded` decision and an omitted-list row.
The user also confirmed the 海の森学校 case in chat on 2026-12-24 (they found it closed while making the Canva draft).

Each withdrawal is backed by the saved official page (research/2026-11-20-thin-wards/pages/cl24_*.html):
- 海の森学校 12/27: 「定員に達したため申込を締め切りました」
- 多摩科技 実験教室 12/26: 「申込締切：12/20（日）」
- IMAGINUS サイエンスエッジ 1/11: 「申し込み期間 2026年12月1日から 2026年12月22日まで」
- 花とみどりの学習館 野鳥 1/16: 「申込期間 12月1日（火曜日）から12月17日（木曜日）まで」
"""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '271208d31dd8e6c820e133382835ff98d0696953'   # data-production after lead99 (950 active week records)
RUN_ID = 'closed-registration-removal-20261224'
GENERATED = '2026-12-24T16:30:00+09:00'
CHECKED = '2026-12-24'
PRIOR, AFTER = 950, 946

REMOVALS = [
    dict(week='2026-12-26', shard='2026-12-26-events-lead66-20261209.json', id='verified-20261227-uminomori-gakko-newyear-wreath',
         ward='江東区', date='2026-12-27', title='海の森学校 お正月リース作り（海の森公園）', page='cl24_uminomori.html',
         url='https://uminomoripark.com/event/%e6%b5%b7%e3%81%ae%e6%a3%ae%e5%ad%a6%e6%a0%a1%ef%bc%8812%e6%9c%8827%e6%97%a5%ef%bc%89',
         proof=r'定員に達したため申込を締め切りました',
         reason='公式ページの申込み方法の欄が「定員に達したため申込を締め切りました」となったため取り下げた。'),
    dict(week='2026-12-26', shard='2026-12-26-events-lead71-20261212.json', id='verified-20261226-koganei-tamakagi-nitrogen-experiment-1226',
         ward='小金井市', date='2026-12-26', title='親子で楽しむ 多摩科技実験教室「液体窒素の実験」（都立多摩科学技術高校）', page='cl24_tamakagi.html',
         url='https://kodomo-smile.metro.tokyo.lg.jp/events/4321',
         proof=r'申込締切[:：]12/20',
         reason='公式ページの申込締切（12/20）を過ぎ、抽選結果も12/21に通知済みのため取り下げた。'),
    dict(week='2027-01-09', shard='2027-01-09-events-lead70-20261211.json', id='verified-20270111-suginami-imaginus-science-edge-kurage',
         ward='杉並区', date='2027-01-11', title='IMAGINUS サイエンスエッジ「クラゲのスノードームを作って考えよう！」', page='cl24_kurage.html',
         url='https://www.city.suginami.tokyo.jp/s113/event/29461.html',
         proof=r'申し込み期間2026年12月1日から2026年12月22日まで',
         reason='公式ページの申し込み期間（2026年12月1日から12月22日まで、抽選）を過ぎたため取り下げた。'),
    dict(week='2027-01-16', shard='2027-01-16-events-lead70-20261211.json', id='verified-20270116-meguro-hanatomidori-yacho',
         ward='目黒区', date='2027-01-16', title='花とみどりの学習館「目黒川の野鳥について知ろう！」', page='cl24_yacho.html',
         url='https://www.city.meguro.tokyo.jp/douro/event/meguroyatyou.html',
         proof=r'申込期間12月1日（火曜日）から12月17日（木曜日）まで',
         reason='公式ページの申込期間（12月1日から12月17日まで、抽選）を過ぎたため取り下げた。'),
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
        'note': '申込の受付が終わった4件（海の森学校 お正月リース作り〈定員到達で締切〉、多摩科技 実験教室、IMAGINUS サイエンスエッジ、花とみどりの学習館 野鳥〈いずれも申込期間が終了〉）を、公式ページで確認し、決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
