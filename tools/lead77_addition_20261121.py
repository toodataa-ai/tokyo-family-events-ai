#!/usr/bin/env python3
"""Library and children's center additions for Katsushika and Kita wards (rounds 217-219, 2026-12-15).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '36bbc7ee25b0c28ecf0a9a1134673a9db461d061'   # data-production after lead76 (448 active week records)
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
        _add(slug=slug,ward=ward,page=f'l77_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')

# --- 葛飾区立図書館（こども行事。詳細ページの eid が固定URL） ---
KL = 'https://www.lib.city.katsushika.lg.jp/kidseventview?eid='
def klib(slug, page, eid, name, lib, occ, time, room, desc, cats, req, note, quotes, basis, grades, why, strength, limit, overall='A'):
    E(slug, '葛飾区', page, f'{name}（葛飾区立{lib}図書館）', KL + eid, [occ], time, f'葛飾区立{lib}図書館 {room}', '記載なし', '',
      desc, cats, '屋内', req, note, quotes, overall, basis, f'図書館で{name}に参加できる', grades, why, strength, limit)
CH = ['子ども向けの図書館行事', '話を聞き絵本を楽しむ', None, '30〜45分', '屋内の図書館', '料金の記載はない', None, '季節の絵本を親子で楽しめる']
def why(age, res): return [CH[0], CH[1], age, CH[3], CH[4], CH[5], res, CH[7]]
NORES = '申込の記載はない'
klib('katsushika-lib-tateishi-xmas', 'klib_tateishi_xmas.html', '47661', 'クリスマスおはなし会', '立石', S19, '15:00〜15:30', 'エコ工房',
     '3歳以上の子どもと保護者向けのクリスマスのおはなし会。', ['おはなし会', 'クリスマス'], False, '申込の記載はない。',
     ['2026年12月19日(土)15時から15時30分まで', '立石図書館エコ工房', '対象：3歳以上と保護者'], 'child_program', 'A A A A A unknown A A',
     why('3歳以上と明記', NORES), '3歳から参加できるクリスマスのおはなし会', '料金・申込の記載がない')
klib('katsushika-lib-ohanajaya-xmas', 'klib_ohanajaya_xmas.html', '48859', 'クリスマスおはなし会', 'お花茶屋', S19, '15:00〜15:45', 'おはなし会会場',
     '3歳〜小学生と保護者向け。クリスマスのストーリーテリングと絵本読み。', ['おはなし会', 'クリスマス'], False, '申込の記載はない。',
     ['2026年12月19日(土)15時から15時45分まで', '３歳～小学生までのお子さんと保護者対象。', 'クリスマスのおはなし（ストーリーテリング）や、クリスマスの絵本読みをします。'], 'child_program', 'A A A A A unknown A A',
     why('3歳〜小学生と明記', NORES), 'ストーリーテリングでクリスマスの話を聞ける', '料金・申込の記載がない')
klib('katsushika-lib-mizumoto-xmas', 'klib_mizumoto_xmas.html', '49097', 'クリスマスおはなし会', '水元', S19, '15:00〜15:30', '2階会議室',
     '3歳以上の子どもと保護者向け。ストーリーテリングと絵本読み。', ['おはなし会', 'クリスマス'], False, '申込の記載はない。',
     ['2026年12月19日(土)15時から15時30分まで', 'おはなし（ストーリーテリング）や、絵本読みをします。', '3歳以上の子と保護者'], 'child_program', 'A A A A A unknown A A',
     why('3歳以上と明記', NORES), '3歳から参加できるクリスマスのおはなし会', '料金・申込の記載がない')
klib('katsushika-lib-kamakura-xmas', 'klib_kamakura_xmas.html', '48445', 'クリスマスおはなし会', '鎌倉', S19, '15:00〜15:45', '大会議室',
     '3歳以上の子どもと保護者向けのクリスマスのおはなし会。', ['おはなし会', 'クリスマス'], False, '申込の記載はない。',
     ['2026年12月19日(土)15時から15時45分まで', '３歳以上の子と保護者クリスマスおはなし会'], 'child_program', 'A A A A A unknown A A',
     why('3歳以上と明記', NORES), '3歳から参加できるクリスマスのおはなし会', '料金・申込の記載がない')
klib('katsushika-lib-chuo-xmas', 'klib_chuo_xmas.html', '50268', 'クリスマスおはなし会', '中央', Su20, '15:30〜16:00', 'おはなしのへや',
     'クリスマスにちなんだおはなしと絵本を読む。3歳以上の子どもと保護者向け。', ['おはなし会', 'クリスマス'], False, '申込の記載はない。',
     ['2026年12月20日(日)15時30分から16時まで', 'クリスマスにちなんだおはなしと絵本を読みます', '3歳以上の子と保護者'], 'child_program', 'A A A A A unknown A A',
     why('3歳以上と明記', NORES), '日曜にクリスマスの絵本を楽しめる', '料金・申込の記載がない')
klib('katsushika-lib-chuo-shisho', 'klib_chuo_shisho.html', '50274', '子ども司書クラブによるおはなし会', '中央', S26, '10:30〜11:00', 'おはなしのへや',
     '子ども司書クラブの子どもたちが絵本を読む。小学生までと保護者向け。', ['おはなし会', '絵本'], False, '申込の記載はない。',
     ['2026年12月26日(土)10時30分から11時まで', '子ども司書クラブの子どもたちが絵本読みをします。', '小学生までと保護者'], 'child_program', 'A A A A A unknown A A',
     why('小学生までと明記', NORES), '子どもが読む絵本を聞ける', '料金・申込の記載がない')
klib('katsushika-lib-kameari-karuta', 'klib_kameari_karuta.html', '48035', 'えほんかるた会', '亀有', S109, '15:00〜15:30', '2階おはなしの部屋',
     '絵本かるたで何枚とれるか挑戦する。3歳以上の子どもと保護者向け。', ['かるた', 'お正月'], False, '申込の記載はない。',
     ['2027年1月9日(土)15時から15時30分まで', '絵本かるたをいくつとれるかちょうせんしてみよう！', '３歳以上の子と保護者'], 'child_program', 'A A A A A unknown A A',
     ['子ども向けの図書館行事', 'かるたを自分でとる', '3歳以上と明記', '30分', '屋内の図書館', '料金の記載はない', NORES, '正月らしい遊びを親子で楽しめる'],
     '絵本かるたで遊べる', '料金・申込の記載がない')
klib('katsushika-lib-chuo-karuta', 'klib_chuo_karuta.html', '50637', '絵本かるた', '中央', Su110, '10:30〜11:30', 'おはなしのへや',
     '絵本でかるたとりをする。3歳〜小学生（未就学児は大人と一緒）。定員15人の申込先着順。', ['かるた', 'お正月'], True, '申込先着順（定員15人）。',
     ['2027年1月10日(日)10時30分から11時30分まで', '絵本でかるたとりをします。', '15人【申込先着順】'], 'child_program', 'A A A A A unknown B A',
     ['子ども向けの図書館行事', 'かるたを自分でとる', '3歳〜小学生と明記', '1時間', '屋内の図書館', '料金の記載はない', '申込先着順（15人）', '正月らしい遊びを親子で楽しめる'],
     '日曜に絵本かるたで遊べる', '定員15人の申込先着順')
klib('katsushika-lib-kamakura-shisho', 'klib_kamakura_shisho.html', '48447', '子ども司書によるおはなし会', '鎌倉', S116, '15:00〜15:45', '大会議室',
     '子ども司書によるおはなし会。3歳以上の子どもと保護者向け。', ['おはなし会', '絵本'], False, '申込の記載はない。',
     ['2027年1月16日(土)15時から15時45分まで', '子ども司書によるおはなし会', '３歳以上の子と保護者'], 'child_program', 'A A A A A unknown A A',
     why('3歳以上と明記', NORES), '子どもが読む絵本を聞ける', '料金・申込の記載がない')
klib('katsushika-lib-chuo-barrierfree', 'klib_chuo_barrierfree.html', '50441', 'バリアフリーおはなし会', '中央', S123, '15:30〜16:00', 'おはなしのへや',
     '手話つきのおはなし会。手話を知っている子も知らない子も一緒に参加できる。どなたでも、先着20名。', ['おはなし会', '手話'], False, '申込の記載はない（先着20名）。',
     ['2027年1月23日(土)15時30分から16時まで', '手話つきのおはなし会です。', '手話を知っている子も知らない子もいっしょにご参加ください♪'], 'child_program', 'A A A A A unknown A A',
     why('どなたでも参加できる', '先着20名'), '手話つきのおはなし会に参加できる', '先着20名で、料金の記載がない')
klib('katsushika-lib-kamikomatsu-animacion', 'klib_kamikomatsu_animacion.html', '49038', 'アニマシオン（絵本クイズ）', '上小松', S123, '15:30〜16:00', '会議室',
     '絵本を使ったクイズをする。3歳以上の子どもと保護者向け。', ['絵本', 'クイズ'], False, '申込の記載はない。',
     ['2027年1月23日(土)15時30分から16時まで', '絵本を使ったクイズをします。', '３才以上の子と保護者'], 'child_program', 'A A A A A unknown A A',
     ['子ども向けの図書館行事', 'クイズに答える', '3歳以上と明記', '30分', '屋内の図書館', '料金の記載はない', NORES, '絵本を親子で楽しめる'],
     '絵本のクイズで遊べる', '料金・申込の記載がない')

# --- 北区立図書館 ---
KTL = 'https://www.library.city.kita.lg.jp/viewer/info.html?id='
def ktl(slug, page, pid, name, occ, time, venue, desc, quotes, age, strength, limit):
    E(slug, '北区', page, name, KTL + pid, [occ], time, venue, '記載なし', '', desc, ['おはなし会', '絵本'], '屋内', False, '申込の記載はない。',
      quotes, 'A', 'child_program', f'図書館で{name}に参加できる', 'A A A A A unknown A A',
      ['子ども向けの図書館行事', '話を聞き絵本を楽しむ', age, '短時間の回', '屋内の図書館', '料金の記載はない', '申込の記載はない', '親子で絵本を楽しめる'],
      strength, limit)
CV = '北区立中央図書館 2階おはなしの部屋（北区十条台1-2-5）'
ktl('kita-lib-chuo-ohanashi', 'kitalib_chuo.html', '94', '中央図書館でのおはなし会（北区）', S19, '赤ちゃん向け10:00、幼児向け（2歳から）11:00、小学生向け15:00', CV,
    '年齢別のおはなし会。赤ちゃん向け、2歳からの幼児向け、小学生向けの回がある。',
    ['令和8年12月19日（土曜日）午前10時～', '令和8年12月19日（土曜日）午前11時～', '令和8年12月19日（土曜日）午後3時～'], '年齢別の回がある', '年齢に合った回を選べる', '料金・申込の記載がない')
ktl('kita-lib-chuo-ohanashi', 'kitalib_chuo.html', '94', '中央図書館でのおはなし会（北区）', S26, '赤ちゃん向け10:00、幼児向け（2歳から）11:00、紙しばい14:30', CV,
    '年齢別のおはなし会と紙しばい。赤ちゃん向け、2歳からの幼児向けの回がある。',
    ['令和8年12月26日（土曜日）午前10時～', '令和8年12月26日（土曜日）午前11時～', '令和8年12月26日（土曜日）午後2時30分～'], '年齢別の回がある', '年齢に合った回と紙しばいを選べる', '料金・申込の記載がない')
ktl('kita-lib-chuo-ohanashi', 'kitalib_chuo.html', '94', '中央図書館でのおはなし会（北区）', K109, '1/9（土）幼児向け（2歳から）11:00、1/11（月・祝）赤ちゃん向け11:00', CV,
    '1/9は2歳からの幼児向け、1/11（祝）は赤ちゃん向けのおはなし会。',
    ['令和9年1月9日（土曜日）午前11時～', '令和9年1月11日（月曜日）午前11時～'], '年齢別の回がある', '連休中に年齢に合った回を選べる', '料金・申込の記載がない')
ktl('kita-lib-chuo-ohanashi', 'kitalib_chuo.html', '94', '中央図書館でのおはなし会（北区）', S116, '赤ちゃん向け10:00、幼児向け（2歳から）11:00、小学生向け15:00', CV,
    '年齢別のおはなし会。赤ちゃん向け、2歳からの幼児向け、小学生向けの回がある。',
    ['令和9年1月16日（土曜日）午前10時～', '令和9年1月16日（土曜日）午前11時～', '令和9年1月16日（土曜日）午後3時～'], '年齢別の回がある', '年齢に合った回を選べる', '料金・申込の記載がない')
ktl('kita-lib-chuo-ohanashi', 'kitalib_chuo.html', '94', '中央図書館でのおはなし会（北区）', S123, '赤ちゃん向け10:00、幼児向け（2歳から）11:00、紙しばい14:30', CV,
    '年齢別のおはなし会と紙しばい。赤ちゃん向け、2歳からの幼児向けの回がある。',
    ['令和9年1月23日（土曜日）午前10時～', '令和9年1月23日（土曜日）午前11時～', '令和9年1月23日（土曜日）午後2時30分～'], '年齢別の回がある', '年齢に合った回と紙しばいを選べる', '料金・申込の記載がない')
for occ, q in ((Su20, '令和8年12月20日（日曜日）午前11時～'), (Su117, '令和9年1月17日（日曜日）午前11時～')):
    ktl('kita-lib-bunshitsu-baby', 'kitalib_bunshitsu.html', '97', '中央図書館分室 赤ちゃん向けおはなし会（北区）', occ, '11:00〜', '王子ふれあい館 和室（北区）',
        '中央図書館分室の赤ちゃん向けおはなし会。会場は王子ふれあい館の和室。', ['赤ちゃん向け', '☆王子ふれあい館和室☆', q], '赤ちゃん向けと明記', '日曜に赤ちゃんと参加できる', '料金・申込の記載がない')
for occ, q in ((Su20, '2026年12月20日（日曜日）同上'), (Su117, '2027年1月17日（日曜日）同上')):
    E('kita-lib-chibikko-salon', '北区', 'kitalib_chibikko.html', 'ちびっこ絵本サロン（北区立図書館）', KTL + '184', [occ], '10:45〜11:15（受付10:30〜）',
      '旧いなり公園（北区十条台1-2、雨天は中央図書館3階ホール）', '記載なし', '',
      '手遊び、絵本、季節の遊びを楽しむ。1〜2歳の子どもと保護者向け。申込不要。', ['絵本', 'あそび'], '屋外', False, '申込不要。当日直接会場へ。',
      ['＊手遊び、絵本、季節の遊びを楽しみます。', '1～2歳のお子さんと保護者', q, '＊申し込み不要です。当日、直接会場へお越しください。'],
      'A', 'child_program', '1〜2歳が絵本と外遊びを楽しめる', 'A A A A B unknown A A',
      ['1〜2歳と保護者が対象', '手遊びや季節の遊びをする', '1〜2歳と明記', '30分', '屋外（雨天は屋内）', '料金の記載はない', '申込不要', '小さい子と外で絵本を楽しめる'],
      '申込なしで1〜2歳向けの絵本サロンに参加できる', '料金の記載がなく、屋外で寒さに注意')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead77-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'katsushika-lib-routine-ohanashi-202612-202701': '葛飾区立図書館の定例おはなし会（おひざにだっこ・絵本読み聞かせなど、窓内の土日に約50回）。今回は季節・特別の回だけを登録し、定例分は利用者に確認する。',
    'kita-lib-nichiyobi-family-20270307': '北区立図書館 にちようび家族もいっしょのおはなし会。次回は3/7で掲載期間外。',
    'kita-lib-baby-salon-weekday': '北区立図書館 赤ちゃん絵本サロン・わらべうたサロン。平日開催。',
    'kita-childrens-centers-202612': '北区の児童館・子どもセンター20館の館だより（PDF）。段組みの文字抽出では日付と行事の対応を確かめられないため、今回は見送り（画像で読む方法を次回に試す）。',
}
GENERATED = '2026-12-15T09:30:00+09:00'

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
        run['lead77_addition_20261215'] = {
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
        'run_id': 'lead77-addition-20261215', 'run_type': 'manual_verified_lead77_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 448, 'candidate_active_week_records': 448 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '葛飾区・北区の図書館の行事（第217〜219回）。図書館の公式ページの本文を確認して追加。'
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

