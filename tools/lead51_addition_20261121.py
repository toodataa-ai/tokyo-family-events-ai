#!/usr/bin/env python3
"""11 weekly records from official pages (2026-11-29 scheduled daily update).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'da3d78c11be0ed7293072d619620c32d9d031417'   # data-production after lead50 (1010 active week records)
CHECKED = '2026-11-29'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この11件は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED


def _page_text(path):
    """Like suginami page_text, but falls back to the whole document when a page has no early <h1>."""
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    i = raw.find('<h1')
    raw = raw[i:] if 0 <= i < 20000 else raw   # SPA pages (event site) put the only <h1> after the body; use the whole document
    raw = S.re.sub(r'<(script|style).*?</\1>', '', raw, flags=S.re.S)
    raw = S.re.sub(r'<br\s*/?>|</(p|li|tr|dt|dd|h\d|div|th|td)>', '\n', raw)
    return S.re.sub(r'\s+', '', S.html.unescape(S.re.sub(r'<[^>]+>', '', raw)))



def _ax(ct, it, af, st, bu, co, re_, fv):
    return {'child_target': ct, 'interactivity': it, 'age_fit': af, 'stay_flexibility': st, 'burden': bu, 'cost': co, 'reservation': re_, 'family_value': fv}


SPECS_RAW = [{'id': 'verified-20261128-sumida-oedo-shokunin',
  'week': '2026-11-28',
  'ward': '墨田区',
  'page': 'l51_sumida.html',
  'name': '大江戸すみだ職人展2026',
  'url': 'https://visit-sumida.jp/event/oedosumida2026/',
  'date': '2026-11-28',
  'end': '2026-11-29',
  'period': '11/28・11/29（会期11/28〜12/6、11/30休館）',
  'time': '10:00〜16:30',
  'venue': 'すみだ北斎美術館 MARUGEN100・緑町公園（墨田区亀沢）',
  'price': '入場無料。工芸体験は有料（例：1,100円〜、内容は日で異なる）。',
  'image': 'https://visit-sumida.jp/cms/wp-content/uploads/2026/10/oedo_A4_261015_ページ_1-scaled.jpg',
  'description': '墨田の職人の製作実演を見たり、職人と話したりできる体験型の展示会。有料の工芸体験（レザーのスマホケース作り・木版画摺り・ミニ屏風作りなど、日によって内容が変わる）や作品の販売もある。',
  'categories': ['体験・ワークショップ', '親子・地域体験'],
  'indoor_outdoor': '屋内・屋外',
  'reservation': {'required': False, 'note': '入場は申込不要。工芸体験は事前予約または当日受付。'},
  'quotes': ['期間2026年11月28日～2026年12月06日',
             '会場すみだ北斎美術館MARUGEN100/緑町公園',
             '入場料無料休館日11月30日（月）',
             '【木版画摺り体験】料金：1,100円（税込）'],
  'overall': 'B',
  'basis': 'all_ages',
  'child_activity': True,
  'reason': '子どもから大人まで楽しめる工芸体験と職人の実演がある、入場無料の展示会。工芸体験は別料金。',
  'axes': {'child_target': ('B', '子どもから大人までが対象の展示会'),
           'interactivity': ('A', '工芸体験や職人との会話ができる'),
           'age_fit': ('B', '体験ごとの対象年齢は案内を確認する必要がある'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('B', '屋内と公園の会場で、体験は時間の枠がある'),
           'cost': ('B', '入場無料で体験は有料'),
           'reservation': ('A', '入場は申込不要'),
           'family_value': ('A', '親子で伝統工芸の実演と体験に触れられる')},
  'strengths': ['職人の実演を無料で見られ、親子で工芸体験もできる'],
  'limitations': ['工芸体験は有料で内容が日によって変わる'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [{'url': 'https://prtimes.jp/main/html/rd/p/000000007.000128106.html',
             'page': 'l51_sumida_pr.html',
             'q': 'お子様から大人まで楽しめる体験が勢揃いしています'}],
  'discovery': None,
  'comparison': '総合B（11/28・大江戸すみだ職人展2026）：職人の実演を無料で見られ、親子で工芸体験もできる。注意点は「工芸体験は有料で内容が日によって変わる」こと。'},
 {'id': 'verified-20261205-sumida-oedo-shokunin',
  'week': '2026-12-05',
  'ward': '墨田区',
  'page': 'l51_sumida.html',
  'name': '大江戸すみだ職人展2026',
  'url': 'https://visit-sumida.jp/event/oedosumida2026/',
  'date': '2026-12-05',
  'end': '2026-12-06',
  'period': '12/5・12/6（会期11/28〜12/6、11/30休館）',
  'time': '10:00〜16:30',
  'venue': 'すみだ北斎美術館 MARUGEN100・緑町公園（墨田区亀沢）',
  'price': '入場無料。工芸体験は有料（例：1,100円〜、内容は日で異なる）。',
  'image': 'https://visit-sumida.jp/cms/wp-content/uploads/2026/10/oedo_A4_261015_ページ_1-scaled.jpg',
  'description': '墨田の職人の製作実演を見たり、職人と話したりできる体験型の展示会。有料の工芸体験（根付作り・錫の豆皿作り・友禅染めなど、日によって内容が変わる）や作品の販売もある。',
  'categories': ['体験・ワークショップ', '親子・地域体験'],
  'indoor_outdoor': '屋内・屋外',
  'reservation': {'required': False, 'note': '入場は申込不要。工芸体験は事前予約または当日受付。'},
  'quotes': ['期間2026年11月28日～2026年12月06日',
             '会場すみだ北斎美術館MARUGEN100/緑町公園',
             '入場料無料休館日11月30日（月）',
             '【ハンカチで友禅体験】料金：1枚1,500円（税込）'],
  'overall': 'B',
  'basis': 'all_ages',
  'child_activity': True,
  'reason': '子どもから大人まで楽しめる工芸体験と職人の実演がある、入場無料の展示会。工芸体験は別料金。',
  'axes': {'child_target': ('B', '子どもから大人までが対象の展示会'),
           'interactivity': ('A', '工芸体験や職人との会話ができる'),
           'age_fit': ('B', '体験ごとの対象年齢は案内を確認する必要がある'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('B', '屋内と公園の会場で、体験は時間の枠がある'),
           'cost': ('B', '入場無料で体験は有料'),
           'reservation': ('A', '入場は申込不要'),
           'family_value': ('A', '親子で伝統工芸の実演と体験に触れられる')},
  'strengths': ['職人の実演を無料で見られ、親子で工芸体験もできる'],
  'limitations': ['工芸体験は有料で内容が日によって変わる'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [{'url': 'https://prtimes.jp/main/html/rd/p/000000007.000128106.html',
             'page': 'l51_sumida_pr.html',
             'q': 'お子様から大人まで楽しめる体験が勢揃いしています'}],
  'discovery': None,
  'comparison': '総合B（12/5・大江戸すみだ職人展2026）：職人の実演を無料で見られ、親子で工芸体験もできる。注意点は「工芸体験は有料で内容が日によって変わる」こと。'},
 {'id': 'verified-20261206-setagaya-kamikitazawa-wakuwaku',
  'week': '2026-12-05',
  'ward': '世田谷区',
  'page': 'l51_waku.html',
  'name': '上北沢児童館「わくわくひろば」（12/6の回）',
  'url': 'https://www.city.setagaya.lg.jp/03083/37189.html',
  'date': '2026-12-06',
  'end': '2026-12-06',
  'period': '12/6',
  'time': '10:00〜11:30',
  'venue': '上北沢児童館 プレイルーム（世田谷区）',
  'price': '無料',
  'image': '',
  'description': '0歳から就学前の子と保護者が自由に遊べる日曜のひろば。乳幼児向けの遊具があり、最後に手遊びや読み聞かせがある。',
  'categories': ['体験・ワークショップ', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': False, 'note': '申込不要・当日来館。'},
  'quotes': ['2026年12月6日（日曜日）', '0歳～就学前のお子さんとその保護者費用・料金無料', '乳幼児さんが楽しめる遊具を用意しています。', '最後に職員の手遊びや読み聞かせもあります。'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '就学前の子と保護者向けの日曜の遊びのひろばで、無料・申込不要で遊具と読み聞かせを楽しめる。',
  'axes': {'child_target': ('A', '就学前の子と保護者が対象'),
           'interactivity': ('A', '遊具で遊び手遊びに参加する'),
           'age_fit': ('A', '0歳から就学前向け'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('A', '屋内の午前の短時間'),
           'cost': ('A', '無料'),
           'reservation': ('A', '申込不要'),
           'family_value': ('A', '親子で日曜に遊べる')},
  'strengths': ['乳幼児が日曜に無料・申込不要で遊具と読み聞かせを楽しめる'],
  'limitations': ['小学生以上は対象外な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/6・上北沢児童館「わくわくひろば」（12/6の回））：乳幼児が日曜に無料・申込不要で遊具と読み聞かせを楽しめる。注意点は「小学生以上は対象外な」こと。'},
 {'id': 'verified-20261220-setagaya-kamikitazawa-wakuwaku',
  'week': '2026-12-19',
  'ward': '世田谷区',
  'page': 'l51_waku.html',
  'name': '上北沢児童館「わくわくひろば」（12/20の回）',
  'url': 'https://www.city.setagaya.lg.jp/03083/37189.html',
  'date': '2026-12-20',
  'end': '2026-12-20',
  'period': '12/20',
  'time': '10:00〜11:30',
  'venue': '上北沢児童館 プレイルーム（世田谷区）',
  'price': '無料',
  'image': '',
  'description': '0歳から就学前の子と保護者が自由に遊べる日曜のひろば。乳幼児向けの遊具があり、最後に手遊びや読み聞かせがある。',
  'categories': ['体験・ワークショップ', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': False, 'note': '申込不要・当日来館。'},
  'quotes': ['2026年12月20日（日曜日）',
             '0歳～就学前のお子さんとその保護者費用・料金無料',
             '乳幼児さんが楽しめる遊具を用意しています。',
             '最後に職員の手遊びや読み聞かせもあります。'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '就学前の子と保護者向けの日曜の遊びのひろばで、無料・申込不要で遊具と読み聞かせを楽しめる。',
  'axes': {'child_target': ('A', '就学前の子と保護者が対象'),
           'interactivity': ('A', '遊具で遊び手遊びに参加する'),
           'age_fit': ('A', '0歳から就学前向け'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('A', '屋内の午前の短時間'),
           'cost': ('A', '無料'),
           'reservation': ('A', '申込不要'),
           'family_value': ('A', '親子で日曜に遊べる')},
  'strengths': ['乳幼児が日曜に無料・申込不要で遊具と読み聞かせを楽しめる'],
  'limitations': ['小学生以上は対象外な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/20・上北沢児童館「わくわくひろば」（12/20の回））：乳幼児が日曜に無料・申込不要で遊具と読み聞かせを楽しめる。注意点は「小学生以上は対象外な」こと。'},
 {'id': 'verified-20261205-setagaya-kamikitazawa-wintercon',
  'week': '2026-12-05',
  'ward': '世田谷区',
  'page': 'l51_concert.html',
  'name': '上北沢児童館「マタニティ＆赤ちゃんのためのウィンターコンサート」',
  'url': 'https://www.city.setagaya.lg.jp/03083/37190.html',
  'date': '2026-12-05',
  'end': '2026-12-05',
  'period': '12/5',
  'time': '10:30〜11:30',
  'venue': '上北沢児童館 プレイルーム（世田谷区）',
  'price': '無料',
  'image': '',
  'description': '妊娠中の家族と0〜1歳の子と保護者に向けた、親子の音楽ユニット「スイートハンド」の子育て支援コンサート。',
  'categories': ['コンサート・公演', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': True, 'note': '11/21から電話申込（マタニティ家族5組程度、0〜1歳の親子20組程度）。空き状況は児童館に要確認。'},
  'quotes': ['2026年12月5日（土曜日）', '0歳児から1歳児とその保護者20組程度', '11月21日(土曜日）電話申込可', '対象(1)マタニティ家族5組程度'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '赤ちゃんと妊娠中の家族を対象にした児童館の無料コンサート。定員があり電話申込が必要。',
  'axes': {'child_target': ('A', '0〜1歳の親子と妊娠中の家族が対象'),
           'interactivity': ('B', '演奏を親子で聴く内容'),
           'age_fit': ('B', '0〜1歳向けで、それより上の子は対象外'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('A', '屋内の1時間'),
           'cost': ('A', '無料'),
           'reservation': ('B', '定員があり電話申込が必要'),
           'family_value': ('A', '赤ちゃんと一緒に音楽を楽しめる')},
  'strengths': ['赤ちゃん連れでも参加しやすい無料の音楽の催し'],
  'limitations': ['定員があり電話申込が必要な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/5・上北沢児童館「マタニティ＆赤ちゃんのためのウィンターコンサート」）：赤ちゃん連れでも参加しやすい無料の音楽の催し。注意点は「定員があり電話申込が必要な」こと。'},
 {'id': 'verified-20261212-setagaya-kamikitazawa-xmas',
  'week': '2026-12-12',
  'ward': '世田谷区',
  'page': 'l51_xmas.html',
  'name': '上北沢児童館 パパモ＆ふたごひろばコラボ「おたのしみ☆クリスマス会」',
  'url': 'https://www.city.setagaya.lg.jp/03083/37206.html',
  'date': '2026-12-12',
  'end': '2026-12-12',
  'period': '12/12',
  'time': '10:30〜11:30',
  'venue': '上北沢児童館（世田谷区）',
  'price': '参加費の記載なし',
  'image': '',
  'description': '父親と未就学児（母親も参加可）と多胎児の家庭に向けたクリスマス会。簡単工作、ミニゲーム、クリスマスフォトブースなどがある。',
  'categories': ['体験・ワークショップ', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': True, 'note': '11/14のパパモ終了後から電話申込（父親と未就学児10組程度、多胎児の家庭10組程度）。空き状況は児童館に要確認。'},
  'quotes': ['2026年12月12日（土曜日）', '父親と未就学児（母親一緒も可）10組程度', '簡単工作、ミニゲーム、クリスマスフォトブース', '11月14日（土曜日）パパモ終了後'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '未就学児の親子向けに工作やゲームを用意した児童館のクリスマス会。対象と定員が決まっている。',
  'axes': {'child_target': ('A', '未就学児の親子と多胎児の家庭が対象'),
           'interactivity': ('A', '工作やミニゲームに参加する'),
           'age_fit': ('B', '未就学児向けで参加できる家庭の条件がある'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('A', '屋内の午前の1時間'),
           'cost': ('unknown', '参加費の記載がない'),
           'reservation': ('B', '定員があり電話申込が必要'),
           'family_value': ('A', '親子でクリスマスの工作と遊びを楽しめる')},
  'strengths': ['未就学児が親子で工作やゲームのクリスマス会を楽しめる'],
  'limitations': ['対象の家庭と定員が限られ電話申込が必要な'],
  'status': 'verified',
  'price_field': 'unknown',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/12・上北沢児童館 '
                'パパモ＆ふたごひろばコラボ「おたのしみ☆クリスマス会」）：未就学児が親子で工作やゲームのクリスマス会を楽しめる。注意点は「対象の家庭と定員が限られ電話申込が必要な」こと。'},
 {'id': 'verified-20261219-setagaya-kamikitazawa-densha',
  'week': '2026-12-19',
  'ward': '世田谷区',
  'page': 'l51_densha.html',
  'name': '上北沢児童館「電車であそぼう」（12月）',
  'url': 'https://www.city.setagaya.lg.jp/03083/37185.html',
  'date': '2026-12-19',
  'end': '2026-12-19',
  'period': '12/19',
  'time': '10:00〜11:45',
  'venue': '上北沢児童館 プレイルーム（世田谷区）',
  'price': '無料',
  'image': 'https://www.city.setagaya.lg.jp/images/37185/dennsya.jpg',
  'description': '電車のおもちゃと幼児が乗れる車で遊べる、乳幼児親子向けの土曜の遊び場。この時間は小学生はプレイルームで遊べない。',
  'categories': ['体験・ワークショップ', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': False, 'note': '申込不要・当日来館。'},
  'quotes': ['2026年12月19日（土曜日）', '対象乳幼児親子費用・料金無料', '電車のおもちゃと幼児が乗れる車で遊べます。', '申し込み方法当日来てください。'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '乳幼児親子が電車のおもちゃと乗れる車で遊べる、無料・申込不要の土曜の催し。',
  'axes': {'child_target': ('A', '乳幼児親子が対象'),
           'interactivity': ('A', 'おもちゃや乗れる車で遊ぶ'),
           'age_fit': ('A', '乳幼児向け'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('A', '屋内の午前の時間'),
           'cost': ('A', '無料'),
           'reservation': ('A', '申込不要'),
           'family_value': ('A', '親子で電車遊びを楽しめる')},
  'strengths': ['乳幼児が電車のおもちゃや乗れる車で無料で遊べる'],
  'limitations': ['小学生はこの時間プレイルームを使えない'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/19・上北沢児童館「電車であそぼう」（12月））：乳幼児が電車のおもちゃや乗れる車で無料で遊べる。注意点は「小学生はこの時間プレイルームを使えない」こと。'},
 {'id': 'verified-20261220-setagaya-kamikitazawa-beans',
  'week': '2026-12-19',
  'ward': '世田谷区',
  'page': 'l51_beans.html',
  'name': '上北沢児童館「BEANSドッジボール」（12/20）',
  'url': 'https://www.city.setagaya.lg.jp/03083/37180.html',
  'date': '2026-12-20',
  'end': '2026-12-20',
  'period': '12/20',
  'time': '16:00〜17:00',
  'venue': '上北沢児童館 プレイルーム（世田谷区）',
  'price': '無料',
  'image': '',
  'description': '小学1〜3年生のためのドッジボールの時間。',
  'categories': ['スポーツ', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': False, 'note': '申込不要・当日来館。'},
  'quotes': ['2026年12月20日（日曜日）', '対象小学1年生～3年生費用・料金無料', '小学1年生～3年生のためのドッジボールタイムです！', '申し込み方法当日来てください。'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '小学低学年の子どもだけでドッジボールを楽しめる、無料・申込不要の日曜の時間。',
  'axes': {'child_target': ('A', '小学1〜3年生が対象'),
           'interactivity': ('A', '自分で体を動かして遊ぶ'),
           'age_fit': ('B', '小学1〜3年生に限られる'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('B', '夕方の屋内で運動する'),
           'cost': ('A', '無料'),
           'reservation': ('A', '申込不要'),
           'family_value': ('B', '子どもが主役で保護者向けの内容は記載がない')},
  'strengths': ['低学年が同じ年代どうしで無料でドッジボールを楽しめる'],
  'limitations': ['未就学児と高学年は対象外な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/20・上北沢児童館「BEANSドッジボール」（12/20））：低学年が同じ年代どうしで無料でドッジボールを楽しめる。注意点は「未就学児と高学年は対象外な」こと。'},
 {'id': 'verified-20261205-setagaya-funabashi-dodge',
  'week': '2026-12-05',
  'ward': '世田谷区',
  'page': 'l51_dodge.html',
  'name': '船橋児童館「12月のドッジボールをしよう」（12/5の回）',
  'url': 'https://www.city.setagaya.lg.jp/03076/34954.html',
  'date': '2026-12-05',
  'end': '2026-12-05',
  'period': '12/5',
  'time': '16:00〜17:00',
  'venue': '船橋児童館 中庭（世田谷区）',
  'price': '無料',
  'image': '',
  'description': '児童館の中庭で、大会に向けたドッジボールの練習。大会に出ない子も参加できる。雨天は中止。運動靴と水筒を持参。',
  'categories': ['スポーツ', '親子・地域体験'],
  'indoor_outdoor': '屋外',
  'reservation': {'required': False, 'note': '申込不要・当日時間内に来館。雨天中止。'},
  'quotes': ['2026年12月5日（土曜日）', '小学校1年生から中高生世代', '大会にむけて練習をしているよ！大会に出ない人でもOK', '参加したい人は、当日時間内にきてね！'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '小学生以上の子どもが体を動かせる児童館のドッジボールで、無料・申込不要で参加できる。',
  'axes': {'child_target': ('A', '小学生から中高生世代が対象の児童館企画'),
           'interactivity': ('A', '自分で体を動かして遊ぶ'),
           'age_fit': ('B', '小学1年生以上が対象で未就学児は対象外'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('B', '屋外で雨天は中止'),
           'cost': ('A', '無料'),
           'reservation': ('A', '申込不要'),
           'family_value': ('B', '子どもが主役で保護者向けの内容は記載がない')},
  'strengths': ['大会に出ない子も無料で当日ドッジボールに参加できる'],
  'limitations': ['屋外のため雨天は中止な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/5・船橋児童館「12月のドッジボールをしよう」（12/5の回））：大会に出ない子も無料で当日ドッジボールに参加できる。注意点は「屋外のため雨天は中止な」こと。'},
 {'id': 'verified-20261212-setagaya-funabashi-dodge',
  'week': '2026-12-12',
  'ward': '世田谷区',
  'page': 'l51_dodge.html',
  'name': '船橋児童館「12月のドッジボールをしよう」（12/12の回）',
  'url': 'https://www.city.setagaya.lg.jp/03076/34954.html',
  'date': '2026-12-12',
  'end': '2026-12-12',
  'period': '12/12',
  'time': '16:00〜17:00',
  'venue': '船橋児童館 中庭（世田谷区）',
  'price': '無料',
  'image': '',
  'description': '児童館の中庭で、大会に向けたドッジボールの練習。大会に出ない子も参加できる。雨天は中止。運動靴と水筒を持参。',
  'categories': ['スポーツ', '親子・地域体験'],
  'indoor_outdoor': '屋外',
  'reservation': {'required': False, 'note': '申込不要・当日時間内に来館。雨天中止。'},
  'quotes': ['2026年12月12日（土曜日）', '小学校1年生から中高生世代', '大会にむけて練習をしているよ！大会に出ない人でもOK', '参加したい人は、当日時間内にきてね！'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '小学生以上の子どもが体を動かせる児童館のドッジボールで、無料・申込不要で参加できる。',
  'axes': {'child_target': ('A', '小学生から中高生世代が対象の児童館企画'),
           'interactivity': ('A', '自分で体を動かして遊ぶ'),
           'age_fit': ('B', '小学1年生以上が対象で未就学児は対象外'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('B', '屋外で雨天は中止'),
           'cost': ('A', '無料'),
           'reservation': ('A', '申込不要'),
           'family_value': ('B', '子どもが主役で保護者向けの内容は記載がない')},
  'strengths': ['大会に出ない子も無料で当日ドッジボールに参加できる'],
  'limitations': ['屋外のため雨天は中止な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/12・船橋児童館「12月のドッジボールをしよう」（12/12の回））：大会に出ない子も無料で当日ドッジボールに参加できる。注意点は「屋外のため雨天は中止な」こと。'},
 {'id': 'verified-20261212-tama-karakida-puppet',
  'week': '2026-12-12',
  'ward': '多摩市',
  'page': 'l51_puppet.html',
  'name': 'わくわくポケット人形劇（唐木田児童館）',
  'url': 'https://www.city.tama.lg.jp/kosodate/1008019/1008033/1011290/1013104/1021737.html',
  'date': '2026-12-12',
  'end': '2026-12-12',
  'period': '12/12',
  'time': '14:00〜14:45',
  'venue': '唐木田菖蒲館2階ホール（多摩市）',
  'price': '無料（費用不要）',
  'image': '',
  'description': '人形劇サークル「わくわくポケット」による、家族で楽しめる人形劇。対象は未就学児から高校生。',
  'categories': ['コンサート・公演', '親子・地域体験'],
  'indoor_outdoor': '屋内',
  'reservation': {'required': True, 'note': '11/27 10:30から申込（電話可）、先着50人。空き状況は要確認。'},
  'quotes': ['2026年12月12日（土曜日）', '対象未就学児、小学生、中学生、高校生', '家族で楽しめる人形劇です。', '11月27日金曜日10時30分から申込開始。電話申込可。先着50人'],
  'overall': 'A',
  'basis': 'child_program',
  'child_activity': True,
  'reason': '児童館が開く子ども向けの人形劇で、家族で無料で観られる。先着順の申込が必要。',
  'axes': {'child_target': ('A', '未就学児から高校生が対象'),
           'interactivity': ('B', '人形劇を観る内容'),
           'age_fit': ('A', '未就学児から参加できる'),
           'stay_flexibility': ('unknown', '途中の出入りや滞在時間の自由度は公式案内に明記がない'),
           'burden': ('A', '屋内の45分'),
           'cost': ('A', '費用は不要'),
           'reservation': ('B', '先着50人の申込制'),
           'family_value': ('A', '家族で人形劇を楽しめる')},
  'strengths': ['45分の人形劇を未就学児から家族で無料で観られる'],
  'limitations': ['先着50人の申込が必要な'],
  'status': 'verified',
  'price_field': 'pass',
  'positive': ['official_date_confirmed', 'child_activity_confirmed'],
  'extra': [],
  'discovery': None,
  'comparison': '総合A（12/12・わくわくポケット人形劇（唐木田児童館））：45分の人形劇を未就学児から家族で無料で観られる。注意点は「先着50人の申込が必要な」こと。'}]
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead51-20261129.json' for w in ('2026-11-28', '2026-12-05', '2026-12-12', '2026-12-19')}
HELD = {'setagaya-kamikitazawa-teens-sports': '対象が小学6年生から中高生世代で、家族向けの内容の記載がない。',
 'setagaya-kamikitazawa-dodge-tournament': '大会選手の募集（申込期限が11/29当日、練習参加が前提）。',
 'ueno-latin-america-festival-1212': '日程を確認できたのが情報サイトのみで、主催者の公式ページ（Instagramのみ）を確認できていない。',
 'ueno-world-christmas-festival-1226': '日程を確認できたのが情報サイトのみで、主催者の公式ページ（Instagramのみ）を確認できていない。',
 'higashimurayama-tama5-art-1129': '展示のみで会期の最終日が当日、費用と時間の記載がない。',
 'nerima-neriaruki-1206': '申込締切（11/20必着）を過ぎている。',
 'musashino-dokkin-1212': '市内在住・在学の小学生に限定。',
 'kichijoji-library-talk-1219': '対象が18歳以上。',
 'kokubunji-badminton-2027': '市内在住・在学限定で掲載範囲より先の開催。',
 'higashimurayama-tonbo-woodwork': '市内在住に限定。',
 'metro-kids-sports-fes-1223': '平日開催で都内在住・在学の小学生に限定。'}


def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-11-29にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-11-29にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-11-29 official individual event page (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': '',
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
            row['note'] += f' 2026-11-29 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead51_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-11-29T23:00:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead51-addition-20261129', 'run_type': 'manual_verified_lead51_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-11-29', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1010, 'candidate_active_week_records': 1021, 'added_weekly_records': 11,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の定期更新。区・市の公式ページと主催者ページの本文で確認した11件（週末レコード）を追加。'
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

