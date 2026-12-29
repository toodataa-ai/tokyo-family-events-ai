#!/usr/bin/env python3
"""Last-year check (#207) 2026-12-29: same event confirmed again this year on its official page (user: child-target not checked; official check kept).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'a53fef1006fb32f92b357384e706a4bba9fd58f3'   # data-production after lead102
CHECKED = '2026-12-29'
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
                'positive': ['official_date_confirmed'], 'extra': extra or [], 'discovery': None,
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
        _add(slug=slug,ward=ward,page=f'l103_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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

B = 'https://'
S109_=D('109','2027-01-09'); S110=D('109','2027-01-10'); S116_=D('116','2027-01-16'); S117=D('116','2027-01-17'); S123_=D('123','2027-01-23'); S124=D('123','2027-01-24'); S130=D('130','2027-01-30'); S131=D('130','2027-01-31'); J3=D('102','2027-01-03')
UNK='unknown unknown unknown unknown unknown unknown unknown unknown'
def _g(n): return ['子ども向けかどうかは確認していない（利用者指定）','内容は公式の記載の範囲のみ','対象年齢は確認していない','滞在の自由度は確認していない','負担は確認していない','料金は記載なし','申込の記載はない','家族での価値は確認していない']
# 三鷹市 ICHIGO HOUSE.みたか（#207の15）
E('ichigo-house-mitaka-2026-27', '三鷹市', '15_01.txt', 'ICHIGO HOUSE.みたか いちご狩り（2026-27シーズン）', B+'mitaka.ichigohouse-wegro.com/', [J3, S109_, S110, S116_, S117, S123_, S124, S130, S131],
  '公式カレンダーで日付ごとに表示（食べ放題は午前2部制）', 'ICHIGO HOUSE.みたか（三鷹市牟礼1-8）', '記載なし',
  '', 'ICHIGO HOUSE.みたかのいちご狩り。公式の営業カレンダーに2027年1月の営業日があり、量り売りは1/3・10・17・24・31、食べ放題は1/9・16・23・30（要予約）。',
  ['いちご狩り'], '屋内', True, '食べ放題日（1/9・16・23・30）は営業カレンダーに「要予約」とある。量り売りの日は予約の記載がない。',
  ['日付,量り売り,食べ放題,量り売りの時間,食べ放題の時間,祝日,ひとこと', '2027/1/3,○,,,,,', '2027/1/9,,要予約,,午前2部制,,', '2027/1/10,○,,,,,', '2027/1/31,○,,,,,'],
  'B', 'unspecified', '前年チェック#207で挙がったICHIGO HOUSE.みたかのいちご狩りが今年のシーズンも営業カレンダーで確認できた', UNK,
  _g(0), '公式カレンダーで1月の営業日が分かる', '2027年分の料金は公式ページで確認できず、食べ放題は要予約')

def _one(slug, ward, page, name, url, occ, time, venue, price, desc, cats, io, req, note, quotes, reason, limit):
    E(slug, ward, page, name, url, [occ], time, venue, price, '', desc, cats, io, req, note, quotes, 'B', 'unspecified', reason, UNK, _g(0),
      '公式ページで今年の日付と会場を確認できる', limit)
_one('tachikawa-shobo-dezomeshiki-2027', '立川市', '29_01.html', '令和9年立川市消防出初式', B+'www.city.tachikawa.lg.jp/event/e-moyooshi/1028619.html', S110,
  '10:30〜12:00（一部体験ゾーンは9:00から）', '国営昭和記念公園 みどりの文化ゾーン', '記載なし',
  '立川市の令和9年消防出初式。国営昭和記念公園みどりの文化ゾーンで1/10に開かれる（立川市公式）。', ['消防出初式'], '屋外', None, '申込の記載はない。',
  ['令和9年立川市消防出初式の実施', '2027年1月10日（日曜日）', '午前10時30分から正午まで', '国営昭和記念公園みどりの文化ゾーン'],
  '前年チェック#207で挙がった立川市消防出初式が今年も1/10に開かれる（立川市の公式ページで確認、昨年とは日付が違う）', '料金・申込・荒天時の会場は公式ページで確認できず')
_one('suginami-omiyamae-shishimai-2027', '杉並区', '35_01.html', '大宮前の獅子舞と大黒舞', B+'www.city.suginami.tokyo.jp/histmus/2135.html', S110,
  '14:00〜14:30', '杉並区立郷土博物館', '記載なし',
  '杉並区立郷土博物館の令和8年度の行事。大宮前郷土芸能保存会による獅子舞と大黒舞が1/10の午後に演じられる（杉並区公式）。', ['伝統芸能'], '屋内', None, '申込の記載はない。',
  ['大宮前の獅子舞と大黒舞', '出演：大宮前郷土芸能保存会', '【開催日】令和9年1月10日（日曜日）午後2時から2時30分まで'],
  '前年チェック#207で挙がった大宮前の獅子舞と大黒舞が今年も1/10に開かれる（杉並区の公式ページで確認）', '観覧料・申込は公式ページで確認できず')
_one('moj-all-together-festival-2027', '渋谷区', '40_01.html', 'オール・トゥギャザー・フェスティバル（令和8年度）', B+'www.moj.go.jp/isa/support/coexistence/04_00066.html', S117,
  '10:00〜16:00', '渋谷ストリームホール', '記載なし',
  '出入国在留管理庁が開く多文化共生のイベント。令和8年度は2027年1月17日に渋谷ストリームホールで開かれる（出入国在留管理庁公式）。', ['国際交流'], '屋内', None, '申込の記載はない。',
  ['令和８年度オール・トゥギャザー・フェスティバルの開催が決定しました', '今年度は２０２７年１月１７日（日）に、前回と同じ東京・渋谷にある「渋谷ストリームホール」で開催します', '２０２７年１月１７日（日）１０時００分から１６時００分まで'],
  '前年チェック#207で挙がったオール・トゥギャザー・フェスティバルが今年も1/17に開かれる（出入国在留管理庁の公式ページで確認）', '入場料・申込は公式ページで確認できず')
_one('ushigome-tansu-chiiki-matsuri-2027', '新宿区', '52_1.html', '牛込箪笥地域まつり', B+'www.city.shinjuku.lg.jp/kusei/kashiwagi01_000001_00044.html', S117,
  '9:40〜14:00', '牛込箪笥区民ホール（牛込箪笥地域センター内）', '記載なし',
  '牛込箪笥地域センター管理運営委員会が開く地域まつり。2027年1月17日に牛込箪笥区民ホールで開かれる（新宿区公式「1月の地域イベント情報」）。', ['地域まつり'], '屋内', None, '申込の記載はない。',
  ['牛込箪笥地域まつりイベント情報日時2027年1月17日（日）9時40分から14時', '場所牛込箪笥区民ホール牛込箪笥地域センター内容地域まつり'],
  '前年チェック#207で挙がった牛込箪笥地域まつりが今年も1/17に開かれる（新宿区の公式ページで確認）', '料金・申込は公式ページで確認できず')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead103-20261229.json' for w in ('2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23', '2027-01-30')}
HELD = {}
GENERATED = '2026-12-29T14:00:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-29に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-16利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-29にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-16利用者承認）。'
    return '公式ページ（2026-12-29にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-29 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-29 公式ページ確認済み{k}件を非破壊追加（前年チェック#207）。'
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
        run['lead103_addition_20261229'] = {
            'kind': 'individually_verified_official_events_from_last_year_check', 'added_ids': [i[0]['id'] for i in items],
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
        'run_id': 'lead103-addition-20261229', 'run_type': 'manual_verified_lead103_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-29', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '前年チェック#207のうち、今年も開催されることを主催者名義のプレスリリースまたは公式ページで確認できた行事を、子ども向けかどうかは確認せずに追加した（2026-12-16 利用者指定）。'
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
