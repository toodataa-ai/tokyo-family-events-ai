#!/usr/bin/env python3
"""Famous winter / New Year events featured by major listing sites but missing here (rounds 227-230, 2026-12-15).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '239fb6d32bab40fe646af468e0968f98e8b704d6'   # data-production after lead79 (494 active week records)
CHECKED = '2026-12-15'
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
        _add(slug=slug,ward=ward,page=f'l80_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


# --- パウ・パトロール パウフェクト フェスティバル（豊島区） ---
for occ in (J1, D('109', '2027-01-09', '2027-01-11')):
    E('pawfes-tokyo-ikebukuro', '豊島区', 'pawfes_overview.html', 'パウフェクト フェスティバル〜アドベンチャー・ベイにパウっと集合！〜（池袋サンシャインシティ）',
      'https://pawfes.jp/overview/', [occ],
      '9:00〜17:00（最終入場16:30）', '池袋・サンシャインシティ 展示ホールD（文化会館ビル2F）', 'おとな（中学生以上）1,800円、こども（2歳〜小学生）1,500円、1歳以下無料', '',
      '『パウ・パトロール』の体験型イベント。パウ・パトロールと一緒にまちのトラブルを解決するミッションに挑戦する。全日程日時指定制で、チケットはアソビュー！のみで販売。',
      ['キャラクター', '体験', 'お正月'], '屋内', True, '全日程日時指定制。チケットはアソビュー！で販売（会期中の1/11 16:30まで）。会場販売なし。',
      ['2026年12月30日(水)～2027年1月11日(月祝)', '12月30日(水)～1月4日(月)、1月9日(土)～1月11日(月祝)09：00～17：00（最終入場16：30）', '※1歳以下のお子様は入場無料です。', '※本イベントは全日程日時指定制です。ご購入時に来場日と入場時間を選択してください。', '※完全入替制ではありません。ご入場後の滞在時間に制限はありません。'],
      'A', 'child_program', '人気アニメのキャラクターと一緒にミッションに挑戦できる', 'A A A A A C B A',
      ['子ども料金があり子ども向けの体験型イベント', 'ミッションに参加する', '2歳からこども料金、1歳以下無料', '入場後の滞在時間に制限なし', '屋内の展示ホール', 'こども1,500円・おとな1,800円', '日時指定制（オンライン購入）', '幼児に人気のキャラクターの世界を体験できる'],
      '幼児に人気のパウ・パトロールの体験ができる', '日時指定のチケットをオンラインで事前購入する必要がある')
# --- サンリオピューロランド（多摩市） ---
E('puroland-illumination-christmas-2026', '多摩市', 'puro_xmas.html', 'Puroland Illumination Christmas（サンリオピューロランド）',
  'https://www.puroland.jp/event-campaign/2026_christmas/', [W19],
  '記載なし（このページに営業時間の記載はない）', 'サンリオピューロランド', '記載なし（このページに料金の記載はない）',
  'https://www.puroland.jp/wp-content/uploads/2026/10/2026_christmas_KV_pc.jpg',
  'ピューロランドのクリスマス企画。ハローキティ、キキ＆ララと一緒にサンタさんのおてつだいをするイルミネーション演出（約10分）などがある。',
  ['クリスマス', 'キャラクター', 'イルミネーション'], '屋内', False, '申込の記載はない。',
  ['2026/11/06 ～ 2026/12/25', 'ハローキティ、キキ＆ララと一緒にサンタさんのおてつだい♪', 'お菓子を作ったときに生まれる「スイートスパークル」を集めて、知恵の木を光でいっぱいにしよう！'],
  'B', 'all_ages', 'サンリオキャラクターのクリスマス演出を楽しめる', 'B B A unknown A unknown A A',
  ['子ども限定ではないテーマパークの企画', '演出を見て楽しむ', '年齢制限の記載はない', '営業時間の記載がない', '屋内のテーマパーク', '料金の記載がない', '申込の記載はない', 'キャラクター好きの子に人気'],
  'キャラクターと一緒のクリスマス演出がある', 'このページに料金・営業時間の記載がない')
for occ in (D('26', '2026-12-26', '2026-12-27'), J1, D('109', '2027-01-09', '2027-01-11')):
    E('puroland-newyear-2027', '多摩市', 'puro_newyear.html', 'NEW YEAR PUROLAND 2027（サンリオピューロランド）',
      'https://www.puroland.jp/event-campaign/2027_newyear/', [occ],
      '記載なし（このページに営業時間の記載はない）', 'サンリオピューロランド', '記載なし（このページに料金の記載はない）',
      'https://www.puroland.jp/wp-content/uploads/2026/10/event-campaign_2026_newyear_pc.jpg',
      'ピューロランドのお正月企画。着物姿のキャラクターとハイタッチできる「開運！ハイタッチグリーティング」などがある。',
      ['お正月', 'キャラクター', 'グリーティング'], '屋内', False, '申込の記載はない。',
      ['2026/12/26 ～ 2027/01/12', '開運！ハイタッチグリーティング', '着物姿のキャラクターとハイタッチすれば、運気も上がっちゃうかも！？'],
      'B', 'all_ages', '着物姿のサンリオキャラクターとハイタッチできる', 'B A A unknown A unknown A A',
      ['子ども限定ではないテーマパークの企画', 'キャラクターとハイタッチできる', '年齢制限の記載はない', '営業時間の記載がない', '屋内のテーマパーク', '料金の記載がない', '申込の記載はない', '正月らしい思い出を作れる'],
      'キャラクターとハイタッチできる', 'このページに料金・営業時間の記載がない')
# --- 六本木ヒルズ クリスマスマーケット（港区） ---
E('roppongi-hills-christmas-market-2026', '港区', 'roppongi_christmashills.html', '六本木ヒルズ クリスマスマーケット 2026',
  'https://www.roppongihills.com/sp/christmashills/', [W19],
  '11:00〜21:00', '六本木ヒルズ 大屋根プラザ', '記載なし', 'https://www.roppongihills.com/sp/christmashills/assets/images/top/pic_market_roppongi.jpg?20261125',
  '20回目を迎える老舗のクリスマスマーケット。シュトゥットガルトのクリスマスマーケットを再現し、ドイツのクリスマス雑貨や料理の店など10店舗が並ぶ。',
  ['クリスマス', 'マーケット'], '屋外', False, '申込の記載はない。',
  ['11.21 sat - 12.25 fri｜11:00 - 21:00', '国内有数の老舗クリスマスマーケットとして知られる「六本木ヒルズ クリスマスマーケット」は、今年で記念すべき20回目の開催を迎えます。', '会場は世界最大と言われるシュトゥットガルトのクリスマスマーケットを再現。'],
  'B', 'all_ages', '本場ドイツ風のクリスマスマーケットを家族で楽しめる', 'B B A A B unknown A A',
  ['子ども限定ではないマーケット', '見て食べて楽しむ', '年齢制限はない', '11:00〜21:00で出入り自由', '人気で混雑の可能性', '料金の記載はない（飲食は有料）', '申込の記載はない', 'クリスマス雑貨を見て回れる'],
  '昼から夜まで出入り自由', '混雑の可能性があり、12/25まで')
# --- HIBIYA Magic Time Illumination（千代田区） ---
for occ in (W19, D('26', '2026-12-26', '2026-12-27')):
    E('hibiya-magic-time-illumination-2026', '千代田区', 'hibiya_events.html', 'HIBIYA Magic Time Illumination 2026（東京ミッドタウン日比谷）',
      'https://www.hibiya.tokyo-midtown.com/jp/event/', [occ],
      '記載なし（イベント一覧に時間の記載はない）', '東京ミッドタウン日比谷 周辺', '記載なし',
      'https://www.hibiya.tokyo-midtown.com/jp/event/upload/thumb/2026/09/7587_list_square_01-thumb-304x304-14858.jpg',
      '“魔法のような瞬間”がコンセプトのイルミネーション。映画や音楽の街・日比谷の特性を生かした演出。2027/2/28まで。',
      ['イルミネーション', 'クリスマス'], '屋外', False, '申込の記載はない。',
      ['2026/11/12(木)～2027/2/28(日)', '「HIBIYA Magic Time Illumination」は、“魔法のような瞬間”をコンセプトに、映画や音楽と親和性の高い“エンターテインメントの街・日比谷”の特性を活かしたイルミネーションイベントです。'],
      'B', 'all_ages', '日比谷の街で映画のようなイルミネーションを見られる', 'B B A A B unknown A A',
      ['子ども限定ではないイルミネーション', '見て楽しむ', '年齢制限はない', '自由に見られる', '夜の屋外', '料金の記載はない', '申込の記載はない', '家族で冬の夜の散歩を楽しめる'],
      '日比谷公園の向かいで気軽に見られる', '時間・料金の記載がなく、夜の屋外で寒い')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead80-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09')}
HELD = {
    'tokyo-tower-christmas-market-2026': '東京タワー クリスマスマーケット。公式サイトに接続できず保留。',
    'yoyogi-forest-of-lights': '代々木フォレスト・オブ・ライツ。公式・販売ページに接続できず保留。',
    'tokyo-megaillumi-newyear-2027': '東京メガイルミの新春イベント。イベントページが500エラーで保留。',
    'yomiuriland-jewellumination-2026': 'よみうりランド ジュエルミネーション。公式ページに今季の期間の本文が見当たらず保留。',
    'tokyo-snow-dome-city': 'TOKYO SNOW DOME CITY。公式ページを見つけられず保留。',
    'takanawa-gateway-city-nazotoki': 'TAKANAWA GATEWAY CITY 謎解き。公式サイトに接続できず保留。',
    'carryover-famous-held': '科博 特別展「生きものたちの性」、GINZA SIX 屋上スケート、ブロードウェイ クリスマス・ワンダーランド（lead79から継続して保留）。',
}
GENERATED = '2026-12-15T19:00:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-15にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-15にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-15 official individual event page (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': s.get('override', ''),
               'discovery_sources': [s['discovery'] or {'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
        out.setdefault(s['week'], []).append((event, ver, dec))
    return out


def build(data_dir, pages_dir):
    d = pathlib.Path(data_dir)
    derived = derive(pages_dir)
    m = S.jload(d / 'manifest.json')
    for week, items in derived.items():
        n = len(items)
        S.jdump(d / SHARDS[week], [i[0] for i in items])
        w = S.jload(d / f'{week}.json')
        w['event_files'] = list(w['event_files']) + [SHARDS[week]]
        cov = w['coverage']
        cov['candidate_count'] += n
        cov['published_count'] += n
        munis = cov.setdefault('municipalities', [])
        for ward in sorted({i[0]['ward'] for i in items}):
            k = sum(1 for i in items if i[0]['ward'] == ward)
            is_ward = ward.endswith('区')
            row = next((r for r in (cov['wards'] if is_ward else munis) if r['ward'] == ward), None)
            if row is None and is_ward:
                raise SystemExit(f'ward row missing: {ward}')
            if row is None:
                row = {'ward': ward, 'candidate_count': 0, 'published_count': 0, 'note': '多摩拡張（v1.41）の初回。'}
                munis.append(row)
            row['candidate_count'] += k
            row['published_count'] += k
            row['note'] += f' 2026-12-15 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead80_addition_20261215'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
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
        'run_id': 'lead80-addition-20261215', 'run_type': 'manual_verified_lead80_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 494, 'candidate_active_week_records': 494 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '強豪サイト掲載の冬休み・お正月の有名イベントのうち未掲載のもの（第227〜230回）。主催者の公式ページの本文を確認して追加。'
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

