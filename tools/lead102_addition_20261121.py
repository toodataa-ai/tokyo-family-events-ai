#!/usr/bin/env python3
"""Competitor check #206, remaining items listed unconditionally (user instruction 2026-12-29 JST): no official confirmation.

Each record quotes its own line of the Issue #206 body (committed unchanged as research/2026-11-20-thin-wards/pages/l206_issue206.txt).
source_kind is 'competitor_listing' (shown as 確認済み, not 公式確認). The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'a966d9f65831ff437a3083e5b6f4101e575c96d8'   # data-production after v1.96 withdrawal
CHECKED = '2026-12-29'
AXES = S.AXES
NOTE_AUDIT = '競合チェックIssue #206の掲載内容をそのまま載せた（2026-12-16 利用者指定：競合・前年チェックは無条件で載せ、公式確認も省く）。公式ページでの確認はしていない。'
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
SAT = {'26': '2026-12-26', '102': '2027-01-02', '109': '2027-01-09', '116': '2027-01-16', '123': '2027-01-23', '130': '2027-01-30'}


def _add(slug, ward, page, name, url, occ, time, venue, price, price_field, image, description, categories, io, reservation,
         quotes, overall, basis, reason, axes, strength, limit, override='', extra=None):
    for week, date, end, period in occ:
        spec = {'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT[week], 'ward': ward, 'page': page, 'name': name,
                'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue, 'price': price,
                'image': image, 'description': description, 'categories': categories, 'indoor_outdoor': io,
                'reservation': reservation, 'quotes': [q for q in quotes if len(q)>=12], 'overall': overall, 'basis': basis, 'child_activity': False,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['competitor_listed_family_event'], 'extra': extra or [], 'discovery': None,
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
        _add(slug=slug,ward=ward,page=f'l206_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if ('記載なし' in price or '未確認' in price) else 'pass'),image=img,description=desc,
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



ISSUE = pathlib.Path(__file__).resolve().parent.parent / 'research/2026-11-20-thin-wards/pages/l206_issue206.txt'
WEEKENDS = {'126': ('2027-01-01',), '102': ('2027-01-02', '2027-01-03'),
            '109': ('2027-01-09', '2027-01-10', '2027-01-11'), '116': ('2027-01-16', '2027-01-17'), '123': ('2027-01-23', '2027-01-24'), '130': ('2027-01-30', '2027-01-31')}
WKEY = {'126': '26'}   # 元日は12/26の週のレコード（既存の運用と同じ）
# n -> (ranges, closed days). 範囲は (開始, 終了) の組。2026-12-29時点で枠内の土日祝（元日・1/11を含む）だけを使う。
Y = '2026-'; Z = '2027-'
def R(*pairs): return list(pairs)
DATES = {
 4: ([(Z+'01-01', Z+'01-04')], []),
 6: ([(Y+'12-29', Z+'01-18')], [Z+'01-01', Z+'01-02']),
 8: ([(Z+'01-02', Z+'01-03')], []),
 12: ([(Z+'01-02', Z+'01-03')], []),
 13: ([(Z+'01-02', Z+'01-02')], []),
 14: ([(Z+'01-02', Z+'01-03')], []),
 18: ([(Z+'01-02', Z+'01-03')], []),
 22: ([(Z+'01-03', Z+'01-03')], []),
 23: ([(Z+'01-03', Z+'01-04')], []),
 24: ([(Z+'01-02', Z+'01-02')], []),
 25: ([(Z+'01-01', Z+'01-03')], []),
 26: ([(Z+'01-02', Z+'01-03')], []),
 27: ([(Z+'01-02', Z+'01-11')], []),
 29: ([(Z+'01-01', Z+'01-03')], []),
 31: ([(Z+'01-02', Z+'01-02')], []),
 32: ([(Z+'01-02', Z+'01-03')], []),
 37: ([(Z+'01-02', Z+'01-03')], []),
 38: ([(Z+'01-01', Z+'01-03')], []),
 39: ([(Z+'01-01', Z+'01-15')], []),
 40: ([(Z+'01-01', Z+'01-01')], []),
 41: ([(Z+'01-01', Z+'01-01')], []),
 44: ([(Z+'01-01', Z+'01-04')], []),
 46: ([(Z+'01-02', Z+'01-04')], []),
 51: ([(Y+'12-29', Z+'01-24')], []),
 52: ([(Y+'12-29', Z+'01-11')], []),
 53: ([(Z+'01-01', Z+'01-02')], []),
 54: ([(Z+'01-01', Z+'01-02')], []),
 55: ([(Z+'01-02', Z+'01-03')], []),
 57: ([(Z+'01-02', Z+'01-03')], []),
 58: ([(Z+'01-02', Z+'01-31')], []),
 60: ([(Z+'01-02', Z+'01-17')], []),
 61: ([(Z+'01-02', Z+'01-24')], []),
 62: ([(Z+'01-02', Z+'01-17')], []),
 63: ([(Z+'01-03', Z+'01-11')], []),
 69: ([(Y+'12-31', Z+'01-01')], []),
 74: ([(Z+'01-01', Z+'01-01')], []),
 76: ([(Z+'01-01', Z+'01-03')], []),
 77: ([(Z+'01-01', Z+'01-10')], []),
 79: ([(Z+'01-02', Z+'01-02')], []),
 83: ([(Z+'01-01', Z+'01-04')], []),
 84: ([(Y+'12-28', Z+'01-24')], [Z+'01-01']),
 85: ([(Y+'12-26', Z+'02-03')], []),
 87: ([(Z+'01-03', Z+'01-03')], []),
}
WARD_OVERRIDE = {62: '港区'}
CATS = [('イルミ', 'イルミネーション'), ('ポップアップ', 'ポップアップ'), ('POP', 'ポップアップ'), ('ワークショップ', 'ワークショップ'), ('体験', '体験'),
        ('ショー', 'ショー'), ('コンサート', '音楽'), ('展', '展示'), ('マルシェ', 'マルシェ'), ('マーケット', 'マーケット'), ('餅つき', '伝統行事'),
        ('もちつき', '伝統行事'), ('グリーティング', 'グリーティング'), ('いちご', 'いちご狩り')]

def _range_days(ranges, closed):
    days = set()
    for s, e in ranges:
        for w, ds in WEEKENDS.items():
            for d in ds:
                if s <= d <= e and d not in closed:
                    days.add((w, d))
    return sorted(days, key=lambda x: x[1])

def _occs(ranges, closed):
    out = []
    groups = {}
    for w, d in _range_days(ranges, closed):
        groups.setdefault(w, []).append(d)
    for w, ds in groups.items():
        out.append(D(WKEY.get(w, w), ds[0], ds[-1]))
    return out

_lines = {}
for _l in ISSUE.read_text(encoding='utf-8').splitlines():
    _m = S.re.match(r'^(\d+)\. (.*)', _l)
    if _m:
        _lines[int(_m.group(1))] = _l.strip()

def _make():
    for n in sorted(DATES):
        line = _lines[n]
        f = line.split('／')
        k = next(i for i, x in enumerate(f) if x.startswith('https://'))
        name = S.re.sub(r'^\d+\. ', '', '／'.join(f[:k - 3]))
        date_txt = f[k - 3]
        ward = WARD_OVERRIDE.get(n, f[k - 1].strip())
        venue = f[k - 2].strip()
        urls = [u for x in f for u in x.split() if u.startswith('https://')]
        off = [u for u in urls if 'instagram.com' not in u]
        url = (off or urls)[0]
        price = '／'.join(f[k + 2:]).strip()[:140]
        tm = S.re.search(r'\d{1,2}:\d{2}(?:[〜～]\d{1,2}:\d{2})?', date_txt)
        time = tm.group(0) if tm else '未確認'
        cats = [c for k, c in CATS if k in name][:2] or ['イベント']
        req = True if S.re.search(r'要予約|事前予約制|要申込|予約制|事前申込制|整理券', price) else (False if S.re.search(r'申込不要|予約不要', price) else None)
        ranges, closed = DATES[n]
        desc = f'{name}（{venue}）。掲載日程：{date_txt.strip()[:80]}。（競合の掲載情報。公式ページでの確認はしていない）'
        E(f'c206-{n:03d}', ward, 'issue206.txt', name, url, _occs(ranges, closed), time, venue, price, '', desc, cats, '', req,
          price, [line], 'B', 'unspecified', f'競合チェック#206で子連れ向けとして挙がった{name}を、利用者の指定により公式未確認のまま掲載',
          ' '.join(['unknown'] * 8), ['競合の掲載情報のみで公式未確認'] * 8,
          f'競合が子連れ向けに紹介した催し（{venue}）', '公式ページでの確認はしていないため、日時・料金・申込は出かける前に公式で確認が必要')
_make()

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead102-20261229.json' for w in ('2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23', '2027-01-30')}
HELD = {
    'c206-036': '都立文化施設年始の観覧無料（#206の36）。たてもの園（#206の56）と東京都写真美術館（#206の57）の行事を束ねた紹介で、同じ行事のため載せない（57は別に掲載）。',
    'c206-064': 'たちかわ競輪 ファミリーイベント（#206の64）。1/4〜1/7は平日で、掲載の日（土日祝）に開催日がないため載せない。',
    'c206-065': '仮面ライダーマイス スペシャルショー（#206の65）。12/29は平日で終了済み、掲載の枠外のため載せない。',
    'c206-066': 'それいけ！アンパンマン ショー（#206の66）。12/30は平日で、掲載の枠外のため載せない。',
    'c206-067': 'ウルトラマンテオ ショー（#206の67）。12/31は平日で、掲載の枠外のため載せない。',
    'c206-070': '深大寺の除夜の鐘（#206の70）。12/31の夜で平日、掲載の枠外のため載せない。',
    'c206-071': '高幡不動尊の除夜の鐘供養（#206の71）。12/31で平日、掲載の枠外のため載せない。',
    'c206-072': '安養寺の除夜の鐘（#206の72）。12/31で平日、掲載の枠外のため載せない。',
    'c206-073': '塩船観音寺の除夜の鐘撞き（#206の73、青梅市）。青梅市はサイトの対象地域（23区＋多摩の市）に入っていないため載せない。',
    'c206-075': '桜木囃子保存会によるお囃子（#206の75、日の出町）。日の出町は対象地域外のため載せない。',
    'c206-080': '藤崎マーケット＆もしもし☆コールミーテレフォン お笑いライブ（#206の80、イオンモール日の出）。日の出町は対象地域外のため載せない。',
    'c206-081': '大東京綜合卸売センター 年末特売（#206の81、府中市）。12/25〜12/30で平日、掲載の枠外のため載せない。',
}
GENERATED = '2026-12-29T21:30:00+09:00'

def _src_desc(page):
    return '競合チェックIssue #206（Museが作成）の本文引用。2026-12-29にGitHub APIで取得しresearch/2026-11-20-thin-wards/pages/に不変保存。公式ページでの確認はしていない（2026-12-16 利用者指定：競合・前年チェックは無条件で載せる）。'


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
        ver = {'id': s['id'], 'status': 'verified', 'source': s['url'], 'source_kind': 'competitor_listing', 'verified_on': CHECKED,
               'fields': {'name': 'pass', 'date': 'pass', 'venue': 'pass', 'time': 'unknown', 'price': 'unknown',
                          'reservation': 'unknown', 'official_url': 'unknown'},
               'corrections': {}, 'note': NOTE_AUDIT, 'evidence': ev}
        dec = {'candidate_id': s['id'], 'name': s['name'], 'ward': s['ward'], 'decision': 'published', 'family_fit': fit,
               'positive_signals': s['positive'], 'negative_signals': ['global_source_audit_pending'],
               'hard_exclusion': None, 'exclusion_type': None, 'primary_reason_code': 'family_value_high',
               'reason_codes': ['family_value_high'], 'reasons': [s['reason']],
               'evidence': [{'url': s['url'], 'basis': 'competitor listing (Issue #206) only; no official confirmation (user instruction 2026-12-29); 23 ward completeness not asserted'}],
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
            is_ward = ward.endswith('区')
            munis = cov.setdefault('municipalities', [])
            row = next((r for r in (cov['wards'] if is_ward else munis) if r['ward'] == ward), None)
            if row is None and is_ward:
                raise SystemExit(f'ward row missing: {ward}')
            if row is None:
                row = {'ward': ward, 'candidate_count': 0, 'published_count': 0, 'note': '多摩拡張（v1.41）の初回。'}
                munis.append(row)
            row['candidate_count'] += k
            row['published_count'] += k
            row['note'] += f' 2026-12-29 競合チェック#206の掲載どおり{k}件を非破壊追加（公式未確認・利用者指定）。'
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
        run['lead102_addition_20261229'] = {
            'kind': 'competitor_listed_events_without_official_confirmation', 'added_ids': [i[0]['id'] for i in items],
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
        'run_id': 'lead102-addition-20261229', 'run_type': 'manual_competitor_listing_lead102_addition',
        'status': 'competitor_listing_publication', 'as_of_jst': '2026-12-29', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '競合チェック#206（2026-12-29分）を、利用者の指定（2026-12-16：競合・前年チェックは無条件で載せ、公式確認も省く）によりIssueの掲載内容のまま追加した。掲載の枠外8件・対象地域外3件・既存と同じ行事1件は載せない。掲載済みは追加しない。'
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
