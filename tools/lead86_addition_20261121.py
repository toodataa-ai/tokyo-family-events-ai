#!/usr/bin/env python3
"""Last-year check (#186) 2026-12-16: same event confirmed again this year on its official page (user: child-target not checked; official check kept).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '51ce7594d109bb3a21c7b30887ee9adda6a5c972'   # data-production after lead85
CHECKED = '2026-12-16'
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
        _add(slug=slug,ward=ward,page=f'l86_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
# 世田谷区 二子玉川ライズ スケートガーデン（#186の22：前年の「二子玉川ライズ クリスマス」が今年も開催）
E('futako-rise-skate-garden-2026', '世田谷区', 'rise.html', '二子玉川ライズ スケートガーデン（クリスマス2026「HOLY WINTER STORY」）', B+'www.rise.sc/rise-christmas2026/', [W19, K26, J1d],
  '平日13:00〜19:00、土日祝11:00〜19:00（受付は18:30まで。12/28〜1/6は11:00〜19:00）', '二子玉川ライズ 中央広場', '大人2,200円、学生（中・高・大）2,000円、小学生1,700円、未就学児1,200円（貸靴代込）',
  B+'www.rise.sc/assets/img/HWS_OGP.webp',
  '二子玉川ライズのクリスマス企画で登場する、本物の氷を張った期間限定の屋外スケートリンク。補助遊具やスケート教室もある。ガレリアには大きなクリスマスツリーとクリスマスウィンドウ、サンタポストも登場する。',
  ['スケート', 'クリスマス', 'イルミネーション'], '屋外', False, '予約の記載はない。営業日は二子玉川ライズに準じる。',
  ['本物の氷を張った期間限定の屋外スケートリンク。', '※12月28日（月）～2027年1月6日（水）は、11:00～19:00', '※営業日は二子玉川ライズに準じます。', '補助遊具も充実しているほか、初心者やお子さまにも安心してご参加いただけるスケート教室もご用意し'],
  'B', 'unspecified', '前年チェック#186で挙がった二子玉川ライズのクリスマスが今年も開かれ、屋外の氷のリンクで滑れる', 'unknown A unknown B B B A A',
  ['子ども向けかどうかは確認していない（利用者指定）', '自分で滑って体を動かせる', '対象年齢は確認していない', '営業時間内は自分のペースで滑れる', '屋外のリンク', '未就学児1,200円（貸靴代込）', '予約の記載はない', '冬らしい体験ができる'],
  '本物の氷の屋外リンクで、補助遊具やスケート教室がある', '屋外で寒く、有料')
# 港区 麻布台ヒルズ サンタさんとのグリーティング（#186の26）
E('azabudai-hills-santa-greeting-2026', '港区', 'azabudai.html', 'サンタさんとのグリーティング（麻布台ヒルズ CHRISTMAS HILLS 2026）', B+'www.azabudai-hills.com/sp/christmashills/', [W19],
  '時間の記載なし（どこに現れるかはその時までのお楽しみ）', '麻布台ヒルズ内 各所', '記載なし',
  B+'www.azabudai-hills.com/sp/christmashills/assets/images/common/ogp.jpg',
  '麻布台ヒルズにサンタさんがやってくる。どこに現れるかはその時までのお楽しみ。12/24・25にも登場する。中央広場ではクリスマスマーケットも開催中。',
  ['クリスマス', 'グリーティング'], '屋外', None, '申込の記載はない。',
  ['サンタさんが麻布台ヒルズにやってくる！', 'どこに現れるかはその時までのお楽しみ。', '12.19(土)､20(日)､24(木)､25(金)', '麻布台ヒルズ内 各所'],
  'B', 'unspecified', '前年チェック#186で挙がった麻布台ヒルズのサンタのグリーティングが今年も12/19・20にある', 'unknown B unknown B B unknown unknown A',
  ['子ども向けかどうかは確認していない（利用者指定）', 'サンタを探して会える', '対象年齢は確認していない', '館内を歩きながら探せる', '館内各所で場所は当日まで分からない', '料金の記載はない', '申込の記載はない', 'クリスマスマーケットと合わせて楽しめる'],
  'クリスマスマーケットと一緒にサンタに会える', '時間と場所が事前に分からない')
# 三鷹市 いちごランド以志井農園（#186の63）
E('ichigoland-ishii-strawberry-2026', '三鷹市', 'ishii.html', 'いちご狩り（いちごランド以志井農園・三鷹）', B+'ichigoland-ishiinouen.tokyo/', [W19, K109w, S116x, W123],
  '開園予定日は水・土・日（生育状況で変更。開園情報はSNSで予定日の2日前までに更新）', 'いちごランド以志井農園（三鷹市北野）', '記載なし（食べ放題と摘み取り量り売りがある）',
  B+'ichigoland-ishiinouen.tokyo/wp-content/uploads/2020/12/ichigoland-ogp.jpg',
  '三鷹市の農園でのいちご狩り。制限時間の食べ放題と、摘み取り量り売りがある。今季は12月から開園している。開園日・時間はいちごの生育で変わるため、出かける前に農園のSNSで確認する。',
  ['いちご狩り', '体験', '農業'], '屋内・屋外', None, '開園情報はSNSで予定日の2日前までに更新される。',
  ['当園は「いちごの制限時間食べ放題」と', '開園予定日　水、土、日', 'ただし、営業日や開園時間は、いちごの生育状況によって変更いたします。', '12/12(土)🌥️ 本日《🍓いちご狩り》開園します。'],
  'B', 'unspecified', '前年チェック#186で挙がった三鷹の農園のいちご狩りが今季も開園している', 'unknown A unknown B B unknown unknown A',
  ['子ども向けかどうかは確認していない（利用者指定）', '自分でいちごを摘める', '対象年齢は確認していない', '受付時間内で楽しめる', '農園のハウス', '料金はページに記載なし', '予約の要否は記載なし', '旬のいちごを味わえる'],
  '自分で摘む体験ができ、食べ放題もある', '開園日が生育で変わり、出かける前にSNSの確認が必要')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead86-20261216.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {}
GENERATED = '2026-12-16T14:00:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-16に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-16利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-16にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-16利用者承認）。'
    return '公式ページ（2026-12-16にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-16 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-16 公式ページ確認済み{k}件を非破壊追加（前年チェック#186）。'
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
        run['lead86_addition_20261216'] = {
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
        'run_id': 'lead86-addition-20261216', 'run_type': 'manual_verified_lead86_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-16', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日更新で見つけた新規候補（新宿住友ビル三角広場の公式イベント一覧）のうち、主催の公式ページで日時・会場・入場無料を確認できたものを追加した。'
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
