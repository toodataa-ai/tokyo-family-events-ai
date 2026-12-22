#!/usr/bin/env python3
"""Last-year check (#196) 2026-12-22: same event confirmed again this year on its official page (user: child-target not checked; official check kept).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '628d8cc5900496d602aa45364e583e6425f863d4'   # data-production after lead95
CHECKED = '2026-12-22'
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
        _add(slug=slug,ward=ward,page=f'l96_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
J1d = D('102', '2027-01-02', '2027-01-03'); K109w = D('109', '2027-01-09', '2027-01-10')
# 豊島区 サンシャインシティ世界のらん展2027（#196の51：前年の「世界のらん展2026」が今年も開催）
E('sunshine-world-orchid-show-2027', '豊島区', 'ranten_pr.html', 'サンシャインシティ世界のらん展2027（第66回全日本蘭協会洋らん展）', B+'koubo.jp/press-release/prtimes/c20364_r1201', [K109],
  '10:00〜18:00（最終日1/11は15:00まで。最終入場は各日終了30分前）', 'サンシャインシティ 文化会館ビル2F 展示ホールD', '入場無料',
  '', '約800株の洋蘭を展示する洋らん展。展示花解説、特別講演、バイオリンミニコンサート、フラワーアレンジのワークショップ（1/9）などがある。会期は1/7〜11。',
  ['展示', '花', 'ワークショップ'], '屋内', None, '入場の予約の記載はない。ワークショップと栽培教室は会期中に受付で要予約（先着順）。',
  ['2027年1月7日（木）～11日（月・祝）10:00～18:00（最終日は15:00まで）'.replace('2027年1月7日（木）～11日（月・祝）10:00～18:00','開催期間：2027年1月7日（木）～11日（月・祝）10:00～18:00'), '会　場：東京都豊島区東池袋3-1　サンシャインシティ　文化会館ビル2F　展示ホールD', '入場料：無料', '蘭を使ったフラワーアレンジメントのワークショップを開催します。子どもから大人までどなたでも取り組みやすいものになっています。'],
  'B', 'unspecified', '前年チェック#196で挙がったサンシャインシティの世界のらん展が今年も1/7〜11に開かれる（主催者名義のプレスリリースで確認）', 'unknown A unknown B B A B A',
  ['子ども向けかどうかは確認していない（利用者指定）', '花を見て、解説や講演を聞ける', '対象年齢は確認していない', '好きな時間に見て回れる', '屋内の展示ホール', '入場無料', '入場の予約の記載はない', '色や香りを楽しめる'],
  '入場無料で、ワークショップは子どもから大人まで取り組みやすい', 'ワークショップは要予約で、最終日は15:00まで')
# 練馬区 ねりま光が丘Hikari Pageant Festa 2026&27（#196の56）
E('hikari-pageant-festa-2026-27-illumination', '練馬区', 'hikari.html', 'ねりま光が丘Hikari Pageant Festa 2026&27（街路樹イルミネーション）', B+'hpf.beyond-japan.net/', [K26, D('26','2027-01-01'), J1d, D('109','2027-01-11'), S116x, W123],
  '16:00〜22:00', '都立光が丘公園 ふれあいの径', '記載なし',
  '', '光が丘公園のふれあいの径で、11/28〜1/24まで毎日16〜22時に点灯する街路樹イルミネーション（光アートステージ）。',
  ['イルミネーション'], '屋外', None, '申込の記載はない。',
  ['※光アートステージ＠ふれあいの径：2026年11月28日（土）〜2027年1月24日（日）16時〜22時', '都立光が丘公園けやき広場・ふたご橋・ふれあいの径', '「街路樹イルミネーション」11月28日(土)〜来年1月24日(日)@ふれあいの径での開催'],
  'B', 'unspecified', '前年チェック#196で挙がった光が丘のHikari Pageant Festaが今年も開かれ、街路樹イルミネーションが1/24まで続く', 'unknown B unknown B B unknown unknown A',
  ['子ども向けかどうかは確認していない（利用者指定）', '歩いて光を見て回れる', '対象年齢は確認していない', '好きな時間に回れる', '屋外で寒い', '料金はページに記載なし', '申込の記載はない', '冬の夜の光を楽しめる'],
  '毎日16〜22時、公園の径で光に包まれて歩ける', '夜の屋外で寒く、料金の記載がない')
E('hikari-pageant-festa-2026-27-newyear', '練馬区', 'hikari.html', 'ねりま光が丘Hikari Pageant Festa 2026&27 NewYear', B+'hpf.beyond-japan.net/', [K109w],
  '10:00〜20:00', '都立光が丘公園 ふれあいの径', '記載なし',
  '', '光が丘公園で開かれるHikari Pageant Festaの3回目「NewYear」ステージ。1/9・10の10〜20時。イルミネーションは1/24まで毎日点灯。',
  ['ステージ', 'イルミネーション'], '屋外', None, '申込の記載はない。',
  ['3rd「NewYear」：2027年1月9日（土）〜1月10日（日）10時〜20時', '来年NewYearステージ1月9日(土)〜10日(日)@ふれあいの径での開催', '都立光が丘公園けやき広場・ふたご橋・ふれあいの径'],
  'B', 'unspecified', '前年チェック#196で挙がった光が丘のHikari Pageant Festaが今年も開かれ、NewYearステージが1/9・10にある', 'unknown B unknown B B unknown unknown A',
  ['子ども向けかどうかは確認していない（利用者指定）', 'ステージや出店を見て回れる', '対象年齢は確認していない', '好きな時間に回れる', '屋外で寒い', '料金はページに記載なし', '申込の記載はない', '年始の催しを楽しめる'],
  '年始のステージと出店、イルミネーションを一度に楽しめる', '屋外で寒く、出演・出店の内容は未確認')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead96-20261222.json' for w in ('2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {}
GENERATED = '2026-12-22T14:00:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-22に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-16利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-22にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-16利用者承認）。'
    return '公式ページ（2026-12-22にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-22 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-22 公式ページ確認済み{k}件を非破壊追加（前年チェック#196）。'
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
        run['lead96_addition_20261222'] = {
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
        'run_id': 'lead96-addition-20261222', 'run_type': 'manual_verified_lead96_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-22', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '前年チェック#196のうち、今年も開催されることを主催者名義のプレスリリースまたは公式ページで確認できた行事を、子ども向けかどうかは確認せずに追加した（2026-12-16 利用者指定）。'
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
