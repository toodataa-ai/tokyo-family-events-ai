#!/usr/bin/env python3
"""2026-12-26 daily additions from tourism-association listings (official pages; weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '765dc2ff5625f2cdcc688219ffaa7d1cfd01cbc4'   # data-production after closed-registration-removal-20261226
CHECKED = '2026-12-26'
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
         quotes, overall, basis, reason, axes, strength, limit, override='', extra=None, child=True):
    for week, date, end, period in occ:
        spec = {'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT[week], 'ward': ward, 'page': page, 'name': name,
                'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue, 'price': price,
                'image': image, 'description': description, 'categories': categories, 'indoor_outdoor': io,
                'reservation': reservation, 'quotes': [q for q in quotes if len(q)>=12], 'overall': overall, 'basis': basis, 'child_activity': child,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['official_date_confirmed'] + (['child_activity_confirmed'] if child else []), 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')



def D(w,d,e=None):
    e=e or d
    sep='・' if e!=d and int(e[8:])-int(d[8:])==1 else '〜'
    return (w,d,e,f'{int(d[5:7])}/{int(d[8:])}'+(f'{sep}{int(e[8:])}' if e!=d else ''))
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit,extra=None,child=True):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l100_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra,child=child)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-21', '2026-12-20'); S19 = D('19', '2026-12-21'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


K26 = D('26', '2026-12-26', '2026-12-27'); K109 = D('109', '2027-01-09', '2027-01-11')
S116x = D('116', '2027-01-16', '2027-01-17'); W123 = D('123', '2027-01-23', '2027-01-24')
KURAGE_IMAGE = 'https://images.microcms-assets.io/assets/218fe239b5e04e63b5e1c6e743e86224/29646bc3817c49308864b9dab8926923/%E3%80%90%E3%81%99%E3%81%BF%E3%81%A0%E6%B0%B4%E6%97%8F%E9%A4%A8%E3%80%91%20%E2%91%A0%E3%80%8CLet%E2%80%99s%20KURAGE%20DIVE!%E3%80%8D%E3%82%AD%E3%83%BC%E3%83%93%E3%82%B8%E3%83%A5%E3%82%A2%E3%83%AB.jpg'

K102 = D('102', '2027-01-02', '2027-01-03'); K116 = D('116', '2027-01-16', '2027-01-17'); K123 = D('123', '2027-01-23', '2027-01-24')
LONG6 = [W19, K26, K102, K109, K116, K123]
# 2026-12-23 利用者報告の未掲載（運営者の利用者から「今回抽出できてなかったイベント」）を公式ページで確認して追加。
K26 = D('26', '2026-12-26', '2026-12-27'); S123 = D('123', '2027-01-23')
# 2026-12-26 毎日更新：観光協会・練馬区観光協会の一覧から見つけた未掲載の行事を、公式の詳細ページで確認して追加。
E('kinshicho-aloha-festa-1226', '墨田区', 'aloha.html', '錦糸町 アロハフェスタ（オリナス錦糸町）', 'https://visit-sumida.jp/event/kinshicho_alohafesta/', [K26],
  '11:00〜17:00（ワークショップ・雑貨販売は両日10:00〜）', 'オリナスモール1F エントリーコート（墨田区太平4丁目1-2）', '入場無料（ワークショップなど一部有料：ハワイアンストラップ300円、ALOHAメッセージチャーム1,000円、ハワイアンライトボトル1,500円）', '',
  'フラやウクレレのステージ、ハワイアン雑貨の販売、お子さまから大人まで楽しめるものづくりのワークショップが並ぶ2日間。家族や友人と一緒に楽しめる。', ['ステージ', 'ワークショップ', 'ハワイ'], '屋内', False,
  '申込の記載はない。ワークショップの一部は有料。',
  ['「錦糸町 アロハフェスタ」開催！', 'フラやウクレレのステージ、雑貨販売、ワークショップなど、ハワイの魅力を楽しめる2日間。', 'ご家族やご友人と一緒に、ぜひお越しください！', 'お子さまから大人まで気軽に楽しめるものづくり体験です。', 'ハワイアンストラップ：300円', '会場オリナスモール1Fエントリーコート', '入場無料（※ワークショップなど一部有料コンテンツあり）'],
  'B', 'age_eligible', 'フラ・ウクレレのステージと、お子さまから大人まで楽しめるワークショップを家族で楽しめる',
  'B A B A A B A B', ['お子さまから大人まで楽しめるものづくり体験があり、家族での来場を呼びかけている', 'ステージ観覧とワークショップがある', 'お子さまから大人までが対象のワークショップ', '11:00から17:00の間に自由に立ち寄れる', '商業施設の1階エントリーコートで開催', '入場無料でワークショップは一部有料（300円から）', '予約の記載がない', '冬の週末に家族でハワイの雰囲気を楽しめる'],
  '入場無料で、ワークショップとステージを好きな時間に楽しめる', 'ワークショップは有料で、子ども向けと明記されたものではない')
E('nerima-hikarigaoka-hiokoshi-0123', '練馬区', 'hiokoshi.html', 'ミニ自然体験 親子で火おこし（光が丘公園）', 'https://www.nerimakanko.jp/event/detail.php?event_id=e000003074', [S123],
  '午前10:00〜12:00ごろ／午後13:30〜15:30（いずれか1回）', '光が丘公園（練馬区光が丘4-1-1）', '1人1,800円', 'https://www.nerimakanko.jp/img_data/e000003074.jpeg?1798171703',
  '親子で力を合わせて挑戦する、2時間の手ぶら自然体験。吹き竹づくりや火おこしを体験し、自分たちでおこした火でおやつを焼いて楽しむ。対象は親子（お子さまは5歳以上が目安）。主催は休日自然がっこう。', ['自然体験', '体験'], '屋外', True,
  '事前申込制。休日自然がっこうのウェブサイトの申込フォームから申込。締切の記載なし。午前か午後のいずれか1回。',
  ['日時 2027年1月23日（土）、2月20日（土）、3月6日（土）', '午前10:00～12:00ごろ／午後13:30～15:30（いずれか1回）', '対象：親子（お子さまは5歳以上を目安に）', '光が丘公園', '1人1,800円', '事前申込制。休日自然がっこうのウェブサイトよりお申し込みください。', 'マッチを使わずに火をおこせるかな？'],
  'B', 'child_program', '親子で火おこしと、おやつを焼く体験ができる',
  'A A A B B C C A', ['対象が親子（お子さまは5歳以上が目安）', '吹き竹づくり・火おこし・おやつ焼きを体験する', '5歳以上を目安にしている', '午前か午後のいずれか1回、約2時間', '公園での屋外体験で、冬の寒さへの備えがいる', '1人1,800円', '事前申込制で締切の記載がない', '親子で火をおこして食べる体験ができる'],
  '親子向けの手ぶら自然体験で、火おこしとおやつ焼きができる', '1人1,800円で、事前申込が必要')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead100-20261226.json' for w in ('2026-12-26', '2027-01-23')}
HELD = {
    'kioi-illumination-2026': 'KIOI ILLUMINATION 2026（千代田区観光協会の一覧）。公式ページに子ども・家族向けの記載がなく、点灯のみのため掲載しない。',
    'nihonbashi-illumination-2026': '日本橋イルミネーション2026（中央区観光協会の一覧）。公式ページに子ども・家族向けの記載がなく、点灯のみのため掲載しない。',
    'oi-keibajo-flea-market-2027-01': '大井競馬場フリーマーケット1月（品川区観光協会の一覧）。一般向けのフリーマーケットで、子ども・家族向けの記載がない。',
    'sumida-takibi-ambience-0130': '第45回そよかぜつながるフェス 焚き火Ambience 2027（1/30）。掲載の6週（1/23の週まで）の外。窓送りで1/30の週が入ったときに登録する。',
    'edogawa-shinshun-bunsupo-0131': '新春！文スポ燦々まつり（1/31）。掲載の6週の外。窓送りで1/30の週が入ったときに登録する。',
    'sumida-music-funacafe-postponed': '小梅橋船着場 ミュージック船カフェ。12/20開催が延期で、新しい開催日は未定。',
}
GENERATED = '2026-12-26T14:00:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-26に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-26利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-26にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-26利用者承認）。'
    return '公式ページ（2026-12-26にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-26 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-26 公式ページ確認済み{k}件を非破壊追加（毎日更新）。'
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
        run['lead100_addition_20261226'] = {
            'kind': 'individually_verified_official_events_user_reported_gap', 'added_ids': [i[0]['id'] for i in items],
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
        'run_id': 'lead100-addition-20261226', 'run_type': 'manual_verified_lead100_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-26', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '観光協会の一覧から見つけた未掲載の2行事（錦糸町アロハフェスタ12/26・27、親子で火おこし1/23）を、公式の詳細ページで確認して追加した。',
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
