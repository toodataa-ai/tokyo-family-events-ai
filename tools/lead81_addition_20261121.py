#!/usr/bin/env python3
"""Famous events held over from lead79/lead80, now confirmed from official pages or organizer-issued press releases (2026-12-15).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '7fa1eb61ce9013941d900c5cae74cd9bc5cb2b24'   # data-production after lead80 (503 active week records)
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
        _add(slug=slug,ward=ward,page=f'l81_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


K26 = D('26', '2026-12-26', '2026-12-27'); K109 = D('109', '2027-01-09', '2027-01-11')
# --- 東京タワー クリスマスマーケット（港区）・主催者リリース ---
E('tokyo-tower-christmas-market-2026', '港区', 'ttxm_pr.html', 'TOKYO TOWER Christmas Market 2026（東京タワー）',
  'https://prtimes.jp/main/html/rd/p/000000002.000191672.html', [W19],
  '12:00〜22:00（ラストオーダー21:30）', '東京タワー 正面玄関前広場特設会場', '入場無料（飲食・物販は有料）',
  'https://prcdn.freetls.fastly.net/release_image/191672/2/191672-2-b2b174ad854d0cef00457fc14ac06538-2400x1600.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260',
  '東京タワーを真上に望む期間限定のクリスマスマーケット。8つのヒュッテでソーセージやプレッツェル、チュロス、ホットチョコレートなどを販売し、クリスマス雑貨も並ぶ。12/25まで。',
  ['クリスマス', 'マーケット'], '屋外', False, '申込の記載はない（入場無料）。',
  ['開催期間：2026年11月13日（金）～12月25日（金）', '営業時間：12:00～22:00(ラストオーダー21:30)', '入 場 料：無料', '場 所： 東京タワー 正面玄関前広場特設会場'],
  'B', 'all_ages', '東京タワーの真下でクリスマスマーケットを楽しめる', 'B B A A B A A A',
  ['子ども限定ではないマーケット', '見て食べて楽しむ', '年齢制限の記載はない', '12:00〜22:00で出入り自由', '夜の屋外で混雑の可能性', '入場無料（飲食は有料）', '申込不要', '東京タワーと一緒に冬の思い出を作れる'],
  '入場無料で昼から夜まで出入り自由', '屋外で寒く、12/25まで')
# --- 代々木フォレスト・オブ・ライツ（渋谷区）・公式＋主催者リリース ---
for occ in (W19, K26, J1, K109):
    E('yoyogi-forest-of-lights-2026', '渋谷区', 'yoyogi.html', 'ACN presents 代々木フォレスト・オブ・ライツ ～光の森～（代々木公園）',
      'https://www.yoyogiforestoflights.tokyo/', [occ],
      '17:30〜22:00（最終入場21:00）', '代々木公園 サイクリングコースエリア', '有料（小学生〈6〜12歳〉以上はチケットが必要。金額は平日・週末・時期で異なり、12/23〜25は販売ページで確認）',
      'https://www.yoyogiforestoflights.tokyo/ogp.png',
      '代々木公園の約1.8kmを歩く体験型イルミネーション。光の演出に音楽や環境音、歩みに合わせて光が変わる仕掛けを組み合わせる。フード&ドリンクエリアもある。雨天でも開催。1/11まで。',
      ['イルミネーション', 'クリスマス', '体験'], '屋外', True, 'チケットは各種プレイガイドで事前に購入する。駐車場はない。',
      ['小学生（6-12歳）', '各種プレイガイドにてチケットをご購入いただく必要がございます。', '開催期間中は雨天でも開催します。', '当イベントの駐車場のご用意はございませんので公共交通機関をご利用の上、ご来場ください。'],
      'B', 'all_ages', '公園の森を歩きながら光と音の演出を体験できる', 'B A A B C unknown B A',
      ['子ども限定ではないイルミネーション', '歩みに合わせて光が変わる仕掛けがある', '小学生料金がある', '最終入場21:00まで', '約1.8kmを夜に歩く・駐車場なし', '料金は時期・曜日で異なる', 'プレイガイドでの事前購入が必要', '都心の森で非日常の夜を体験できる'],
      '歩いて楽しむ体験型で家族の思い出になる', '夜に約1.8km歩き、チケットの事前購入が必要',
      extra=[{'page': 'l81_yoyogi_pr.html', 'url': 'https://prtimes.jp/main/html/rd/p/000000001.000191965.html', 'q': q} for q in
             ('［開催期間］２０２６年１１月１３日（金）～２０２７年１月１１日（月・祝）', '［開場時間］午後５時３０分～１０時 ※最終入場 よる９時', '［主催］代々木フォレスト・オブ・ライツ実行委員会')])
# --- GINZA SIX 屋上スケートリンク（中央区）・主催者リリース ---
for occ in (W19, K26, D('102', '2027-01-03'), K109):
    E('ginza-six-rooftop-skating-2026', '中央区', 'ginza6_pr.html', 'Rooftop Star Skating Rink（GINZA SIX 屋上庭園スケートリンク）',
      'https://prtimes.jp/main/html/rd/p/000000055.000138594.html', [occ],
      '平日14:00〜20:30、土日祝11:00〜20:30（最終受付20:00）。1/1・1/2は休業', 'GINZA SIX 屋上庭園「GINZA SIX ガーデン」', '大人（高校生以上）2,000円、小人（中学生以下）1,500円、付添300円（貸靴料込み）',
      'https://prcdn.freetls.fastly.net/release_image/138594/55/138594-55-6f322615b50124653e33ffa0aebccb13-1052x526.png?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260',
      '銀座の屋上庭園に登場する、氷ではなく樹脂を使ったスケートリンク。今年はアンドレ・サライヴァのアートで彩られ、子ども用スケート補助具もある。ヘルメット（10歳以下は着用必須）・プロテクターは貸出無料。2/14まで。',
      ['スポーツ', 'クリスマス', '体験'], '屋外', False, '予約の記載はない。手袋の着用が必須（会場でも販売）。',
      ['【期間】 2026年11月14日（土）～2027年2月14日（日）', '【時間】 平日 14：00〜20:30、土日祝 11:00〜20:30 最終受付 20：00', '※2027年1月1日（金・祝）、1月2日（土）は休業', '【滑走料】 大人（高校生以上）2,000円、 小人（中学生以下）1,500円、付添料金300円', '※貸靴料含む ※未就学児は保護者同伴 ※3歳以下は滑走不可'],
      'B', 'age_eligible', '子ども用の補助具があり親子で屋上スケートができる', 'B A B B B B unknown A',
      ['子ども料金があるが子ども限定ではない', '自分で滑って体を動かす', '3歳以下は滑走不可（4歳から）', '最終受付20:00まで', '屋外・手袋必須', '小人1,500円（貸靴込み）', '予約の記載はない', '銀座の屋上で冬らしい体験ができる'],
      '子ども用補助具・ヘルメットの無料貸出がある', '3歳以下は滑れず、手袋の着用が必須')
# --- 科博 特別展「生きものたちの性」（台東区）・主催者リリース ---
for occ in (W19, K26, J1, K109):
    E('kahaku-sex-in-nature-2026', '台東区', 'kahaku_pr.html', '特別展「生きものたちの性」（国立科学博物館）',
      'https://www.atpress.ne.jp/news/612688', [occ],
      '9:00〜17:00（入場は16:30まで）', '国立科学博物館（上野公園）', '一般・大学生2,300円、小・中・高校生600円、未就学児無料',
      'https://www.atpress.ne.jp/releases/612688/img_612688_1.jpg',
      '生きものの性の多様性を、かたち・行動・性の決まり方・子育てなどから紹介する科博の特別展。観覧した日は常設展も見られる。休館日は月曜（1/11は開館）、12/28〜1/1、1/12。2/21まで。',
      ['博物館', '展示', '学び'], '屋内', False, '土日祝日は日時指定予約（無料）がおすすめ（主催者のプレスリリースによる）。',
      ['会期：2026年10月31日(土)～2027年2月21日(日)', '開館時間：9時～17時(入場は16時30分まで)', '休 館 日 ：毎週月曜日、11月4日(水)、11月24日(火)、12月28日(月)～1月1日(金・祝)、1月12日(火)', '入場料（税込）：一般・大学生2,300円（2,100円）', '小・中・高校生600円（500円）', '※未就学児は無料。小学生以下は保護者同伴でのご入場をお願いいたします。', '※ご入場に際して、土日祝日は日時指定予約（無料）をおすすめします。'],
      'B', 'all_ages', '生きものの子育てなどを標本や展示で学べる', 'B B A A A B B A',
      ['子ども限定ではない特別展', '見て学ぶ展示', '未就学児無料・小学生以下は保護者同伴', '9:00〜17:00', '屋内の博物館', '小中高生600円', '土日祝は日時指定予約（無料）がおすすめ', '常設展もあわせて1日楽しめる'],
      '子ども料金が安く常設展も見られる', '土日祝は混雑しやすく日時指定予約がおすすめ')
# --- ブロードウェイ クリスマス・ワンダーランド2026（渋谷区）・公式 ---
E('broadway-christmas-wonderland-2026', '渋谷区', 'bcw.html', 'ブロードウェイ クリスマス・ワンダーランド2026（東急シアターオーブ）',
  'https://bcw-japan.jp/', [W19],
  '12/19・12/20 各12:00／16:00開演（上演約2時間・休憩含む）', '東急シアターオーブ（渋谷ヒカリエ11階）', 'S席11,800円、A席7,800円、B席4,800円（全席指定・税込）。3歳以上はチケットが必要',
  'https://bcw-japan.jp/assets/img/ogp.png',
  'アメリカのカンパニーが来日して英語で上演するクリスマスのショー。歌とダンスに空中パフォーマンスやスケートが加わる。文化庁の子供舞台芸術鑑賞体験支援事業の対象公演では3〜18歳を無料招待（対象公演・条件は公式サイト）。12/23〜25の5公演はサンタのお見送りあり。',
  ['舞台', 'クリスマス'], '屋内', True, 'チケット制（全席指定）。3歳以上入場可、膝上鑑賞不可。',
  ['対象公演：12月19日(土)12:00・16:00', '12月20日(日)12:00・16:00', '※上演時間：約2時間(休憩含む)', '※3歳以上入場可（チケットはお一人様1枚必要。膝上鑑賞不可。）', '3歳以上～18歳以下のお子様を無料でご招待！', '12/23、12/24、12/25の5公演では、終演後にサンタクロースがロビーに登場し、ご来場の皆さまをお見送りします！'],
  'B', 'age_eligible', '本場のクリスマスショーを家族で観られる', 'B B B B A C C A',
  ['子ども限定ではない舞台', '観て楽しむ', '3歳以上入場可', '約2時間の公演', '屋内の劇場', 'B席4,800円〜（無料招待の対象公演あり）', '全席指定のチケットが必要', '本格的な舞台に触れられる'],
  '3〜18歳の無料招待がある本格的なクリスマスショー', '3歳未満は入場できず、約2時間座って観る必要がある')
# --- TAKANAWA GATEWAY CITY 謎解き（港区）・公式特設＋主催者リリース ---
for occ in (W19, K26, J1, K109):
    E('takanawa-gateway-city-nazotoki', '港区', 'takanawa_nazo.html', 'TAKANAWA GATEWAY CITY 謎解き（周遊型）',
      'https://machihack.com/takanawanazotoki', [occ],
      '購入時に指定した引換期間内に参加', 'TAKANAWA GATEWAY CITY（キット引換：ニュウマン高輪）', '謎解きキット2,500円（税込）',
      'https://storage.googleapis.com/production-os-assets/assets/a2e77fcc-812c-4f39-9963-b623046716e3',
      '高輪ゲートウェイシティの街全体の施設を巡る周遊型の謎解き。キットを買って引き換え、謎を解きながら街を歩く。館内だけで遊べる「屋内完結ルート」もある。冬はライトインスタレーション「LIGHTBEATS」（1/31まで）とあわせて楽しめる。',
      ['謎解き', '体験'], '屋内・屋外', True, '街ハック！チケットサイトでキットを事前購入し、引換期間と場所を指定する。スマートフォンが必要。',
      ['小学生以上を対象とした難易度を想定しています。', 'ヒントサイトもご用意しておりますので、初心者の方もご安心ください。'],
      'B', 'age_eligible', '親子で謎を解きながら新しい街を巡れる', 'B A B A B B B A',
      ['子ども限定ではない謎解き', '自分たちで謎を解いて歩く', '小学生以上向けの難易度', '引換期間内に自分のペースで遊べる', '屋内完結ルートあり', 'キット2,500円', 'キットの事前購入が必要', '親子で協力して達成感を味わえる'],
      '屋内完結ルートがあり寒い日も遊べる', '小学生以上向けの難易度で、スマートフォンが必要',
      extra=[{'page': 'l81_takanawa_pr.html', 'url': 'https://prtimes.jp/main/html/rd/p/000000084.000067263.html', 'q': q} for q in
             ('2026年8月14日（金）から', '【キット販売金額】 2,500円 （税込）', '※参加には、インターネット接続、通話、カメラ機能が利用できるスマートフォンが必要です。', '1. ニュウマン高輪 North 1F POSTUDIO（ポスタジオ）')])
# --- よみランXmas！2026（稲城市）・主催者リリースPDF ---
E('yomiuriland-xmas-2026', '稲城市', 'yl_xmas.txt', 'よみランXmas！2026（よみうりランド ジュエルミネーション開催中）',
  'https://yomiuriland.co.jp/news/wp-content/uploads/2026/11/20261105_release.pdf', [W19],
  'ジュエルミネーション16:00〜20:30（時期により変動）。ダンスショー15:30・18:30（雨天中止）', 'よみうりランド（稲城市）', 'ワンデーパス 大人5,900円、中高生4,700円、小学生4,100円、未就学児（3歳〜）2,500円。ダンスショー・噴水ショーは無料',
  '',
  '約650万球のイルミネーション「ジュエルミネーション」開催中の遊園地で行うクリスマスイベント。マスコット「グッド＆ラッキー」のクリスマスダンスショー（12/20までの土日祝と12/24・25）や、噴水ショーのクリスマス特別版がある。ジュエルミネーションは4/4まで。',
  ['イルミネーション', 'クリスマス', '遊園地'], '屋外', False, '申込の記載はない。',
  ['11月21日(土)～12月20日(日) の土日祝日', 'グッド&ラッキーとダンサーたちによる、クリスマス限定の特別な', '人気の噴水ショーをクリスマスの特別な演出でお楽しみいただけます。'],
  'B', 'all_ages', '遊園地でイルミネーションとキャラクターのショーを楽しめる', 'B B A A B C A A',
  ['子ども限定ではない遊園地の企画', 'ショーを見てアトラクションで遊べる', '未就学児（3歳〜）料金がある', '夜まで自由に過ごせる', '屋外・稲城市', 'ワンデーパスは大人5,900円', '申込の記載はない', 'イルミネーションと遊園地を一緒に楽しめる'],
  'ショーとイルミネーションを一度に楽しめる', '23区外でパス料金がかかる',
  extra=[{'page': 'l81_yl_jewel.txt', 'url': 'https://yomiuriland.co.jp/news/wp-content/uploads/2026/10/release_20261030.pdf', 'q': q} for q in
         ('【期間】2026年10月29日(木)～2027年4月4日(日) 休園日を除く計138日間(予定)', '【時間】16：00～20：30 ※時期により変動あり')])
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead81-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09')}
HELD = {
    'tokyo-megaillumi-newyear-2027': '東京メガイルミの1月のイベント。公式トップの「1月のイベントのご案内」が Coming soon で未発表のため保留。',
    'tokyo-snow-dome-city': 'TOKYO SNOW DOME CITY。公式ページを見つけられず保留（lead80から継続）。',
}
GENERATED = '2026-12-15T21:00:00+09:00'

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
        run['lead81_addition_20261215'] = {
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
        'run_id': 'lead81-addition-20261215', 'run_type': 'manual_verified_lead81_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 503, 'candidate_active_week_records': 503 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': 'lead79・lead80で保留した有名イベント。主催者の公式ページ、または公式ページが読めない場合は主催者名義のプレスリリース（2026-12-15利用者承認）の本文を確認して追加。'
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

