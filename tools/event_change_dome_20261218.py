#!/usr/bin/env python3
"""Reflect the official 12/20 cancellations/changes of Tokyo Dome City Cinema Christmas (user-approved in chat 2026-12-18).

Only one existing record changes (time / description / reservation.note); nothing is removed.
Official page: research/2026-11-20-thin-wards/pages/dome_cinema_christmas_20261218.html (fetched 2026-12-18)."""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '0838a103f86c33cdeaa2b9c272794d6ad1f9aaec'   # data-production after lead87 (662 active week records)
RUN_ID = 'event-change-dome-20261218'
GENERATED = '2026-12-18T12:00:00+09:00'
WEEK = '2026-12-19'
SHARD = '2026-12-19-events-lead34-20261121.json'
PAGE = 'dome_cinema_christmas_20261218.html'
CID = 'verified-20261121-bunkyo-dome-cinema-christmas-20261219'
PRIOR = AFTER = 662
QUOTES = [
    '12月20日(日)の映画上映は中止とさせていただきます。',
    '12月20日(日)の焚火・マシュマロ焼き体験は中止とさせていただきます。',
    '12月20日(日)のサンタグリーティングは会場・実施時間・参加方法を以下の通り変更して実施いたします。',
    '会場： ラクーア4階 実施時間（全4回）： ①12:00～13:00 ②13:30～14:30 ③15:00～16:00 ④16:30～17:30 参加方法： 整理券の配布はございません。直接会場へお越しください。',
]
NEW = {
    'time': '12/19：サンタグリーティング12:30・15:30・18:00（各日3回）、焚き火演出とマシュマロ焼き17:00〜21:00。12/20は変更あり（映画上映・焚き火は中止。サンタグリーティングはラクーア4階で12:00・13:30・15:00・16:30の4回、整理券なし）',
    'description': '芝生広場で楽しむ、クリスマスの屋外シネマイベント。12/19は『キャット・イン・ザ・ハット』のフォトスポットや関連映像の上映のほか、名作映画（パディントンなど）の上映、サンタグリーティング（各回先着60組）、焚き火を囲むマシュマロ焼き体験がある。【12/20の変更（公式）】映画上映と焚き火・マシュマロ焼き体験は中止。サンタグリーティングは悪天候のため、会場をラクーア4階に変更し、12:00〜13:00・13:30〜14:30・15:00〜16:00・16:30〜17:30の4回、整理券なしで直接会場へ（店舗で税込2,500円以上の購入が条件）。雨天決行・荒天中止（12/19）。',
    'reservation_note': '12/19のサンタグリーティングは各回30分前に会場で整理券を配布（店舗で2,500円以上の購入が条件）。12/20は整理券の配布なしで、ラクーア4階の会場へ直接（購入条件は同じ）。観覧は予約の記載なし。',
}


def build(data_dir):
    d = pathlib.Path(data_dir)
    rows = S.jload(d / SHARD)
    hit = [r for r in rows if r.get('id') == CID]
    if len(hit) != 1:
        raise ValueError('record not found')
    r = hit[0]
    old_time, old_res = r['time'], dict(r['reservation'])
    r['time'] = NEW['time']
    r['description'] = NEW['description']
    r['reservation']['note'] = NEW['reservation_note']
    S.jdump(d / SHARD, rows)
    URL = r['official_url']
    v = S.jload(d / f'{WEEK}-verification.json')
    vr = [e for e in v['events'] if e.get('id') == CID]
    if len(vr) != 1:
        raise ValueError('verification row missing')
    ch = vr[0].setdefault('field_changes', {})
    why = '公式ページ（2026-12-18取得）で、12/20の映画上映・焚き火の中止とサンタグリーティングの会場・時間・参加方法の変更が案内されたため。'
    ch['time'] = {'from': old_time, 'to': r['time'], 'reason': why, 'source': URL}
    ch['reservation'] = {'from': old_res, 'to': dict(r['reservation']), 'reason': why, 'source': URL}
    S.jdump(d / f'{WEEK}-verification.json', v)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': RUN_ID, 'run_type': 'manual_event_change_reflection', 'status': 'content_change_recorded', 'as_of_jst': '2026-12-18',
        'executed_at': GENERATED, 'base_data_production_sha': BASE, 'target_weekends': [WEEK],
        'prior_active_week_records': PRIOR, 'candidate_active_week_records': AFTER, 'added_weekly_records': 0,
        'new_event_ids': [], 'changed_event_ids': [CID], 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
        'note': '東京ドームシティ Cinema Christmas の12/20の中止・変更（映画上映・焚き火は中止、サンタグリーティングは会場・時間・参加方法を変更）を、公式ページに基づき利用者の承認（2026-12-18）で掲載内容に反映した。掲載は残し、他の記録は変更なし。'})
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', required=True); a = ap.parse_args()
    try: build(a.data_dir)
    except ValueError as e: print('ERROR:', e, file=sys.stderr); sys.exit(1)
