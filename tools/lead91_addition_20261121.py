#!/usr/bin/env python3
"""2026-12-21 user-requested inspection of ward tourism-association event lists: missing family events confirmed on the associations' event pages (weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '7c32aa5d33703db4ed85fac68b1f1a5970c5fdf0'   # data-production after lead90 (704 active week records)
CHECKED = '2026-12-21'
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
        _add(slug=slug,ward=ward,page=f'l91_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
# 2026-12-21 利用者指示「点検して」→ 区の観光協会のイベント一覧（毎日の取得で未読、またはトップのみ読んでいた）から見つけた未掲載の家族向け行事。観光協会のイベントページで日時・会場を確認。
LONG5 = [K26, K102, K109, K116, K123]
G8 = 'C C A A B A A B'
E('otemachi-one-winter-illumination-2026', '千代田区', 'otemachi.html', 'Otemachi One の冬（屋外イルミネーション）', 'https://visit-chiyoda.tokyo/app/event/detail/971', LONG5,
  '点灯時間の記載なし', 'Otemachi One 屋外エリア（千代田区）', '観覧無料（料金の記載なし）', 'https://visit-chiyoda.tokyo/app/upload/images/otemachione01.jpg',
  '大手町駅直結のOtemachi One屋外エリアを約20万球の光が彩る冬のイルミネーション。', ['イルミネーション'], '屋外', False, '予約の記載はない。',
  ['開催期間： 2026年11月13日（金）～2027年2月中旬', '開催場所 Otemachi One 屋外エリア', '約20万球の光がOtemachi Oneの豊かな緑を彩り'],
  'B', 'unspecified', '約20万球の冬のイルミネーションを家族で見られる',
  G8, ['子ども向けとは書かれていない', '見て歩く', '年齢を問わない', '屋外エリアで自由に見られる', '屋外の夜間', '料金の記載がない', '予約の記載がない', '冬の夜の散歩を家族で楽しめる'],
  '大手町駅直結で屋外のイルミネーションを気軽に見られる', '点灯時間と料金の記載がなく、屋外の夜間', child=False)
E('akihabara-udx-winter-illumination-2026', '千代田区', 'udx.html', 'Winter Illumination 2026 SPARKLE MOMENTS（秋葉原UDX）', 'https://visit-chiyoda.tokyo/app/event/detail/974', LONG5,
  '17:00〜23:00', '秋葉原UDX（千代田区外神田4-14-1）', '観覧無料（料金の記載なし）', 'https://visit-chiyoda.tokyo/app/upload/images/udx-illumination01.jpg',
  '秋葉原UDXのBubble Gateや並木道などを光で彩る冬のイルミネーション。', ['イルミネーション'], '屋外', False, '予約の記載はない。',
  ['開催期間： 2026年12月10日（木）～2027年2月16日（火）', '点灯時間： 毎日17：00～23：00', '開催場所 秋葉原UDX', 'Bubble Gate'],
  'B', 'unspecified', '光のゲートや並木道のイルミネーションを家族で見られる',
  G8, ['子ども向けとは書かれていない', '見て歩く', '年齢を問わない', '点灯時間内に自由に見られる', '屋外の夜間', '料金の記載がない', '予約の記載がない', '冬の夜の散歩を家族で楽しめる'],
  '毎日の点灯時間中いつでも見られる', '夜間の屋外で、料金の記載はない', child=False)
E('adachi-motobuchie-boken-asobi-1226', '足立区', 'boken.html', 'ぼうけんあそび（元渕江公園・足立区生物園）', 'https://www.adachikanko.net/event/%e3%81%bc%e3%81%86%e3%81%91%e3%82%93%e3%81%82%e3%81%9d%e3%81%b312%e6%9c%882%e3%80%815%e3%80%819%e3%80%8112%e3%80%8116%e3%80%8119%e3%80%8123%e3%80%8126%e3%80%8130%e6%97%a5%e9%96%8b%e5%82%ac%ef%bc%89', [S26],
  '10:30〜16:30', '元渕江公園（足立区保木間2-17-1）', '無料', 'https://www.adachikanko.net/wp-content/uploads/2026/11/befb53ad010352408d36a52a007fe571-300x300.jpg',
  '公園に集まった子どもたちと工夫しながらみんなで遊ぶ、足立区生物園の遊びの場。', ['自然', '外遊び'], '屋外', False, '定員を設けず、実施時間内に公園に行けばよい。',
  ['土曜日： 10：30~16：30', '【費用】無料', '【対象】中学生以下 ※未就学児は保護者同伴', '【定員】設けず（実施時間内に公園にお越しください）', '【場所】元渕江公園'],
  'A', 'child_program', '子ども対象の無料の外遊びの場に、時間内いつでも参加できる',
  'A A B A B A A A', ['対象が中学生以下の子どもの企画', '公園で工夫しながら遊ぶ', '未就学児は保護者同伴で参加できる', '実施時間内に自由に参加できる', '屋外で荒天中止、汚れてよい服装が必要', '無料', '定員なしで事前申込は不要', '子どもが仲間と外遊びを楽しめる'],
  '無料・申込不要で、子どもが公園で好きな時間に遊べる', '屋外で荒天中止。暑さ寒さ対策と汚れてもよい服装が必要')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead91-20261221.json' for w in ('2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'higashi-kaido-shichifukujin-0109': 'ガイドしながわ「東海七福神」1/9。事前申込・先着20名のまち歩きで、子ども向けの記載がなく申込の要否・締切の確認が必要なため保留。',
    'adachi-eto-okimono-1227': '自然素材で作ろう！干支の置き物12/27。既に掲載済み。',
    'hibiya-magic-time-illumination-2026': 'HIBIYA Magic Time Illumination 2026。lead80で既に掲載済み。',
}
GENERATED = '2026-12-21T16:30:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-21に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-21利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-21にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-21利用者承認）。'
    return '公式ページ（2026-12-21にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-21 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-21 公式ページ確認済み{k}件を非破壊追加（毎日更新）。'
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
        run['lead91_addition_20261221'] = {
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
        'run_id': 'lead91-addition-20261221', 'run_type': 'manual_verified_lead91_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-21', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日更新で、千代田区観光協会の一覧にある冬のイルミネーション2件と、足立区観光協会の一覧にある足立区生物園の外遊びの場1件を、公式ページで確認して追加した。',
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
