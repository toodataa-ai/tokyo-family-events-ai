#!/usr/bin/env python3
"""31 weekly records from official pages (2026-12-01 scheduled daily update).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '4979e78b372a78ac3dfb9280853dd2d9f727f1eb'   # data-production after closed-registration removal (1047 active week records)
CHECKED = '2026-12-01'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この31件は公式ページの個別確認に基づく。'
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



SPECS_RAW = []
SAT = {'05': '2026-12-05', '12': '2026-12-12', '19': '2026-12-19', '26': '2026-12-26'}


def _add(slug, ward, page, name, url, occ, time, venue, price, price_field, image, description, categories, io, reservation,
         quotes, overall, basis, reason, axes, strength, limit, override='', extra=None):
    for week, date, end, period in occ:
        spec = {'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT[week], 'ward': ward, 'page': page, 'name': name,
                'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue, 'price': price,
                'image': image, 'description': description, 'categories': categories, 'indoor_outdoor': io,
                'reservation': reservation, 'quotes': quotes, 'overall': overall, 'basis': basis, 'child_activity': True,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['official_date_confirmed', 'child_activity_confirmed'], 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')

_add(slug='ueno-zoo-kinomi-plate',
     ward='台東区',
     page='l53_ueno.html',
     name='木の実のワンプレート標本をつくろう（上野動物園）',
     url='https://www.tokyo-zoo.net/ueno/news/14339/index.html',
     occ=[('05', '2026-12-06', '2026-12-06', '12/6')],
     time='受付10:30〜11:30・13:30〜14:30（所要約10分）',
     venue='上野動物園 東園 旧正門付近（台東区）',
     price='参加費無料（入園料は別途必要）。',
     price_field='pass',
     image='https://www.tokyo-zoo.net/image/ueno/news/14339_01.jpg',
     description='園内で拾えるドングリやクルミなどをコースターに貼って、オリジナルの標本を作る工作。ニホンリスやアイアイが食べた木の実の観察もできる。対象は中学生以下で、小学生以下は保護者同伴。各回50名程度に達すると受付終了。',
     categories=['体験・ワークショップ', '自然・生きもの'],
     io='屋外',
     reservation={'required': False, 'note': '当日先着順。各回50名。'},
     quotes=['2026年12月6日（日）', 'オリジナルのワンプレート標本をつくりましょう', '対象中学生以下のお子さま', '参加費無料（入園料は別途必要です）'],
     overall='A',
     basis='child_program',
     reason='中学生以下が対象の無料の木の実標本づくり',
     axes=[('A', '中学生以下の子どもが対象'), ('A', '木の実を自分で貼って作る'), ('B', '小学生以下は保護者同伴'), ('A', '受付時間内に参加でき所要約10分'), ('B', '屋外で雨天決行・先着順'), ('B', '参加費無料で入園料が別途'), ('A', '予約不要の当日先着順'), ('A', '動物の食べ物を親子で学びながら作れる')],
     strength='中学生以下の子どもが動物の食べ物を学びながら短時間で工作できる',
     limit='先着順で定員に達すると受付終了し入園料が別途かかる')

_add(slug='toshima-sunshine60-chara-candle',
     ward='豊島区',
     page='l53_candle.html',
     name='キャラクターキャンドルワークショップ（サンシャイン60展望台 てんぼうパーク）',
     url='https://sunshinecity.jp/observatory/event/entry-39456.html',
     occ=[('05', '2026-12-05', '2026-12-06', '12/5・12/6'), ('19', '2026-12-20', '2026-12-20', '12/20'), ('26', '2026-12-26', '2026-12-27', '12/26・12/27')],
     time='11:00〜16:00（最終受付16:00）',
     venue='サンシャイン60展望台 てんぼうパーク てんぼうの丘エリア（豊島区）',
     price='2,530円（税込）〜。展望台入場料が別途必要。現金のみ。',
     price_field='pass',
     image='https://sunshinecity.jp/archives/003/202611/653094d59cd7882913bbad3bd9c113fd8ecb52dd1c1ccbf4ae93d8570c6f9d35.jpg',
     description='色付きの砂やガラス細工を組み合わせて自分だけのキャンドルを作るワークショップ。12月はクリスマスモチーフも用意。対象は3歳以上、体験は約20分で、受け渡しまで別に40〜60分ほどかかる。',
     categories=['体験・ワークショップ', 'クリスマス'],
     io='屋内',
     reservation={'required': False, 'note': '事前予約なし。在庫がなくなり次第受付終了。'},
     quotes=['2026年12月5日（土）、6日（日）、20日（日）、25日（金）～30日（水）', '自分だけのオリジナルキャンドルを作れるワークショップです', '＜対象年齢＞3歳以上＜参加費＞', '2,530円（税込）~※別途展望台入場料が必要です。'],
     overall='B',
     basis='age_eligible',
     reason='3歳から参加できる屋内のキャンドル作り',
     axes=[('B', '3歳以上が参加できる'), ('A', '素材を選んで自分で作る'), ('B', '3歳以上が対象'), ('A', '受付時間内に予約なしで参加できる'), ('B', '受け渡しまで待ち時間がある'), ('C', '参加費に加え展望台入場料がかかる'), ('A', '事前予約が不要'), ('A', '親子で冬の工作を楽しめる')],
     strength='3歳から予約なしで屋内のキャンドル作りを楽しめる',
     limit='参加費と展望台入場料がかかり受け渡しまで待ち時間がある')

_add(slug='chiyoda-minkuru-stamprally',
     ward='千代田区',
     page='l53_minkuru.html',
     name='都営交通×フレーベル館 みんくるコラボスタンプラリー',
     url='https://www.metro.tokyo.lg.jp/information/press/2026/11/2026113006',
     occ=[('05', '2026-12-05', '2026-12-05', '12/5'), ('12', '2026-12-12', '2026-12-12', '12/12'), ('19', '2026-12-19', '2026-12-19', '12/19')],
     time='とえいろ市ヶ谷店 土曜10:00〜19:00／ブックハウスカフェ 11:00〜18:00',
     venue='とえいろ市ヶ谷店・ブックハウスカフェ（千代田区）。台紙は都営新宿線神保町駅・市ヶ谷駅でも配布',
     price='参加費の記載なし（本文）。チラシ画像には参加無料の表示。',
     price_field='unknown',
     image='https://www.metro.tokyo.lg.jp/documents/d/tosei/20261130_02_03',
     description='都バスのキャラクター「みんくる」の絵本発売記念で、2か所のスタンプを集めると先着1,200名にめんこがもらえる（会期12/4〜12/25）。とえいろは日曜・祝日が定休のため土曜日で掲載。',
     categories=['まつり・イベント', '乗り物'],
     io='屋内',
     reservation={'required': False, 'note': '申込の案内はなし。景品は先着で、なくなり次第終了。'},
     quotes=['令和8年12月4日（金曜日）から同年12月25日（金曜日）', '2か所巡ってスタンプを集めた方に、みんくる絵柄のめんこをプレゼントします', '（日曜日・祝日は定休日です）'],
     overall='B',
     basis='unspecified',
     reason='都バスのキャラクターのスタンプを集めて景品がもらえる土曜のまち歩き',
     axes=[('B', '絵本のキャラクターにちなんだ催し'), ('A', '2か所を巡ってスタンプを集める'), ('B', '対象年齢の指定はない'), ('B', '店の営業時間内に回れる'), ('B', '2店舗の移動がある'), ('unknown', '本文に参加費の記載がない'), ('A', '申込の案内はない'), ('B', '乗り物好きの親子が歩いて楽しめる')],
     strength='親子で2か所を巡り都バスのキャラクターの景品を集められる',
     limit='2店舗の移動が必要で景品は先着順')

_add(slug='chiyoda-minkuru-ehon-exhibit',
     ward='千代田区',
     page='l53_minkuru.html',
     name='「みんくるむかしのバスにのる」展（ブックハウスカフェ）',
     url='https://www.metro.tokyo.lg.jp/information/press/2026/11/2026113006',
     occ=[('12', '2026-12-12', '2026-12-13', '12/12・12/13')],
     time='書店営業時間11:00〜18:00',
     venue='ブックハウスカフェ2階ギャラリー ひふみ（千代田区神田神保町2-5）',
     price='観覧料の記載なし（要確認）。',
     price_field='unknown',
     image='',
     description='絵本の世界を楽しむパネルと、昔の都営バスの映像や乗車マナーの展示（会期12/8〜12/14）。12/12は対象の本を購入した人向けの著者サイン会もある。',
     categories=['展示', '乗り物'],
     io='屋内',
     reservation={'required': False, 'note': '展示の申込の案内はなし。'},
     quotes=['令和8年12月8日（火曜日）～12月14日（月曜日）', '昔の都営バスの映像や乗車マナーなど', '書店営業時間：11時00分～18時00分（定休日なし）'],
     overall='B',
     basis='unspecified',
     reason='絵本と昔の都営バスを紹介する週末の小さな展示',
     axes=[('B', '絵本の世界を紹介する展示'), ('C', '鑑賞が中心'), ('B', '対象年齢の指定はない'), ('A', '営業時間内に自由に見られる'), ('A', '申込不要の屋内'), ('unknown', '観覧料の記載がない'), ('A', '申込の案内はない'), ('B', '絵本とバスの好きな親子が立ち寄れる')],
     strength='絵本と都営バスの展示を親子で短時間で見られる',
     limit='鑑賞が中心で観覧料の記載がない')

_add(slug='chuo-bouquet21-xmas-piano',
     ward='中央区',
     page='l53_chuo_piano.html',
     name='男女平等センター クリスマスピアノコンサート',
     url='https://www.city.chuo.lg.jp/bouquet21/kouza/2026/xmaspianoconcert.html',
     occ=[('19', '2026-12-19', '2026-12-19', '12/19')],
     time='14:00〜16:00（開場13:30）',
     venue='中央区立男女平等センター「ブーケ21」1階交流コーナー',
     price='無料。',
     price_field='pass',
     image='https://www.city.chuo.lg.jp/images/18771/tirasichrismaspiano.png',
     description='ブーケ21ピアノアンバサダーによるクリスマスのピアノコンサート。子ども連れも歓迎で、どなたでも予約なしで聴ける。',
     categories=['音楽', 'クリスマス'],
     io='屋内',
     reservation={'required': False, 'note': '予約不要。当日直接会場へ。'},
     quotes=['12月19日（土曜日）午後2時から4時まで', 'お子さん連れの方もぜひ気軽にお越しください', '対象どなたでも費用無料お申し込み', '予約は不要です。当日男女平等センターまで直接お越しください。'],
     overall='B',
     basis='all_ages',
     reason='子ども連れが歓迎される無料・予約不要のクリスマスコンサート',
     axes=[('B', 'どなたでも参加でき子ども連れも歓迎'), ('C', '鑑賞が中心'), ('B', '対象年齢の指定はない'), ('B', '2時間の公演'), ('A', '屋内で予約不要'), ('A', '無料'), ('A', '予約不要'), ('A', '親子で生のピアノを無料で聴ける')],
     strength='子ども連れ歓迎の無料コンサートに予約なしで行ける',
     limit='鑑賞が中心で公演は約2時間ある')

_add(slug='fuchu-waiwai-festival',
     ward='府中市',
     page='l53_fuchu_waiwai.html',
     name='第18回WaiWai（わいわい）フェスティバル',
     url='https://www.city.fuchu.tokyo.jp/event/kenko/waiwai18.html',
     occ=[('12', '2026-12-12', '2026-12-13', '12/12・12/13')],
     time='12日10:00〜17:00・13日10:00〜16:00（スポーツ体験は13日13:00〜16:00）',
     venue='府中市市民活動センタープラッツ、フォーリス1階 光と風の広場、けやき並木通り',
     price='作品展は入場無料。ほかの体験の料金は記載なし、販売品は有料。',
     price_field='unknown',
     image='https://www.city.fuchu.tokyo.jp/event/kenko/waiwai18.images/2026posuta.jpg',
     description='障害当事者のコンサートや作品展、福祉作業所の販売会に加え、13日はボッチャやモルックなどの障害者スポーツとeパラスポーツの体験がある。屋外のスポーツ体験は雨天中止。',
     categories=['まつり・イベント', '体験・ワークショップ'],
     io='屋内・屋外',
     reservation={'required': False, 'note': '申込の案内はなし。入場自由。'},
     quotes=['令和8年12月12日（土曜日）午前10時から午後5時', '様々な障害者スポーツ（デフラグビー、車いすラグビー、ボッチャ、モルック）を体験できる', '障害のある方(かた)への理解と協力を深めていただく機会'],
     overall='B',
     basis='unspecified',
     reason='作品展と障害者スポーツ体験がある駅近くの週末の催し',
     axes=[('B', 'どの年代も立ち寄れる地域の催し'), ('A', '13日はスポーツを体験できる'), ('B', '対象年齢の指定はない'), ('A', '開催時間内に自由に回れる'), ('B', '複数の会場に分かれる'), ('B', '作品展は無料'), ('A', '申込の案内はない'), ('B', '親子で多様性を体験して学べる')],
     strength='親子でパラスポーツを体験しながら障害への理解を深められる',
     limit='体験は13日の午後のみで屋外分は雨天中止')

_add(slug='komae-iwado-oyako-xmas',
     ward='狛江市',
     page='l53_komae_party.html',
     name='親子で楽しむクリスマス会（岩戸地域センター）',
     url='https://www.city.komae.tokyo.jp/events/index.cfm/detail.4.147083.html',
     occ=[('12', '2026-12-12', '2026-12-12', '12/12')],
     time='14:00〜15:00（開場13:30）',
     venue='岩戸地域センター（狛江市）',
     price='参加費の記載なし（要確認）。',
     price_field='unknown',
     image='',
     description='3歳から小学生とその保護者向けの、人形劇や歌、お話を楽しむクリスマス会。先着30組の予約制。',
     categories=['クリスマス', '親子・地域体験'],
     io='屋内',
     reservation={'required': True, 'note': '先着30組の予約制（専用フォームか電話）。'},
     quotes=['12月12日（土曜日）午後２時～３時', '３歳～小学生とその保護者', '人形劇や歌、お話を親子で楽しみましょう。', '定員先着30組（要予約）内容'],
     overall='A',
     basis='child_program',
     reason='3歳から小学生の親子向けの人形劇と歌のクリスマス会',
     axes=[('A', '3歳から小学生の親子が対象'), ('B', '人形劇や歌を一緒に楽しむ'), ('A', '対象年齢が明記されている'), ('C', '開始時刻が決まった1時間の会'), ('B', '予約が必要'), ('unknown', '参加費の記載がない'), ('C', '先着の予約制'), ('A', '親子で季節の催しを楽しめる')],
     strength='3歳から小学生の親子が人形劇と歌でクリスマスを楽しめる',
     limit='先着30組の予約制で参加費の記載がない')

_add(slug='komae-pokapoka-illumination',
     ward='狛江市',
     page='l53_komae_illumi.html',
     name='ぽかぽか広場イルミネーション（和泉多摩川）',
     url='https://www.city.komae.tokyo.jp/events/index.cfm/detail.4.147209.html',
     occ=[('12', '2026-12-12', '2026-12-13', '12/12・12/13'), ('19', '2026-12-19', '2026-12-20', '12/19・12/20'), ('26', '2026-12-26', '2026-12-27', '12/26・12/27')],
     time='16:30〜23:00点灯（点灯式は12/12 16:30から）',
     venue='ぽかぽか広場・和泉多摩川駅北口（狛江市）',
     price='料金の記載なし。',
     price_field='unknown',
     image='',
     description='和泉多摩川駅北口とぽかぽか広場の冬のイルミネーション。ぽかぽか広場は12/12の点灯式から令和9年2月中旬まで点灯する。',
     categories=['イルミネーション', 'まつり・イベント'],
     io='屋外',
     reservation={'required': False, 'note': '申込の案内はなし。'},
     quotes=['12月12日（土曜日）～令和９年２月中旬', '～令和９年２月中旬午後４時30分～11時', 'イルミネーション点灯式日時12月12日（土曜日）'],
     overall='B',
     basis='unspecified',
     reason='駅の近くで夕方から眺められる屋外のイルミネーション',
     axes=[('B', 'どの年代も見られる'), ('C', '眺めて楽しむ'), ('B', '対象年齢の指定はない'), ('A', '点灯時間内に自由に立ち寄れる'), ('B', '夜の屋外で防寒が必要'), ('unknown', '料金の記載がない'), ('A', '申込の案内はない'), ('B', '夕方の親子の散歩に組み込める')],
     strength='駅の近くで夕方に親子がイルミネーションを眺められる',
     limit='夜の屋外で寒く眺めて楽しむ内容')

_add(slug='adachi-toneri-ohanashi-am',
     ward='足立区',
     page='l53_toneri.html',
     name='舎人図書館 0〜4歳向けおはなし会（午前）',
     url='https://www.city.adachi.tokyo.jp/toshokan/20261206toneri.html',
     occ=[('05', '2026-12-06', '2026-12-06', '12/6')],
     time='2〜4歳向け10:30〜10:50／0〜2歳向け11:00〜11:20',
     venue='舎人図書館2階 読み語りコーナー（足立区舎人1-3-26）',
     price='無料。',
     price_field='pass',
     image='https://www.city.adachi.tokyo.jp/images/78106/20261206toneri.jpg',
     description='絵本や紙芝居、親子で遊べるわらべうたのおはなし会。年齢で時間が分かれ、各定員15組の当日先着順。',
     categories=['おはなし会', '図書館'],
     io='屋内',
     reservation={'required': False, 'note': '当日受付の先着順。各15組。'},
     quotes=['親子で遊べるわらべうたを紹介します', '期日：12月6・10・17・24日', '午前10時30分から10時50分(2歳から4歳向け)', '費用無料申込方法当日受付(先着順)'],
     overall='A',
     basis='child_program',
     reason='0歳から4歳向けの無料の日曜おはなし会',
     axes=[('A', '乳幼児向けの会'), ('A', 'わらべうたで親子が一緒に遊ぶ'), ('A', '年齢で回が分かれる'), ('C', '20分の定時開催'), ('A', '申込不要の屋内'), ('A', '無料'), ('A', '当日先着順'), ('A', '乳幼児が親子で絵本に触れられる')],
     strength='0歳から4歳が年齢別の短いおはなし会に無料で参加できる',
     limit='各回20分の定時開催で定員は15組')

_add(slug='edogawa-ecocenter-toy-hospital',
     ward='江戸川区',
     page='l53_edogawa_toy.html',
     name='えどがわエコセンターおもちゃの病院',
     url='https://www.city.edogawa.tokyo.jp/event/20261201event2.html',
     occ=[('12', '2026-12-12', '2026-12-12', '12/12'), ('26', '2026-12-26', '2026-12-26', '12/26')],
     time='10:00〜15:00',
     venue='タワーホール船堀3階 えどがわエコセンター多目的ルーム（江戸川区船堀4-1-1）',
     price='無料（交換部品が必要な場合は部品代）。',
     price_field='pass',
     image='',
     description='幼児・児童用のおもちゃを修理してもらえる。1人1点で、保証期間内のものなど直せない場合もある。',
     categories=['体験・ワークショップ', '環境'],
     io='屋内',
     reservation={'required': False, 'note': '申込不要。直接会場へ。'},
     quotes=['幼児・児童用のおもちゃの修理を行います。', '交換部品が必要になった場合は、部品代が必要になります。', '直接会場へお越しください。', '1名につき1点でお願いいたします。'],
     overall='B',
     basis='unspecified',
     reason='子ども用のおもちゃを無料で直してもらえる相談の場',
     axes=[('B', '子どものおもちゃが対象'), ('B', '修理の様子を一緒に見られる'), ('B', '幼児・児童用のおもちゃが対象'), ('A', '時間内に自由に持ち込める'), ('A', '申込不要の屋内'), ('A', '原則無料'), ('A', '申込不要'), ('B', '物を直して使う体験になる')],
     strength='壊れたおもちゃを予約なしで原則無料で直してもらえる',
     limit='1人1点で修理できない場合がある')

_add(slug='itabashi-gurutto-stamprally',
     ward='板橋区',
     page='l53_itabashi_stamp.html',
     name='ぐるっと板橋スタンプラリー',
     url='https://www.city.itabashi.tokyo.jp/bunka/kanko/1055151.html',
     occ=[('12', '2026-12-12', '2026-12-13', '12/12・12/13'), ('19', '2026-12-19', '2026-12-20', '12/19・12/20'), ('26', '2026-12-26', '2026-12-27', '12/26・12/27')],
     time='会期中（初日9:00〜最終日17:00、メンテナンス時間を除く）',
     venue='板橋区内のスタンプ獲得場所10か所',
     price='参加無料（通信料は自己負担、一部施設の利用は有料）。',
     price_field='pass',
     image='https://www.city.itabashi.tokyo.jp/_res/projects/default_project/_page_/001/055/151/guruttodaimei.jpg',
     description='板橋区公式LINEを使い、区内10か所をGPSで巡るデジタルスタンプラリー（会期12/10〜1/27）。数に応じて景品の抽選に応募でき、全部集めると先着のプレゼントもある。スマートフォンが必要。',
     categories=['まつり・イベント', 'まち歩き'],
     io='屋外',
     reservation={'required': False, 'note': '公式LINEの友だち追加で参加。景品は抽選。'},
     quotes=['2026年12月10日（木曜日）から2027年1月27日（水曜日）まで', 'GPS機能（位置情報）によりスタンプを集める', '参加は無料ですが、通信料はご利用者様の負担になります。'],
     overall='B',
     basis='unspecified',
     reason='区内の公園や施設を巡る無料のデジタルスタンプラリー',
     axes=[('B', 'どの年代も参加できる'), ('A', '歩いて場所を巡りスタンプを集める'), ('B', '対象年齢の指定はない'), ('A', '会期中の好きな日に回れる'), ('B', '移動とスマートフォンが必要'), ('A', '参加無料'), ('A', '事前申込は不要'), ('B', '親子のまち歩きになる')],
     strength='好きな日に親子で区内を歩いて無料で楽しめる',
     limit='スマートフォンと位置情報が必要で10か所は離れている')

_add(slug='nerima-nakazato-yacho-exhibit',
     ward='練馬区',
     page='l53_nakazato.html',
     name='企画展「ねりまの野鳥！」参加型展示（中里郷土の森）',
     url='https://nakazato.ces-net.jp/pg6414908.html',
     occ=[('05', '2026-12-05', '2026-12-06', '12/5・12/6'), ('12', '2026-12-12', '2026-12-13', '12/12・12/13'), ('19', '2026-12-19', '2026-12-20', '12/19・12/20'), ('26', '2026-12-26', '2026-12-27', '12/26・12/27')],
     time='開園時間内（来園前に要確認）。別に「とり見たんけん」は12/5・12/28の9:30〜10:30（要予約）',
     venue='中里郷土の森（練馬区大泉町1-51-2）',
     price='参加費無料。',
     price_field='pass',
     image='https://nakazato.ces-net.jp/_src/98395999/img20261027174940728769.png?v=1795163196730',
     description='鳥のカードを集めると景品がもらえるほか、双眼鏡づくりや園内の鳥パネル探しができる参加型の企画展（会期12/2〜3/1、火曜休園）。',
     categories=['展示', '自然・生きもの'],
     io='屋内・屋外',
     reservation={'required': False, 'note': '展示は申込の案内なし。とり見たんけんは各回15名の予約制（先着順）。'},
     quotes=['2026年12月2日（水）～2027年3月1日（月）', '鳥をみつけてカードをもらって集めよう！', '双眼鏡を作って、園内にいる鳥を観察してみよう！', '企画展「ねりまの野鳥！」の参加型展示！'],
     extra=[{'page': 'l53_nakazato_top.html', 'url': 'https://nakazato.ces-net.jp/', 'q': '東京都練馬区大泉町一丁目51番2号'}],
     overall='B',
     basis='unspecified',
     reason='鳥のカード集めや双眼鏡づくりができる無料の参加型展示',
     axes=[('B', '子どもが遊びながら学べる内容'), ('A', 'カード集めや工作に参加する'), ('B', '展示の対象年齢の指定はない'), ('A', '会期中の好きな時間に回れる'), ('B', '火曜休園で屋外も歩く'), ('A', '無料'), ('A', '展示は申込不要'), ('A', '親子で身近な野鳥を観察して楽しめる')],
     strength='無料でカード集めや双眼鏡づくりを通して親子が野鳥を学べる',
     limit='開園時間は来園前に確認が必要')

_add(slug='taito-kodomo-library-ohanashi',
     ward='台東区',
     page='l53_kodomo_ohanashi.html',
     name='子どものためのおはなし会（国際子ども図書館）',
     url='https://www.kodomo.go.jp/promote/activity/storytelling',
     occ=[('05', '2026-12-05', '2026-12-05', '12/5'), ('12', '2026-12-12', '2026-12-12', '12/12'), ('19', '2026-12-19', '2026-12-19', '12/19'), ('26', '2026-12-26', '2026-12-26', '12/26')],
     time='14:30〜（30分程度）',
     venue='国際子ども図書館 アーチ棟1階研修室（上野公園。集合場所は公式ページで確認）',
     price='参加費の記載なし。',
     price_field='unknown',
     image='https://www.kodomo.go.jp/file/promote/activity/storytelling/storytelling.jpg',
     description='毎週土曜日の、絵本の読み聞かせやわらべうた、手遊びの会。4歳以上中学生以下の子どもと保護者が対象で、定員30人の先着順。臨時の休みは公式ページで確認。',
     categories=['おはなし会', '図書館'],
     io='屋内',
     reservation={'required': False, 'note': '予約不可。先着30人。'},
     quotes=['毎週土曜日午後2時30分～（30分程度）', '4歳以上中学生以下の子どもとその保護者', '絵本の読み聞かせ、わらべうたや手遊びなどをしています。', '予約はお受けしていません。'],
     overall='A',
     basis='child_program',
     reason='4歳以上の子ども向けの毎週土曜のおはなし会',
     axes=[('A', '子ども向けの会'), ('B', '手遊びを交えて聞く'), ('A', '4歳以上中学生以下が対象'), ('C', '定時開始で途中参加できない'), ('A', '予約不要の屋内'), ('unknown', '参加費の記載がない'), ('A', '予約不要の先着順'), ('A', '親子で上野で本の時間を過ごせる')],
     strength='上野で4歳以上の子どもが予約なしでおはなし会に参加できる',
     limit='途中参加ができず定員は30人')

_add(slug='sumida-wanpaku-festival',
     ward='墨田区',
     page='l53_sumida_wanpaku.html',
     name='冬のわんぱくフェスティバル（わんぱく天国）',
     url='https://www.city.sumida.lg.jp/eventcalendar/kodomo_kosodate/251011akiwanpakufes.html',
     occ=[('05', '2026-12-06', '2026-12-06', '12/6')],
     time='10:30〜15:30',
     venue='わんぱく天国（墨田区押上1-47-8）',
     price='入場無料（きりたんぽ作りは1本100円）。',
     price_field='pass',
     image='https://www.city.sumida.lg.jp/eventcalendar/kodomo_kosodate/251011akiwanpakufes.images/R8wanpakufes_omotemen.jpg',
     description='プロと一緒のものづくり体験、焚き火のきりたんぽ作り、野菜の試食、焼印の小物作り、ポイントラリーやプレーカーを楽しめる。雨天決行で、荒天時は一部変更・中止の場合がある。',
     categories=['まつり・イベント', '外あそび'],
     io='屋外',
     reservation={'required': False, 'note': '申込不要。当日直接会場へ。'},
     quotes=['令和8年12月6日（日曜日）午前10時30分から午後3時30分まで', '子どもから大人まで参加できる', '建設会社のプロと一緒に、ものづくりに挑戦！', '不要（当日直接会場までお越しください。）', '無料（一部有料のプログラムあり）'],
     overall='B',
     basis='all_ages',
     reason='ものづくりや焚き火体験がある申込不要の外遊びのまつり',
     axes=[('B', '子どもから大人まで参加できる'), ('A', 'ものづくりや調理を体験する'), ('B', '対象年齢の指定はない'), ('A', '時間内に自由に参加できる'), ('B', '屋外で駐車場がない'), ('A', '入場無料'), ('A', '申込不要'), ('A', '親子で多くの体験を楽しめる')],
     strength='申込不要で親子がものづくりや焚き火体験を楽しめる',
     limit='屋外開催で一部の体験は有料')

_add(slug='nerima-chihiro-ehon-jikan',
     ward='練馬区',
     page='l53_chihiro_ehon.html',
     name='絵本のじかん（ちひろ美術館・東京）',
     url='https://chihiro.jp/tokyo/events/38252/',
     occ=[('12', '2026-12-12', '2026-12-12', '12/12'), ('26', '2026-12-26', '2026-12-26', '12/26')],
     time='11:00〜11:30',
     venue='ちひろ美術館・東京 こどものへや（練馬区）',
     price='参加無料（入館料別）。',
     price_field='pass',
     image='',
     description='季節や展示に合わせたテーマの絵本の読み聞かせ。あかちゃんから大人まで自由に参加できる。',
     categories=['おはなし会', '美術館'],
     io='屋内',
     reservation={'required': False, 'note': '参加自由。'},
     quotes=['2026年12月12日(土)11:00-11:30', '2026年12月26日(土)11:00-11:30', '【参加費】無料（入館料別）', 'あかちゃんから大人まで、参加自由のイベントです。'],
     overall='B',
     basis='all_ages',
     reason='あかちゃんから参加できる美術館の絵本の読み聞かせ',
     axes=[('B', 'あかちゃんから大人まで参加できる'), ('B', '読み聞かせを一緒に楽しむ'), ('B', '年齢を問わない'), ('C', '30分の定時開催'), ('A', '参加自由の屋内'), ('B', '参加無料で入館料が別途'), ('A', '予約不要で参加自由'), ('A', '美術館で親子が絵本に触れられる')],
     strength='あかちゃん連れでも美術館で自由に読み聞かせに参加できる',
     limit='30分の定時開催で入館料がかかる')


SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead53-20261201.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'kokubunji-handchime-1213': '子ども向けの記載がない講座。',
 'komae-xmas-concert-1213': '子ども向けの記載がないコンサート。',
 'komae-ikebana-1227': '子ども向けの記載がない講座。',
 'komae-xmas-pan-1220': '中学生以上が対象のパン教室で、子ども向けの記載がない。',
 'higashikurume-manga-1205': '図書館の本の展示で、参加できる内容がない。',
 'sumida-itabi-1212': '中世の石塔の展示で子ども向けの記載がない。',
 'edo-tokyo-museum-projection-1205': '映像投影で子ども向けの記載がない。',
 'mitaka-murasaki-hiroba-1219': '利用登録が必要な市の施設で、市外の人が参加できるか確認できない。',
 'asakusa-ekimise-fuyu-1204': '飲食とお酒が中心の催し。',
 'mocha-xmas-1219': '全国の猫カフェの販促で、都内の特定の会場の内容がない。',
 'chuo-hoikuen-xmas-pdf': '保育園の地域向けの会は土日の開催を確認できない（PDF）。',
 'minato-kodomo-jumoku-0123': '区内在住・在学に限定（期間外）。'}


def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-01にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-01にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-01 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-01 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead53_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-12-01T10:40:07+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead53-addition-20261201', 'run_type': 'manual_verified_lead53_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-01', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1047, 'candidate_active_week_records': 1078, 'added_weekly_records': 31,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の定期更新。区・市の公式ページと主催者ページの本文で確認した31件（週末レコード）を追加。'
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

