#!/usr/bin/env python3
"""Leak-check follow-up additions: events missed by the site and found by the first leak-rate check (rounds 221-222, 2026-12-15).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '9cb1dabed79cd9a816332ea10ceadc095af5c81c'   # data-production after lead77 (468 active week records)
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
        _add(slug=slug,ward=ward,page=f'l78_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


Su27 = D('26', '2026-12-27')
JS = 'https://www.jsf.or.jp/event/'
# --- KITTE丸の内 サンタデー（千代田区） ---
E('kitte-marunouchi-santaday', '千代田区', 'kitte.html', 'KITTEにサンタがやってくる！「サンタデー」（KITTE丸の内）',
  'https://marunouchi.jp-kitte.jp/shop/white_kitte2026/', [S19],
  '4F 14:00〜14:30／1F 16:00〜16:30・18:30〜19:00／ダンスショー 17:10〜', 'KITTE丸の内 4F旧東京中央郵便局長室・1Fアトリウム',
  '参加・観覧無料', 'https://marunouchi.jp-kitte.jp/cmsdata/pr/hdt-whitekitte2026/fig_photospot.png',
  'サンタクロースと一緒に過ごす1日限定の企画。フォトスポットでのフォトタイムと、サンタが加わるダンスショーがある。整理券は当日各回15分前に会場で配布予定。',
  ['クリスマス', 'サンタ', '写真撮影'], '屋内', False, '申込不要。整理券を当日各回15分前に開催場所で配布予定（混雑時は早まる場合あり）。',
  ['ＫＩＴＴＥにサンタがやってくる！「サンタデー」', 'サンタクロースと一緒に過ごす特別な一日！', '開催日時2026年12月19日(土)', '当日各回15分前に開催場所にて配布予定'],
  'B', 'all_ages', 'サンタと記念撮影やダンスショーを楽しめる', 'B A B B B A B A',
  ['子ども限定ではないが家族で楽しめる企画', 'サンタとの撮影やダンスに参加できる', '年齢制限の記載はない', '回ごとに30分程度', '東京駅前の商業施設で混雑の可能性', '参加・観覧無料', '整理券制（当日配布）', 'クリスマスの思い出を作れる'],
  '無料でサンタと写真を撮れる', '整理券制で、混雑により配布が早まる場合がある')
# --- 東京ドームホテル ウルトラヒーローズ（文京区） ---
E('tokyodome-hotel-ultraheroes-xmas', '文京区', 'dome_ultra.html', 'ウルトラヒーローズクリスマスファミリーパーティ2026（東京ドームホテル）',
  'https://www.tokyodome-hotels.co.jp/event/ultraheroes-christmas/', [Su20],
  '第1回10:30〜／第2回13:45〜／第3回17:00〜（入場受付・お食事開始）', '東京ドームホテル B1 大宴会場「天空」',
  'S席 大人16,000円・子ども（3歳〜小学生）11,000円／A席 大人14,000円・子ども9,000円（食事・飲物・ショー込み）',
  'https://www.tokyodome-hotels.co.jp/event/mv_urutoraman-party2609_01.webp',
  'ウルトラヒーローのオリジナルショー、ハイタッチ会、写真撮影会とホテルのブッフェを楽しむクリスマス企画。子ども料金には写真撮影券とプレゼントが付く。',
  ['ヒーローショー', 'クリスマス', '食事'], '屋内', True, 'A席の再追加販売は12/15〜12/17に電話予約限定（先着、定員になり次第終了）。',
  ['ウルトラヒーローズクリスマスファミリーパーティ2026', '開催日2026年12月20日(日)', 'S席 お子様 （3歳～小学生） ¥11,000', '【A席再追加販売受付(先着)】 ※電話予約限定', '2026年12月15日(火)～12月17日(木)'],
  'B', 'child_program', 'ヒーローショーと撮影会を家族で楽しめる', 'A A A B B C C A',
  ['子ども料金と子ども向け特典がある', 'ハイタッチ会と写真撮影会がある', '3歳〜小学生の料金区分', '約2時間半の回制', '屋内の宴会場', '子ども9,000円〜と高額', '電話予約限定の先着販売', 'ヒーロー好きの子に特別な体験'],
  'ヒーローとハイタッチや撮影ができる', '高額で、電話予約の先着販売のみ')
# --- 科学技術館 おきなわサンゴ工作（千代田区） ---
SANGO_D = '沖縄のサンゴ・貝殻・琉球ガラスのかけらを使って作品を作るワークショップ。作品は4種類から選ぶ。各回10名、約30分。優先予約制で当日受付もある。'
SANGO_W = ['対象年齢の記載はない', '工作で作品を作る', '年齢の記載はない', '約30分の回が1日7回', '屋内の科学館', '2,750円〜と入館料が必要', '優先予約制（当日受付あり）', 'サンゴについて学びながら作れる']
for occ, page, dq in ((Su20, 'jsf_sango_202612.html', '開催日: 2026年12月20日(日)、27日(日)'), (Su27, 'jsf_sango_202612.html', '開催日: 2026年12月20日(日)、27日(日)'),
                      (D('109', '2027-01-10', '2027-01-11'), 'jsf_sango_202701.html', '2027年1月10日(日)～1月11日(月･成人の日)')):
    E('jsf-okinawa-sango-craft', '千代田区', page, 'おきなわサンゴ工作（科学技術館）', JS + ('okinawa-sango-202612.html' if '202612' in page else 'okinawa-sango-202701.html'), [occ],
      '10:00〜16:00の毎正時に開始（各回約30分）', '科学技術館 2階C室前 イベントスペース', '2,750円〜（作品により異なる、入館料別）',
      'https://www.jsf.or.jp/wp-content/uploads/2026/12/okinawa-sango-202612.webp', SANGO_D, ['工作', 'ワークショップ'], '屋内', True,
      '優先予約制（予約は各回開始1時間前まで）。当日受付は各回開始5分前、予約状況により受付できない場合あり。',
      ['沖縄のサンゴ・貝殻・琉球ガラスのかけらを使い、想像力を学べるワークショップを開催します。', dq, '2,750円(税込)～※入館料別', '締め切りは開催当日各回開始時刻の1時間前です。'],
      'B', 'unspecified', 'サンゴや貝殻を使った工作を親子で楽しめる', 'B A unknown A A C B A', SANGO_W,
      'サンゴや貝殻を自由に飾って作品を作れる', '参加費2,750円〜に加えて入館料が必要')
KAIGA_D = '水彩筆ペンで海のいきものをテーマに描き、琉球ガラスや貝殻を取り入れて作品を作る絵画教室。5歳以上、各回6名。整理券は当日9:45から会場で配布。'
KAIGA_W = ['5歳以上が対象', '絵を描いて作品を作る', '5歳以上と明記', '約45分', '屋内の科学館', '3,300円と入館料が必要', '当日の整理券（先着順）', '海の生き物を描いて楽しめる']
for occ, page, dq in ((Su27, 'jsf_sangokaiga_202612.html', '2026年12月27日(日)'), (D('109', '2027-01-11'), 'jsf_sangokaiga_202701.html', '2027年1月11日(月･成人の日)')):
    E('jsf-sango-kaiga', '千代田区', page, '絵画教室体験「きらめくサンゴの世界」（科学技術館）', JS + ('okinawa-sangokaiga-202612.html' if '202612' in page else 'okinawa-sangokaiga-202701.html'), [occ],
      '10:15〜11:00／14:15〜15:00', '科学技術館 2階C室前 イベントスペース', '3,300円（入館料別）',
      'https://www.jsf.or.jp/wp-content/uploads/2026/12/okinawa-sangokaiga-202612.webp', KAIGA_D, ['工作', '絵画'], '屋内', False,
      '整理券制（先着順）。当日9:45から会場で配布。',
      ['水彩筆ペンで描こう！絵画教室体験「きらめくサンゴの世界」', dq, '各回6名 ※対象：5歳以上', '※整理券は、当日9：45～会場にて配布します。', '3,300円(税込) ※入館料別'],
      'B', 'age_eligible', '5歳以上が海の生き物の絵を描ける', 'B A A A A C B A', KAIGA_W,
      '5歳から本格的な絵画体験ができる', '各回6名と少なく、3,300円と入館料が必要')
# --- 江戸東京博物館 お正月開館（墨田区） ---
E('edohaku-newyear-free', '墨田区', 'edohaku_newyear.html', '江戸東京博物館 お正月開館（常設展示室 観覧無料）',
  'https://www.edo-tokyo-museum.or.jp/news/news-new-year-2026-2027.html', [J1],
  '開館時間内（この告知に時刻の記載はない）', '江戸東京博物館 常設展示室', '常設展示室は無料（特別展「円山応挙」は通常料金）', '',
  '1/2・1/3はお正月開館で、常設展示室の観覧料が無料。特別展は無料の対象外。12/25〜1/1は全館休館。',
  ['博物館', 'お正月', '無料'], '屋内', False, '申込の記載はない。1/2・1/3の団体見学の予約は休止。',
  ['また、2027年1月2日（土）・3日（日）は、お正月開館いたします。', 'お正月開館の2日間は、常設展示室の観覧料が無料となります。', '江戸東京博物館は、2026年12月25日（金）から2027年1月1日（金・祝）まで、全館休館いたします。'],
  'B', 'all_ages', '正月に無料で江戸と東京の歴史展示を見られる', 'C unknown B A B A A B',
  ['子ども向け企画ではない一般の展示', '体験内容の記載はない', '年齢制限はない', '自由に見学できる', '正月の混雑の可能性', '常設展は無料', '申込不要', '家族で歴史に触れられる'],
  '正月の2日間、常設展示室を無料で見られる', '子ども向けの企画ではなく、正月で混雑の可能性')
# --- 立川市 新春子ども凧あげ大会 ---
E('tachikawa-kodomo-takoage', '立川市', 'tachikawa_kite.html', '新春子ども凧あげ大会（立川市）',
  'https://www.tachikawa-chiikibunka.or.jp/b10-20270109/', [S109],
  '10:00〜13:00（受付は12:30まで、雨天中止）', '多摩川河川敷市民運動場（柴崎福祉会館南側）', '無料（ビニール凧キットは1個50円、300個限定）', '',
  '自作または市販の凧を持って凧あげをする。上手にあがった子や絵がきれいな子を表彰。参加する子どもにお菓子の配布あり。',
  ['凧あげ', 'お正月', '外遊び'], '屋外', False, '申込の記載はない。凧は持参（ビニール凧キットを1個50円で配布、300個限定）。',
  ['開催日：2027年1月9日(土曜日)10:00～13:00 ※雨天中止', '広い場所で凧あげをしましょう！自作または市販の凧をお持ちください。', '参加する子どもにお菓子の配布をします♪', '◆ビニール凧キット300個限定(1個50円)で希望者へ配布します。'],
  'A', 'child_program', '子どもが広い河川敷で凧あげをして表彰も受けられる', 'A A A A B A A A',
  ['子どもの凧あげ大会', '自分で凧をあげる', '子ども向けと明記', '受付12:30まで出入り自由', '河川敷で駅から徒歩15分', '参加無料', '申込不要', '正月らしい外遊びができる'],
  '無料で凧あげ大会に参加できる', '雨天中止で、河川敷は駅から徒歩15分')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead78-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09')}
HELD = {
    'katsushika-lib-routine-ohanashi': '葛飾区立図書館の定例おはなし会。2026-12-15 利用者判断で掲載しない。',
    'kita-childrens-centers-pdf': '北区の児童館だより（PDF）。画像では読めるが、行事名が画像化されていて本文引用ができないため見送り（赤羽西児童館 1/9 ふぁみりータイム等）。',
    'camp-nozokimi-20270117': 'CAMPのぞきみ冒険隊（千代田区・1/17）。主催の公式サイトが503で本文を確認できない。',
    'famicle-oshogatsu-20270107': 'FamiCle+ お正月イベント（品川区・1/7）。主催者の公式ページを見つけられず、平日開催。',
    'lalaport-tachikawa-santa-parade': 'ららぽーと立川立飛 ちびっこサンタパレード。参加に1,000円以上のレシート提示が必要なため見送り。',
    'unconfirmed-leak-samples': '満足院コンサート・マママルシェからすやま（12月）・松島コミュニティ会館おみせやさんごっこ・立川キッズのクリスマスパーティは、2026年の公式情報を確認できなかった。',
}
GENERATED = '2026-12-15T13:00:00+09:00'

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
        run['lead78_addition_20261215'] = {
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
        'run_id': 'lead78-addition-20261215', 'run_type': 'manual_verified_lead78_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 468, 'candidate_active_week_records': 468 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '最初の漏れ率測定で見つかった未掲載イベント（第221〜222回）。主催者の公式ページの本文を確認して追加。'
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

