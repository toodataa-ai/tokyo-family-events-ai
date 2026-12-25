#!/usr/bin/env python3
"""Withdraw 9 listings whose registration closed or whose application period ended (2026-12-25).

Standing user rule (2026-12-05, RUNBOOK 3.72 / 3.111): a listing whose official page shows the application is closed,
or whose application period/deadline has passed, may be withdrawn without asking, with a removal-ledger entry,
an `excluded` decision and an omitted-list row. Found by the daily re-check of reservation-required listings.
Each withdrawal is backed by the saved official page (research/2026-11-20-thin-wards/pages/cl25_*.html).
"""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'c59db0a79379aea9d7382b10058c12e562b99737'   # data-production after closed-registration-removal-20261224 (946 active week records)
RUN_ID = 'closed-registration-removal-20261225'
GENERATED = '2026-12-25T20:30:00+09:00'
CHECKED = '2026-12-25'
PRIOR, AFTER = 946, 937
W1 = '2026-12-26'

REMOVALS = [
    dict(week=W1, shard='2026-12-26-events-lead65-20261208.json', id='verified-20261226-galaxcity-sound-space-memory', ward='足立区', date='2026-12-26',
         title='あの夏の音、宇宙の記憶（ギャラクシティ）', page='cl25_galaxcity.html', url='https://www.galaxcity.jp/future-creation-hall/event/20261226-009319.html',
         proof=r'定員に達しました。キャンセル待ちも受付終了です',
         reason='公式ページに「受付終了」「定員に達しました。キャンセル待ちも受付終了です」と表示されたため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead44-20261123.json', id='verified-20261226-shibuya-hachilabo-light-planet-2026', ward='渋谷区', date='2026-12-26',
         title='【ワークショップ】算数と光の実験で惑星のナゾを解き明かせ！（ハチラボ）', page='cl25_hachilabo.html', url='https://shibu-cul.jp/event/53568#planet',
         proof=r'募集期間：12月2日（水）0:00～12月9日（水）23:59＜抽選＞●当落連絡：12月12日（土）',
         reason='公式ページの募集期間（12月2日から12月9日まで、抽選）を過ぎたため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead44-20261123.json', id='verified-20261227-shibuya-hachilabo-coin-bank-2026', ward='渋谷区', date='2026-12-27',
         title='【ワークショップ】コインが消える貯金箱（ハチラボ）', page='cl25_hachilabo.html', url='https://shibu-cul.jp/event/53568#coin-bank',
         proof=r'募集期間：12月2日（水）0:00～12月9日（水）23:59＜抽選＞●当落連絡：12月12日（土）',
         reason='公式ページの募集期間（12月2日から12月9日まで、抽選）を過ぎたため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead45-20261125.json', id='verified-20261226-soshigaya-wakuwaku-shokudo-2026', ward='世田谷区', date='2026-12-26',
         title='祖師谷児童館 子ども夢プロジェクト「夢のわくわく食堂」', page='cl25_soshigaya.html', url='https://www.city.setagaya.lg.jp/03080/37093.html',
         proof=r'申込受付】12月5日（土曜日）午後3時から12月19日（土曜日）まで',
         reason='公式ページの申込受付期間（12月5日から12月19日まで）を過ぎたため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead46-20261126.json', id='verified-20261226-kasuya-teens-takopa-2026', ward='世田谷区', date='2026-12-26',
         title='粕谷児童館 TEENSプロジェクト「たこパ×チョコパで年忘れ！」', page='cl25_kasuya.html', url='https://www.city.setagaya.lg.jp/03085/36997.html',
         proof=r'申し込み方法12月5日（土曜日）～12月24日（木曜日）',
         reason='公式ページの申込期間（12月5日から12月24日まで）を過ぎたため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead47-20261127.json', id='verified-20261226-setagaya-kamimachi-paopao-2026', ward='世田谷区', date='2026-12-26',
         title='上町児童館 年末パオパオ～ン大お楽しみ会', page='cl25_kamimachi.html', url='https://www.city.setagaya.lg.jp/03065/36882.html',
         proof=r'申込期間：2026年12月05日から2026年12月19日',
         reason='公式ページの申込期間（12月5日から12月19日まで）を過ぎたため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead47-20261127.json', id='verified-20261226-chofu-shimekazari-2026', ward='調布市', date='2026-12-26',
         title='子どもはくぶつかん「正月のしめ飾りを作ろう」', page='cl25_chofu.html', url='https://www.city.chofu.lg.jp/100200/p073195.html',
         proof=r'11月27日.金曜日.から12月11日.金曜日.までLogoフォームにて受付',
         reason='公式ページの申込期間（11月27日から12月11日まで、多数の場合は抽選）を過ぎ、当落連絡も12月16日までに済んでいるため取り下げた。'),
    dict(week=W1, shard='2026-12-26-events-lead95-20261222.json', id='verified-20261227-c195-041', ward='武蔵野市', date='2026-12-27',
         title='冬のキッズケーキ教室（吉祥寺エクセルホテル東急 親子ケーキづくり）', page='cl25_cake.html', url='https://prtimes.jp/main/html/rd/p/000004390.000005113.html',
         proof=r'ご予約は12月21日.月.または、定員になり次第締め切らせていただきます',
         reason='主催者名義のプレスリリースの予約締切（12月21日）を過ぎたため取り下げた。'),
    dict(week='2027-01-16', shard='2027-01-16-events-lead73-20261213.json', id='verified-20270117-ota-senzoku-birdwatching', ward='大田区', date='2027-01-17',
         title='自然観察会 洗足池 冬のバードウォッチング', page='cl25_senzoku.html',
         url='https://www.city.ota.tokyo.jp/seikatsu/sumaimachinami/kankyou/hogo/shizennkansatsukai.html',
         proof=r'申込期限令和８年12月24日（木曜日）必着',
         reason='公式ページの申込期限（令和8年12月24日必着）を過ぎたため取り下げた。'),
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
        'note': '毎日の事前申込制の確かめ直しで見つけた、申込の受付が終わった9件（ギャラクシティ〈定員到達〉、ハチラボ2件・祖師谷・粕谷・上町の各児童館・調布市郷土博物館・キッズケーキ教室・洗足池バードウォッチング〈いずれも申込期間・締切が終了〉）を、公式ページで確認し、決定記録（excluded・理由・公式URL）付きで公開リストから取り下げた。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
