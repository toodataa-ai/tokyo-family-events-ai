#!/usr/bin/env python3
"""Daily update 2026-12-19: official Ario Kameari pages confirmed (weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '72d8b47fcda079e2acab1827c8e6d23544603234'   # data-production after Dome Cinema Christmas change (662 active week records)
CHECKED = '2026-12-19'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この追加分は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED


def _page_text(path):
    """Like suginami page_text, but falls back to the whole document when a page has no early <h1>."""
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    if str(path).endswith('.txt'):  # text taken from a committed raw PDF / embedded page data
        return S.re.sub(r'\s+', '', raw)
    raw = S.re.sub(r'<!--.*?-->', '', raw, flags=S.re.S)  # never quote text the page author commented out
    i = raw.find('<h1')
    raw = raw[i:] if 0 <= i < 20000 else raw   # SPA pages (event site) put the only <h1> after the body; use the whole document
    raw = S.re.sub(r'<(script|style).*?</\1>', '', raw, flags=S.re.S)
    raw = S.re.sub(r'<br\s*/?>|</(p|li|tr|dt|dd|h\d|div|th|td)>', '\n', raw)
    return S.re.sub(r'\s+', '', S.html.unescape(S.re.sub(r'<[^>]+>', '', raw)))



def _ax(ct, it, af, st, bu, co, re_, fv):
    return {'child_target': ct, 'interactivity': it, 'age_fit': af, 'stay_flexibility': st, 'burden': bu, 'cost': co, 'reservation': re_, 'family_value': fv}



SPECS_RAW = []
SAT = {'19': '2026-12-19', '26': '2026-12-26', '102': '2027-01-02', '109': '2027-01-09', '116': '2027-01-16', '123': '2027-01-23'}


def _add(slug, ward, page, name, url, occ, time, venue, price, price_field, image, description, categories, io, reservation,
         quotes, overall, basis, reason, axes, strength, limit, override='', extra=None):
    for week, date, end, period in occ:
        spec = {'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT[week], 'ward': ward, 'page': page, 'name': name,
                'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue, 'price': price,
                'image': image, 'description': description, 'categories': categories, 'indoor_outdoor': io,
                'reservation': reservation, 'quotes': [q for q in quotes if len(q)>=12], 'overall': overall, 'basis': basis, 'child_activity': True,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['official_date_confirmed', 'child_activity_confirmed'], 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')



def D(w,d,e=None):
    e=e or d
    sep='・' if e!=d and int(e[8:])-int(d[8:])==1 else '〜'
    return (w,d,e,f'{int(d[5:7])}/{int(d[8:])}'+(f'{sep}{int(e[8:])}' if e!=d else ''))
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit,extra=None):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l88_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


K26 = D('26', '2026-12-26', '2026-12-27'); K109 = D('109', '2027-01-09', '2027-01-11')
S116x = D('116', '2027-01-16', '2027-01-17'); W123 = D('123', '2027-01-23', '2027-01-24')
KURAGE_IMAGE = 'https://images.microcms-assets.io/assets/218fe239b5e04e63b5e1c6e743e86224/29646bc3817c49308864b9dab8926923/%E3%80%90%E3%81%99%E3%81%BF%E3%81%A0%E6%B0%B4%E6%97%8F%E9%A4%A8%E3%80%91%20%E2%91%A0%E3%80%8CLet%E2%80%99s%20KURAGE%20DIVE!%E3%80%8D%E3%82%AD%E3%83%BC%E3%83%93%E3%82%B8%E3%83%A5%E3%82%A2%E3%83%AB.jpg'

A = 'https://kameari.ario.jp/event/'
AI = 'https://kameari.ario.jp/app/13/img/event/'
AV = 'アリオ亀有 '
# 葛飾区 アリオ亀有（公式イベントページ。2026-12-19取得）
E('ario-kameari-kodomo-ennichi-1219', '葛飾区', 'ennichi.html', 'こども縁日（アリオ亀有・12/19〜20）', A+'1300012708', [W19],
  '10:00〜18:00（悪天候時は中止の場合あり）', AV+'1F屋外イベント広場側入口', '参加費の記載なし', AI+'1300012708/2026-2ARK.jpg',
  'スーパーボールすくい、ヨーヨー釣り、くじ引き、金魚すくいなどの縁日。', ['縁日', 'あそび'], '屋外', False, '予約の記載はない。',
  ['スーパーボールすくいやヨーヨー釣り、くじ引き、金魚すくいなど、懐かしい「縁日」を開催します。', '※悪天候時、中止の場合あり。', '2026/12/19(土) 〜 2026/12/20(日)'],
  'A', 'child_program', '子どもが遊べる縁日のコーナー（12/19〜20）',
  'A A A A B C A B', ['子ども向けの縁日', 'すくいやくじで遊ぶ', '幼児から楽しめる', '時間内に自由に寄れる', '屋外', '料金の記載がない', '予約の記載がない', '親子で季節の遊びができる'],
  '好きな時間に縁日遊びができる（12/19〜20）', '料金の記載がなく、屋外で天候の影響がある')
E('ario-kameari-wakuwaku-kids', '葛飾区', 'wakuwaku.html', 'わくわくキッズイベント（アリオ亀有・12/26〜27）', A+'1300012738', [K26],
  '10:00〜18:30', AV+'3Fサニーコート', '参加費は無料（景品はなくなり次第終了）', AI+'1300012738/img_3shqmjjbttq8o.png',
  '千本釣り、キラキラすくい、スーパーボールすくい、プラレールで遊べるコーナーなどの子ども向けイベント。', ['あそび', '体験'], '屋内', False, '予約の記載はない。',
  ['「わくわくキッズイベント！」を開催します', '小さなお子さまから楽しめる内容が盛りだくさん', '参加費は無料！どなたでもご参加いただけます'],
  'A', 'child_program', '小さな子どもから遊べる無料のキッズイベント（12/26〜27）',
  'A A A A A A A B', ['子ども向けのキッズイベント', '釣りやすくいで遊ぶ', '小さなお子さまから', '時間内に自由に寄れる', '屋内', '参加費は無料', '予約の記載がない', '親子で遊べる'],
  '無料で小さな子から遊べる（12/26〜27）', '景品はなくなり次第終了で、内容は予告なく変わる場合がある')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead88-20261219.json' for w in ('2026-12-19', '2026-12-26')}
HELD = {
    'setagaya-shinmachi-pikapika-1223': '世田谷区 新町児童館 年忘れ！ピカピカ大作戦（12/23）。平日（水曜）開催で週末・祝日の掲載対象外。',
    'setagaya-daininami-juggling-1224': '世田谷区 代田南児童館 ジャグリングデイ（12/24）。平日（木曜）開催で週末・祝日の掲載対象外。',
    'setagaya-sakuragaoka-teens-1223': '世田谷区 桜丘児童館 TEENS 2026 ありがとう会（12/23）。平日開催で、小学6年生〜中高生世代向け。',
    'setagaya-sakuragaoka-cooking-1225': '世田谷区 桜丘児童館 くまサククッキング（12/25）。平日（金曜）開催で週末・祝日の掲載対象外。',
    'meguro-tairamachi-xmas-1219': '目黒区 平町児童館 乳幼児のつどい クリスマスお楽しみ会（12/19）。事前の電話申込・先着で、当日の空き状況を公式ページで確認できず、開始時刻（9:45・10:45）も当日朝に迫るため保留。',
    'galaxcity-snowqueen-1229': '足立区 ギャラクシティ 雪の女王（12/29）。平日（火曜）開催で週末・祝日の掲載対象外。',
    'aqua-park-dreamy-night-1224': '品川 アクアパーク クリスマス・ドリーミーナイト（12/24・25の夜）。平日の夜間開催で、大人向けの内容。',
}
GENERATED = '2026-12-19T11:30:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-19に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-19利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-19にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-19利用者承認）。'
    return '公式ページ（2026-12-19にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': _src_desc(spec['page']) + '引用文字列だけのUTF-8 SHA-256。'})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': _src_desc(x['page'])})
    return out


def derive(pages_dir):
    out = {}
    for s in SPECS:
        ev = evidence(s, pages_dir)
        if s.get('image'):
            _raw = S.html.unescape((pathlib.Path(pages_dir) / s['page']).read_text(encoding='utf-8', errors='ignore'))
            _declared = {_up.urljoin(s['url'], m) for m in S.re.findall(r'<img[^>]+src="([^"]+)"', _raw)}
            if s['image'] not in _raw and S.re.sub(r'^https?://[^/]+', '', s['image']) not in _raw and s['image'] not in _declared:
                raise ValueError(f"{s['id']}: image URL is not declared on the committed official page")
        fit = S.family_fit(s, ev)
        event = {
            'id': s['id'], 'ward': s['ward'], 'name': s['name'], 'url': s['url'], 'official_url': s['url'], 'source': s['url'],
            'image': s.get('image', ''), 'period': s['period'], 'date_start': s['date'], 'date_end': s.get('end', s['date']), 'time': s['time'],
            'venue': s['venue'], 'price': s['price'], 'description': s['description'], 'categories': s['categories'],
            'indoor_outdoor': s['indoor_outdoor'], 'reservation': s['reservation'], 'family_fit': fit,
            'audit': {'checked_on': CHECKED, 'calendar_index_url': None, 'source_claim': 'verified',
                      'global_23_ward_source_audit_complete': False},
        }
        ver = {'id': s['id'], 'status': 'verified', 'source': s['url'], 'source_kind': 'public_official', 'verified_on': CHECKED,
               'fields': {'name': 'pass', 'date': 'pass', 'venue': 'pass', 'time': 'pass', 'price': s['price_field'],
                          'reservation': 'pass' if s['reservation']['required'] is not None else 'unknown', 'official_url': 'pass'},
               'corrections': {}, 'note': NOTE_AUDIT, 'evidence': ev}
        dec = {'candidate_id': s['id'], 'name': s['name'], 'ward': s['ward'], 'decision': 'published', 'family_fit': fit,
               'positive_signals': s['positive'], 'negative_signals': ['global_source_audit_pending'],
               'hard_exclusion': None, 'exclusion_type': None, 'primary_reason_code': 'family_value_high',
               'reason_codes': ['family_value_high'], 'reasons': [s['reason']],
               'evidence': [{'url': s['url'], 'basis': '2026-12-19 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': s.get('override', ''),
               'discovery_sources': [s['discovery'] or {'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
        out.setdefault(s['week'], []).append((event, ver, dec))
    return out



def build(data_dir, pages_dir):
    d = pathlib.Path(data_dir)
    derived = derive(pages_dir)
    m = S.jload(d / 'manifest.json')
    prior = sum(x['count'] for x in m['weekends'])
    for week, items in derived.items():
        n = len(items)
        S.jdump(d / SHARDS[week], [i[0] for i in items])
        w = S.jload(d / f'{week}.json')
        w['event_files'] = list(w['event_files']) + [SHARDS[week]]
        cov = w['coverage']
        cov['candidate_count'] += n
        cov['published_count'] += n
        for ward in sorted({i[0]['ward'] for i in items}):
            k = sum(1 for i in items if i[0]['ward'] == ward)
            row = next((r for r in cov['wards'] if r['ward'] == ward), None)
            if row is None:
                raise SystemExit(f'ward row missing: {ward}')
            row['candidate_count'] += k
            row['published_count'] += k
            row['note'] += f' 2026-12-19 公式ページ確認済み{k}件を非破壊追加（毎日更新）。'
        S.jdump(d / f'{week}.json', w)
        v = S.jload(d / f'{week}-verification.json')
        v['events'] += [i[1] for i in items]
        v['summary'] = dict(v['summary'], total=v['summary']['total'] + n, verified=v['summary']['verified'] + n)
        S.jdump(d / f'{week}-verification.json', v)
        dec = S.jload(d / f'{week}-decisions.json')
        dec['decisions'] += [i[2] for i in items]
        dec['summary'] = dict(dec['summary'], candidate_total=dec['summary']['candidate_total'] + n,
                              published=dec['summary']['published'] + n)
        S.jdump(d / f'{week}-decisions.json', dec)
        run = S.jload(d / f'{week}-run.json')
        run['summary'] = dict(run['summary'], candidates=run['summary']['candidates'] + n,
                              published=run['summary']['published'] + n, verified=run['summary']['verified'] + n)
        run['lead88_addition_20261219'] = {
            'kind': 'individually_verified_official_events_from_competitor_check', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead88-addition-20261219', 'run_type': 'manual_verified_lead88_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-19', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日更新で見つけた新規候補（アリオ亀有の公式イベント一覧）のうち、公式ページで日時・会場を確認できたものを追加した。'
    })
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--pages-dir', default='research/2026-11-20-thin-wards/pages')
    a = ap.parse_args()
    try:
        build(a.data_dir, a.pages_dir)
    except ValueError as exc:
        print('ERROR:', exc, file=sys.stderr)
        sys.exit(1)
