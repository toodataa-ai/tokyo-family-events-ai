#!/usr/bin/env python3
"""Daily update 2026-12-15: newly found official pages (18 weekly records) and one withdrawal of a record whose official page shows reception closed.

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '9bb3dac5adb35f0d7cd81519efd1e27e0dca5f78'   # data-production after lead81 (522 active week records)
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
        _add(slug=slug,ward=ward,page=f'l82_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
# 狛江市 こまえ初春まつり
E('komae-hatsuharu-2027', '狛江市', 'komae.html', '第12回こまえ初春まつり（消防団出初式・どんど焼き）', B+'www.city.komae.tokyo.jp/index.cfm/45,140739,345,2083,html', one('109','2027-01-10'),
  '9:30〜14:00（消防団車両パレードは8:20〜、出初式10:00〜11:30、どんど焼き点火10:00）', '多摩川緑地公園グランド（小田急線和泉多摩川駅から徒歩5分）', '公式ページに参加費の記載なし（キッチンカーの出店あり）',
  B+'www.city.komae.tokyo.jp/images/content/140739/20261210-120517.png',
  '狛江の正月の行事。消防団の出初式（放水や梯子乗り）と約8メートルのどんど焼きがあり、キッチンカーと羽子板・けん玉などの子ども遊びコーナーも出る。荒天時は出初式は関係者のみで、ほかの催しは中止。',
  ['まつり・イベント', '伝統行事'], '屋外', False, '申込の記載はない。駐車場はない。',
  ['令和9年1月10日(日曜日)午前9時30分～午後2時', '多摩川緑地公園グランド（小田急線和泉多摩川駅から徒歩5分）', '子ども遊びコーナー午前9時30分～午後2時', '一年の始まりを家族で楽しくお過ごしください。'],
  'B', 'all_ages', '出初式とどんど焼きを見て昔遊びもできる', 'B B A A B unknown A A',
  ['家族向けの呼びかけがある地域の新年行事', '見学と昔遊びコーナーがある', '年齢制限の記載はない', '時間内は出入り自由', '河川敷で寒く駐車場がない', '金額の記載がない', '申込不要', '正月の行事を家族で体験できる'],
  '子ども遊びコーナーがあり、出初式やどんど焼きを間近で見られる', '冬の河川敷で寒く、駐車場がない')
# 東久留米市 化石レプリカ
E('higashikurume-ammonite-replica', '東久留米市', 'higashikurume.html', 'よもう！あそぼう！かがくの本「化石の観察とレプリカ作りを楽しもう！」', B+'www.city.higashikurume.lg.jp/library/1024999/1030164.html', one('116','2027-01-17'),
  '10:00〜11:00', '西部地域センター3階 第2・3講習室（東久留米市）', '公式ページに参加費の記載なし', '',
  '科学の絵本の読み聞かせと、石こうを使ったアンモナイト化石のレプリカ作り。実物の化石の観察や、アンモナイトが生きていた時代の話もある。持ち物はウェットティッシュ。',
  ['体験', '図書館', '学び'], '屋内', True, '先着12人（保護者を除く）。12/15〜1/16に電話か滝山図書館カウンターで申込（042-471-7216。毎週金曜と12/29〜1/4は休館）。',
  ['令和9年1月17日(日曜日)', '石こうを使ったアンモナイト化石のレプリカ作りを行います。', '対象・資格小学生（保護者同伴可）', '保護者同伴の場合、5歳以上の幼児も可', '定員先着12人（保護者を除く）', '令和8年12月15日（火曜日）から令和9年1月16日（土曜日）までに電話または直接滝山図書館カウンターへ'],
  'B', 'child_program', '化石を観察してレプリカを自分で作れる', 'A A A B B unknown C A',
  ['小学生向けの図書館の体験', '石こうでレプリカを自分で作る', '小学生と保護者同伴の5歳以上が対象', '1時間の回', '屋内・駐車場なし', '金額の記載がない', '先着12人の事前申込', '化石を見て作る体験ができる'],
  '実物の化石を見ながら自分でレプリカを作れる', '先着12人で事前申込が必要')
# 東京都水の科学館 ジャグリングショー
E('mizunokagaku-kay-penspin', '江東区', 'penspin.html', '東京都水の科学館「Kayのペン回し＆ジャグリングショー」', B+'www.mizunokagaku.jp/event/270124_kay_penspin/', one('123','2027-01-24'),
  '①11:00〜 ②13:30〜', '東京都水の科学館 1F オリエンテーションルーム', '公式ページに参加費の記載なし', 'https://www.mizunokagaku.jp/wp/wp-content/uploads/2024/12/Kay\u306e\u30d8\u309a\u30f3\u56de\u3057\uff06\u30b7\u3099\u30e3\u30af\u3099\u30ea\u30f3\u30af\u3099\u30b7\u30e7\u30fc.jpg',
  '身体全体を使ったペン回しと、遠心力を利用した水の技を見せるショー。小学生以下が対象で、保護者と一緒に参加する。',
  ['ショー', '博物館'], '屋内', False, '予約不可。各回1時間前から1Fインフォメーションで整理券を先着配布（各回60名、1人4枚まで）。',
  ['開催日：2027年1月24日(日)', '開催時間：①11:00～', '定員：各回先着60名様', '対象：小学生以下のお子様', '各回1時間前から1Fインフォメーションにて', 'なお、ご予約は承っておりません。'],
  'B', 'child_program', '小学生以下向けのショーを親子で見られる', 'A B A B B unknown B A',
  ['小学生以下が対象', '観て楽しむショー', '小学生以下向け', '各回の時間に合わせて参加', '整理券の配布を待つ', '金額の記載がない', '当日整理券で予約不可', '科学館の見学と合わせて楽しめる'],
  '小学生以下向けで予約なしに参加できる', '整理券は先着で、定員に達すると入れない')
# 武蔵野市 KAWAIIひろば
E('musashisakai-kawaii-hiroba', '武蔵野市', 'kawaii.html', '第3回むさしさかいKAWAIIひろば（羽子板と餅の体験）', B+'www.musashino-kanko.com/musashino-event/kawaii_hiroba2026/', one('26','2026-12-26'),
  '一部11:00〜12:30（受付10:50）／二部14:00〜15:30（受付13:50）', '武蔵野プレイス 4F フォーラムB（武蔵境駅南口すぐ）', '2,500円/1組（羽子板1セット・おもち1パック付き）',
  B+'musashino-kanko.com/wp/wp-content/uploads/2026/12/827a048611ad2d869ded9353ba33696e.jpg',
  '子どもと街をつなぐ企画の年末の体験会。羽子板を作って遊び、おもちを味わう（内容はチラシによる案内）。各回10組限定。',
  ['体験', '季節行事'], '屋内', True, '各回先着10組限定。チラシの二次元コードから申込。',
  ['まちとこどもをつなぐ', '開催日:2026年12月26日（土）', '参加費:2,500円/1組（羽子板1セット・おもち1パック付き）', '各回先着10組限定。', '下記チラシQRコードよりお申し込みください。'],
  'B', 'all_ages', '年末に羽子板とおもちの体験ができる', 'B A B B A B C A',
  ['子ども向けの企画（対象年齢の記載はない）', '羽子板の体験をする', '対象年齢は本文に記載がない', '90分の回', '駅前の屋内施設', '1組2,500円（羽子板・おもち付き）', '各回10組の事前申込', '正月前の季節の体験になる'],
  '駅すぐの屋内で正月遊びの体験ができる', '各回10組限定の事前申込で、対象年齢は本文に記載がない')
# しろたん展（東京スカイツリータウン）
for _o in (W19, K26, J1, K109, S116x):
    E('shirotan-nonbiri-exhibition', '墨田区', 'shirotan.html', 'TVアニメ『しろたん』放送記念 のんびりふわふわ展（東京スカイツリータウン）', B+'sirotan-nonbiri-fuwafuwa.com/', [_o],
      '公式サイトに開場時間の記載なし（要確認）', '東京スカイツリー タワーヤード1F SKYTREE SPACE', '一般1,500円、特典付き4,400円（税込）。小学生以下無料',
      B+'sirotan-nonbiri-fuwafuwa.com/images/keyvisual.png',
      'アザラシのキャラクター「しろたん」のTVアニメ放送記念展。アニメの世界を歩くような展示とフォトスポット、限定グッズの特設ショップがある。会期は12/19〜1/19。',
      ['キャラクター', '展示'], '屋内', False, '予約の記載はない（グリーティングは抽選、平日開催）。',
      ['会期2026年12月19日(土)-2027年1月19日(火)', '会場東京スカイツリータワーヤード1FSKYTREESPACE', 'フォトスポットで記念写真をどうぞ！'],
      'B', 'all_ages', 'キャラクターの世界を親子で楽しめる展示', 'B B A A A B A A',
      ['子ども限定ではないキャラクター展', '展示を見て写真を撮る', '年齢制限の記載はない', '自分のペースで見られる', '屋内・駅直結の施設', '大人1,500円、小学生以下無料', '予約の記載はない', '買い物や水族館と合わせて楽しめる'],
      '小学生以下は無料で屋内で楽しめる', '開場時間は公式サイトに記載がなく、来場前の確認が必要',
      extra=[{'page': 'l82_shirotan_ticket.html', 'url': B+'sirotan-nonbiri-fuwafuwa.com/tickets.html', 'q': q} for q in ('一般チケット¥1,500（税込）', '【入場特典】空色しろたん小学生以下無料')])
# すみだ水族館 冬のクラゲ企画
for _o in (W19, K26, J1, K109, S116x, W123):
    E('sumida-aquarium-kurage-dive', '墨田区', 'kurage.html', "すみだ水族館 冬季限定イベント「Let's KURAGE DIVE!」", B+'www.sumida-aquarium.com/news/s_20261214/', [_o],
      '水族館の営業時間内（日により異なる。公式の営業時間カレンダーで要確認）', 'すみだ水族館（東京スカイツリータウン・ソラマチ5F・6F）', '水族館の入場料：大人2,700円、高校生2,000円、中・小学生1,400円、幼児（3歳以上）900円',
      KURAGE_IMAGE,
      'クラゲをテーマにした冬限定の企画。高さ約2mの大型クラゲモニュメント、約5,000枚の鏡の万華鏡トンネルの光と音の演出、ハンズオン展示や飼育スタッフの解説がある。2027年2月24日まで。',
      ['水族館', '展示', 'イルミネーション'], '屋内', False, '予約の記載はない（入場には入館チケットが必要）。',
      ['期間：2026年12月18日（金）～2027年2月24日（水）', '高さ約2mの大型クラゲモニュメント', '約5,000枚の鏡で囲まれた全長約50mのスロープ「万華鏡トンネル」'],
      'B', 'all_ages', '光と音のクラゲ展示を親子で楽しめる', 'B B A A A B A A',
      ['子ども限定ではない水族館の企画', '見て学べるハンズオン展示がある', '年齢制限の記載はない', '営業時間内は自分のペースで見られる', '屋内で雨や寒さに左右されない', '中・小学生1,400円、幼児900円', '予約の記載はない', '生きものと光の演出を一度に楽しめる'],
      '屋内で寒い日も楽しめ、体験型の展示がある', '入場料がかかり、営業時間は日により異なる',
      extra=[{'page': 'l82_aquarium_price.html', 'url': B+'www.sumida-aquarium.com/about/price/', 'q': q} for q in ('大人2,700円6,000円', '中・小学生1,400円3,100円', '幼児（3歳以上）900円2,000円')])
# よみうりランド 花火＆噴水コラボショー
for _o in (one('116','2027-01-16')[0], S123):
    E('yomiuriland-hanabi-fountain', '稲城市', 'yomiuri_fountain.html', 'よみうりランド ジュエルミネーション「1,200発の花火＆噴水コラボショー」', B+'www.yomiuriland.com/jewellumination/fountain/', [_o],
      '19:15〜（荒天・強風の場合は翌日に延期、翌日も荒天なら中止）', 'よみうりランド 波のプール（稲城市）', '公式ページに金額の記載なし（よみうりランドへの入園が必要）',
      B+'www.yomiuriland.com/jewellumination/images/fountain/funsuihanabi2026_bnr.jpg',
      'イルミネーション「ジュエルミネーション」開催中の遊園地で、約1,200発の花火と大型の噴水ショーを音楽に合わせて見せる5日間限定の企画。',
      ['花火', 'イルミネーション', '遊園地'], '屋外', False, '申込の記載はない。',
      ['5日間限定で、花火と大迫力噴水ショー', '1日約1,200発、5日間で6,000発の花火が打ちあがります！', '開催日1/16(土)、23(土)、30(土)2/6(土)、13(土)', '時間19:15～場所波のプール'],
      'B', 'all_ages', '遊園地で冬の花火と噴水を親子で見られる', 'B B A B B unknown A A',
      ['子ども限定ではないショー', '観て楽しむ', '年齢制限の記載はない', '19:15開始の決まった時間', '冬の夜の屋外', '金額は本文に記載がない', '申込の記載はない', '冬に花火を見られる特別な夜になる'],
      '冬に花火と噴水を一度に見られる', '夜の屋外で寒く、入園が必要',
      )
# 国分寺市 出初式
E('kokubunji-dezomeshiki-2027', '国分寺市', 'kokubunji.html', '令和9年国分寺市消防団出初式', B+'www.city.kokubunji.tokyo.jp/event/event_bousai/1033245.html', one('109','2027-01-10'),
  '10:00〜11:30', '国分寺駅北口駅前広場（荒天時はcocobunjiプラザ・リオンホール）', '公式ページに観覧料の記載なし',
  B+'www.city.kokubunji.tokyo.jp/_res/projects/default_project/_page_/001/033/245/009.jpg',
  '消防団の指揮車・ポンプ車の分列行進と一斉放水などを披露する新春の行事。当日は駅周辺で交通規制とバス停・タクシー乗り場の変更がある。',
  ['まつり・イベント', 'はたらくくるま'], '屋外', False, '申込の記載はない（対象はどなたでも）。',
  ['令和9年1月10日（日曜日）10時00分～11時30分', '国分寺駅北口駅前広場（荒天時はcocobunjiプラザ・リオンホール）', '対象どなたでも', '一斉放水など日頃の訓練成果を披露します。'],
  'B', 'all_ages', '消防車の行進と放水を駅前で見られる', 'B B A A B unknown A A',
  ['子ども限定ではない行事（対象はどなたでも）', '見て楽しむ', 'どなたでも見られる', '短時間の出入りができる', '駅前だが冬の屋外', '観覧料の記載がない', '申込不要', '消防車と放水を間近に見られる'],
  '駅前で消防車と放水を間近に見られる', '冬の屋外で、交通規制がある')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead82-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'gintama-world2-2026': '銀魂わーるど２（サンシャインシティ）。ファン向けの企画で、子ども向けと確認できないため保留。',
    'higashikurume-fukubukuro-2027': '東久留米市立図書館の本の福袋（貸出企画）。子ども向けの記載がないため保留。',
}
GENERATED = '2026-12-15T10:38:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-15に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-15利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-15にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-15利用者承認）。'
    return '公式ページ（2026-12-15にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-15 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': s.get('override', ''),
               'discovery_sources': [s['discovery'] or {'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
        out.setdefault(s['week'], []).append((event, ver, dec))
    return out


WD_ID = 'verified-20261219-tachikawa-bosaikan-xmas'
WD_WEEK = '2026-12-19'
WD_SHARD = '2026-12-19-events-lead52-20261130.json'
WD_PAGE = 'l82_tachikawa_closed.html'
WD_URL = 'https://www.tfd.metro.tokyo.lg.jp/taiken/tachikawa/20240201_00012.html'
WD_QUOTE = '予約が定員となりましたので受付を終了させて頂きます。'
WD_REASON = '公式ページで12/19のクリスマスコンサート＆サンタクロースイベントは「予約が定員となりましたので受付を終了」と確認したため取り下げた（利用者指定の受付終了の取り下げ）。'


def withdraw(d):
    rows = S.jload(d / WD_SHARD)
    if sum(1 for r in rows if r.get('id') == WD_ID) != 1:
        raise ValueError('withdrawal target not found')
    S.jdump(d / WD_SHARD, [r for r in rows if r.get('id') != WD_ID])
    w = S.jload(d / f'{WD_WEEK}.json')
    c = w['coverage']
    c['published_count'] -= 1
    c['excluded_count'] = (c.get('excluded_count') or 0) + 1
    row = [r for r in c['municipalities'] if r['ward'] == '立川市']
    if len(row) != 1:
        raise ValueError('municipality row missing')
    row[0]['published_count'] -= 1
    row[0]['note'] = (row[0].get('note') or '') + ' 2026-12-15 受付終了の1件を取り下げ（決定記録あり）。'
    S.jdump(d / f'{WD_WEEK}.json', w)
    v = S.jload(d / f'{WD_WEEK}-verification.json')
    gone = [e for e in v['events'] if e.get('id') == WD_ID]
    if len(gone) != 1 or gone[0].get('status') != 'verified':
        raise ValueError('withdrawal verification row unexpected')
    v['events'] = [e for e in v['events'] if e.get('id') != WD_ID]
    v['summary'] = dict(v['summary'], total=v['summary']['total'] - 1, verified=v['summary']['verified'] - 1)
    S.jdump(d / f'{WD_WEEK}-verification.json', v)
    dec = S.jload(d / f'{WD_WEEK}-decisions.json')
    seen = 0
    for row in dec['decisions']:
        if row.get('candidate_id') != WD_ID:
            continue
        seen += 1
        row['decision'] = 'excluded'
        row['exclusion_type'] = 'soft'
        row['reasons'] = [WD_REASON]
        row['reason_codes'] = ['reservation_unavailable']
        row['primary_reason_code'] = 'reservation_unavailable'
        row['negative_signals'] = ['reservation_unavailable']
        row['evidence'] = [{'url': WD_URL, 'kind': 'official_event_page', 'checked_at': CHECKED}]
        fit = row['family_fit']
        fit['overall'] = fit['grade'] = 'D'
        fit['reason'] = WD_REASON
        fit['axes']['reservation'] = {'grade': 'D', 'reason': '予約は定員で受付終了（公式ページ、2026-12-15確認）。'}
        row.pop('override_reason', None)
    if seen != 1:
        raise ValueError('withdrawal decision row missing')
    s = dec['summary']
    codes = dict(s.get('reason_counts') or {})
    codes['reservation_unavailable'] = codes.get('reservation_unavailable', 0) + 1
    dec['summary'] = dict(s, published=s['published'] - 1, excluded=s['excluded'] + 1,
                          soft_excluded=(s.get('soft_excluded') or 0) + 1, reason_counts=codes)
    S.jdump(d / f'{WD_WEEK}-decisions.json', dec)
    run = S.jload(d / f'{WD_WEEK}-run.json')
    rs = dict(run['summary'])
    rs.update(published=rs['published'] - 1, excluded=rs['excluded'] + 1, verified=rs['verified'] - 1)
    if 'soft_excluded' in rs:
        rs['soft_excluded'] += 1
    run['summary'] = rs
    S.jdump(d / f'{WD_WEEK}-run.json', run)
    m = S.jload(d / 'manifest.json')
    for x in m['weekends']:
        if x['sat'] == WD_WEEK:
            x['count'] -= 1
    S.jdump(d / 'manifest.json', m)


def build(data_dir, pages_dir):
    d = pathlib.Path(data_dir)
    derived = derive(pages_dir)
    if S._strip(WD_QUOTE) not in _page_text(pathlib.Path(pages_dir) / WD_PAGE):
        raise ValueError('official page does not show the closed notice')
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
            row['note'] += f' 2026-12-15 公式ページまたは主催者プレスリリース確認済み{k}件を非破壊追加。'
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
        run['lead82_addition_20261215'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    withdraw(d)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead82-addition-20261215', 'run_type': 'manual_verified_lead82_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 522, 'candidate_active_week_records': 522 + len(NEW_IDS) - 1, 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [WD_ID],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日更新で見つけた新しい公式ページの追加。立川防災館のクリスマス行事（12/19）は公式ページで受付終了のため決定記録（excluded）付きで取り下げた。'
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

