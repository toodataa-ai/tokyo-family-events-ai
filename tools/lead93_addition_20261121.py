#!/usr/bin/env python3
"""2026-12-21 user-requested search of the remaining 11 wards' tourism sites: missing events confirmed on the associations' / organizers' event pages (weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '99cbfe7aa456fd0f0d945cd7a719981b469f21c5'   # data-production after lead92 (717 active week records)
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
        _add(slug=slug,ward=ward,page=f'l93_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
# 2026-12-21 利用者指示「残りの11区の観光サイトも探して」→「よい」。特別区協議会の23区観光サイト一覧で特定した11区の観光サイトのイベント一覧から見つけた未掲載の行事（土日・登録祝日に開催があるもの）。観光協会・主催者のイベントページで日時・会場・休館日を確認。
W5 = [K26, K102, K109, K116, K123]
MUSEUM4 = [K26, K109, K116, K123]
E('edo-tokyo-dento-geinosai-opening-2027', '中央区', 'dento.html', '江戸東京伝統芸能祭 オープニングイベント「花のお江戸の伝統芸能祭！はじまりはじまり！」（日本橋三越本店）', 'https://www.chuo-kanko.or.jp/blogs/event/202610231356', [K102],
  '1/2 11:00〜（雅楽）、1/3 13:30〜（浪曲）・15:00〜（獅子舞）、各約30分', '日本橋三越本店 本館1階 中央ホール（中央区）', '無料（予約不要）', 'https://www.chuo-kanko.or.jp/cdn/shop/articles/hananoedonodentogeinosai2027-scaled.webp?v=1792731252',
  '都内各地で能楽・歌舞伎・邦楽などを楽しめる「江戸東京伝統芸能祭」の無料オープニング公演。1/2は雅楽、1/3は浪曲と獅子舞。', ['伝統芸能', 'お正月'], '屋内', False, '予約不要。',
  ['2027年1月2日（土）・3日（日）には、日本橋三越本店で無料のオープニングイベントも開催！', '公演日： 2027年1月2日 （土）11:00 開始', '会 場： 日本橋三越本店 本館1階 中央ホール', '料 金： 無料（予約不要）', '※公演時間は約30分（途中休憩なし）'],
  'B', 'unspecified', 'お正月に無料・予約不要で雅楽・浪曲・獅子舞を短時間で鑑賞できる',
  'C C A B A A A B', ['子ども向けとは書かれていない', '鑑賞が中心', '約30分で年齢を問わず見られる', '公演時間が決まっている', '百貨店の屋内', '無料', '予約不要', 'お正月らしい伝統芸能を親子で見られる'],
  '無料・予約不要で、約30分の伝統芸能を気軽に見られる（1/2・1/3）', '公演は1日1〜2回で時間が決まっている', child=False)
E('higashiginza-wa-to-hikari-winter-festa', '中央区', 'watohikari.html', '和と光のWinter Festa（東銀座・歌舞伎座周辺のイルミネーション）', 'https://www.chuo-kanko.or.jp/blogs/event/202611191011', W5,
  '17:00〜22:00', '歌舞伎座・銀座松竹スクエア・東劇ビル（中央区・東銀座駅周辺）', '観覧無料（料金の記載なし）', 'https://www.chuo-kanko.or.jp/cdn/shop/articles/2610_shouchiku_illumination_B1_n.jpg?v=1795049551',
  '歌舞伎座など東銀座駅周辺を、灯籠や和傘をイメージした「和」の光で彩る冬のイルミネーション。', ['イルミネーション'], '屋外', False, '予約の記載はない。',
  ['2026年11月20日(金)～2027年2月17日(水) 17:00～22:00', '今年も歌舞伎座や銀座松竹スクエア、東劇ビルといった東銀座駅周辺の各スポットが和モダンな光で輝きます。', '場所 歌舞伎座、銀座松竹スクエア、東劇ビル'],
  'B', 'unspecified', '歌舞伎座周辺の和のイルミネーションを家族で散歩しながら見られる',
  'C C A A B A A B', ['子ども向けとは書かれていない', '見て歩く', '年齢を問わない', '点灯時間内に自由に見られる', '屋外の夜間', '料金の記載がない', '予約の記載がない', '冬の夜の散歩を家族で楽しめる'],
  '点灯時間中いつでも東銀座駅周辺で見られる', '夜間の屋外で、料金の記載はない', child=False)
E('boj-currency-museum-kuniyoshi-fuku', '中央区', 'kuniyoshi.html', '貨幣博物館 企画展「国芳『福』あつめ ―故郷・日本橋で再発見―」', 'https://www.chuo-kanko.or.jp/blogs/event/202610191800', MUSEUM4,
  '9:30〜16:30（最終入館16:00）。月曜（祝休日は開館）と年末年始（12/29〜1/4）は休館', '日本銀行金融研究所 貨幣博物館（中央区日本橋）', '入館無料', 'https://www.chuo-kanko.or.jp/cdn/shop/articles/1792400192700-b82ad908-6e05-45d0-bce7-01cb6e97aff8_1.jpg?v=1792401156',
  '日本橋生まれの浮世絵師・歌川国芳の作品約50点を、描かれたお金や縁起物に注目して紹介する入館無料の企画展。', ['展示', '博物館'], '屋内', False, '予約の記載はない。',
  ['2026年10月30日(金)～2027年1月31(日) 9:30～16:30（最終入館は16:00まで）', '年末年始（12月29日～1月4日）', '月曜日（ただし、祝休日は開館）', '入館料 無料', '展示されるのは、貨幣博物館所蔵の国芳作品約50点。'],
  'B', 'unspecified', '入館無料で浮世絵とお金・縁起物の展示を見られる',
  'C C B A A A A B', ['子ども向けとは書かれていない', '展示を見る', '浮世絵の展示で年齢により楽しみ方が違う', '開館時間内に自由に見られる', '屋内', '入館無料', '予約の記載がない', 'お金の博物館を親子で見学できる'],
  '入館無料で開館時間内に自由に見られる', '年末年始（12/29〜1/4）と月曜は休館', child=False)
E('teppozu-inari-kanchu-misogi-2027', '中央区', 'kanchu.html', '第72回 鐵砲洲稲荷神社 寒中水浴大会「寒中禊」（観覧）', 'https://www.chuo-kanko.or.jp/blogs/event/202611261321', [Su110],
  '10:30〜（寒中禊は11:00〜）', '鐵砲洲稲荷神社（中央区湊1-6-7）', '観覧の料金の記載なし', 'https://www.chuo-kanko.or.jp/cdn/shop/articles/18..jpg?v=1794210938',
  '昭和30年から続く新年の伝統行事。無病息災を祈って冷水に身を沈める寒中禊を、一般の人も境内で観覧できる。', ['伝統行事', 'お正月'], '屋外', False, '水浴への参加は申込が必要。観覧は境内で可能。',
  ['2027年1月10日(日) 10:30～', '一般観覧者も境内にて観覧できます。', '開催場所 鐵砲洲稲荷神社(中央区湊1-6-7)', '神道の伝統行事を、今に受け継ぐ中央区の新年の風物詩の１つです！'],
  'B', 'unspecified', '新年の伝統行事の寒中禊を境内で観覧できる',
  'C C A B B unknown A B', ['子ども向けとは書かれていない', '観覧が中心', '年齢を問わず見られる', '開始時間が決まっている', '1月の屋外', '観覧の料金の記載がない', '観覧に予約の記載はない', '新年の風物詩を親子で見られる'],
  '新年の伝統行事を境内で間近に見られる（1/10）', '1月の屋外で、行事の時間が決まっている', child=False)
E('ikegami-honmonji-hashigonori-2027', '大田区', 'hashigo.html', '新春・はしご乗り（池上本門寺）', 'https://www.o-2.jp/event/hashigo2027/', [Su110],
  '15:00〜16:00（安全祈願14:30〜）。雨天時ははしご乗り中止', '池上本門寺 大堂前（大田区池上1-1-1）', '無料（見物自由）', 'https://www.o-2.jp/ota2022/wp-content/uploads/2025/11/はしご乗り-1-scaled.jpg',
  '大森鳶組合が約6mのはしごの上で華麗な技を披露する新春の奉納行事。どなたでも見物できる。', ['伝統行事', 'お正月'], '屋外', False, '見物自由で予約の記載はない。',
  ['開催日時・Date 2027年１月10日（日）15:00～16:00（安全祈願14：30～終了次第）', '参加費・Admission 無料（見物自由）', '会場・Place 池上本門寺 大堂前', '※雨天時は祈祷のみ行い、はしご乗りは中止となります。', 'どなたでもご覧になれますので、練習を重ねた巧みな技の数々をぜひお楽しみ下さい。'],
  'B', 'unspecified', '鳶職人のはしご乗りを無料で間近に見物できる',
  'C C A B B A A B', ['子ども向けとは書かれていない', '見物が中心', '年齢を問わず見られる', '時間が決まっている', '1月の屋外で雨天中止', '無料', '見物自由', '迫力ある伝統の技を親子で見られる'],
  '無料・見物自由で新春の技を間近に見られる（1/10）', '屋外で、雨天時ははしご乗りが中止', child=False)
E('tokyo-haneda-vickies-home-1226', '大田区', 'vickies.html', '東京羽田ヴィッキーズ Wリーグ ホームゲーム（vs アランマーレ秋田）', 'https://www.o-2.jp/event/vickies202612/', [S26],
  '19:00試合開始', 'EBARA WAVE ARENAおおた（大田区総合体育館）', '料金の記載なし（チケットは販売サイトで購入）', 'https://www.o-2.jp/ota2022/wp-content/uploads/2026/12/1219202526visual東京羽田ヴィッキーズ_002-scaled.jpg',
  '大田区を拠点とする女子バスケットボールのWリーグ所属チームのホームゲーム。', ['スポーツ観戦'], '屋内', True, 'チケットを販売サイトで購入。',
  ['2026年12月25日(金) 26日(土)', '対戦カード：東京羽田ヴィッキーズ vs アランマーレ秋田 試合開始：19:00', '会場 EBARA WAVE ARENAおおた （大田区総合体育館）', '下記URLよりご購入ください。'],
  'B', 'unspecified', 'トップリーグの女子バスケットボールを家族で観戦できる',
  'C C A B A unknown B B', ['子ども向けとは書かれていない', '観戦が中心', '年齢を問わず観戦できる', '試合時間が決まっている', '体育館の屋内', '料金の記載がない', 'チケットの購入が必要', 'スポーツ観戦を家族で楽しめる'],
  '地元チームのトップリーグの試合を屋内で観戦できる（12/26）', '夜19時開始で、チケットの購入が必要', child=False)
E('ryushi-memorial-plusone-kondo-aki', '大田区', 'ryushi_official.html', '川端龍子プラスワン（後期）「近藤亜樹 吾は、わたしは、」（大田区立龍子記念館）', 'https://www.ota-bunka.or.jp/facilities/ryushi/news/detail?113631', MUSEUM4,
  '9:00〜16:30（入館16:00まで）。月曜（1/11は開館）と年末年始は休館', '大田区立龍子記念館（大田区中央4-2-1）', '一般1,000円、中学生以下100円、未就学児無料', 'https://www.ota-bunka.or.jp/files/ryushi_plusone_kondo_FlyingTiger©Aki-Kondo-Courtesy-of-Nanzuka-300x186.jpg',
  '日本画家・川端龍子と現代アーティスト・近藤亜樹の作品が共演する展覧会。高橋龍太郎コレクションとの連携企画。', ['展示', '美術館'], '屋内', False, '入館の予約の記載はない。',
  ['会期 2026年11月21日（土）～2027年1月24日（日）', '開館時間 9:00～16:30（入館は16:00まで）', '1月11日（月・休）は開館し', '入館料 一般：1000円 中学生以下：100円', '未就学児及び障害者手帳等をお持ちの方とその介護者1名は無料'],
  'B', 'unspecified', '中学生以下100円・未就学児無料で日本画と現代アートの展示を見られる',
  'C C B A A B A B', ['子ども向けとは書かれていない', '展示を見る', '美術展で年齢により楽しみ方が違う', '開館時間内に自由に見られる', '屋内', '中学生以下100円、未就学児無料', '入館の予約の記載がない', '美術館を親子で見学できる'],
  '子どもの入館料が安く、開館時間内に自由に見られる', '年末年始と月曜は休館（1/11は開館）', child=False)
E('ozaki-theodora-yabe-taro-exhibition', '世田谷区', 'yabe_official.html', 'ぼくとお父さん展 〜矢部太郎とやべみつのり〜（旧尾崎テオドラ邸）', 'https://ozakitheodora.com/gallery-post/yabetaro_yabemitsunori/', [S26, K109, K116, K123],
  '10:00〜18:00（最終入館17:30）。木曜と年末年始（12/27〜1/7）は休館', '旧尾崎テオドラ邸（世田谷区豪徳寺2-30-16）', '料金の記載なし（チケット購入ページで確認）', '',
  '漫画家・矢部太郎さんと、父で絵本・紙芝居作家のやべみつのりさんの二人展。前期と後期で展示の一部を入れ替える。', ['展示'], '屋内', None, 'チケットの購入方法は公式ページで確認。',
  ['【前期】2026年11月28日(土) 〜 12月26日(土)', '【後期】2027年1月8日(金) 〜 1月26日(火)', '休館日 毎週木曜日・年末年始休館：2026年12月27日(日)〜2027年1月7日(木)', '開館時間 10:00〜18:00 (最終入館17:30)'],
  'B', 'unspecified', '絵本・漫画の作家親子の展示を親子で見られる',
  'C C B A A unknown unknown B', ['子ども向けとは書かれていない', '展示を見る', '漫画・絵本の展示で年齢により楽しみ方が違う', '開館時間内に自由に見られる', '屋内', '料金の記載がない', 'チケットの購入方法は公式ページで確認', '親子をテーマにした展示を家族で楽しめる'],
  '親子がテーマの漫画・絵本の展示を見られる', '年末年始（12/27〜1/7）と木曜は休館、料金は公式ページで確認', child=False)
E('arakawa-nazotoki-jyuwaki-goshi', '荒川区', 'nazotoki_detail.html', '荒川区×リアル謎解きゲーム「受話器越しの約束」', 'https://www.city.arakawa.tokyo.jp/a022/kankoleisure/kankou/r8_nazotoki.html', [K26, K102, K109],
  '期間中いつでも参加可能（想定プレイ時間3〜4時間）', '荒川区内各所（日暮里・西日暮里・町屋・三ノ輪橋・あらかわ遊園）', '無料（スマートフォンの通信料は参加者負担）', '',
  '荒川区内を走る鉄道をテーマに、まちを巡って謎を解く周遊型の謎解きゲーム。キットは区内4か所での配布か電子版で入手し、スマートフォンで進める。', ['謎解き', 'まち歩き'], '屋外', False, '予約・申込の記載はない。キットを入手して参加。',
  ['11月1日（日曜）から令和9年1月11日（月曜・祝日）まで（期間中いつでも参加可能）', '荒川区内各所（日暮里・西日暮里・町屋・三ノ輪橋・あらかわ遊園）', '参加費 無料（スマートフォンの通信料は参加者負担）', '想定プレイ時間 3～4時間程度', 'このイベントは、実際に参加者が頭と身体を使って謎を解く体験型ゲームイベントです。'],
  'B', 'unspecified', '無料で好きな日に、まちを巡る謎解きゲームに挑戦できる',
  'C A B A B A A B', ['子ども向けとは書かれていない', '謎を解きながら歩く', '3〜4時間かかりスマートフォンが必要', '期間中いつでも参加できる', '屋外を歩いて巡る', '無料', '予約の記載がない', '親子で協力して謎解きができる'],
  '無料・好きな日に参加でき、途中から再開もできる（1/11まで）', '3〜4時間かかり、スマートフォンが必要', child=False)
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead93-20261221.json' for w in ('2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'ginza-suzuran-happynewyear-0105': 'GINZA SUZURAN HappyNewYear!（獅子舞・1/5火）。開催日が平日で、掲載の週末・登録祝日に当たらない。',
    'hanepyon-christmas-greeting-1225': 'はねぴょんクリスマスグリーティング（東急プラザ蒲田・12/25金）。開催日が平日で、掲載の週末・登録祝日に当たらない。',
    'furuhama-lightup-2026': 'ふるはまライトアップ（〜12/25）。残りの開催日に掲載の週末・登録祝日がない（12/19〜20週は終了）。',
    'oji-kitsune-gyoretsu-2026': '王子狐の行列（12/31深夜）。区の観光サイトは「毎年12月31日」の例年の記載のみで、主催者の今年の公式ページを確認できていない。行列も深夜0時出発のため保留。',
    'matsuchiyama-daikon-matsuri-0107': '待乳山聖天 大根まつり（例年1/7）。区の観光サイトは例年の記載のみで、1/7は平日のため対象外。',
    'hoonji-manaita-biraki-0112': '報恩寺の爼開き（例年1/12）。区の観光サイトは例年の記載のみで、1/12は平日のため対象外。',
    'soseki-sanbo-kikakuten-4': '漱石山房記念館 企画展「夏目漱石と漱石山房 其の四」。冬季休業中は小中学生無料だが、展示は資料中心で家族向けと判断できず追加しない（利用者に保留と報告済み）。',
}
GENERATED = '2026-12-21T19:00:00+09:00'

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
        run['lead93_addition_20261221'] = {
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
        'run_id': 'lead93-addition-20261221', 'run_type': 'manual_verified_lead93_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-21', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '利用者の指示で、残りの11区（中央・新宿・台東・江東・大田・世田谷・渋谷・杉並・北・荒川・江戸川）の観光サイトを特別区協議会の一覧で特定し、イベント一覧から見つけた未掲載の行事9件を、観光協会・主催者のイベントページで日時・会場・休館日を確認して追加した。',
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
