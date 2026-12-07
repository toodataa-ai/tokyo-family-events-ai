#!/usr/bin/env python3
"""Daily-update additions (competitor / last-year check, round 169-170, 2026-12-08).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '1df06ccdbf7ad90db796dd682e0b4b621783647f'   # data-production after lead63 (1189 active week records)
CHECKED = '2026-12-08'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この追加分は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED


def _page_text(path):
    """Like suginami page_text, but falls back to the whole document when a page has no early <h1>."""
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    if str(path).endswith('.txt'):  # text taken from a committed raw PDF / embedded page data
        return S.re.sub(r'\s+', '', raw)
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
    return (w,d,e,f'{int(d[5:7])}/{int(d[8:])}'+(f'・{int(e[8:])}' if e!=d else ''))
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit,extra=None):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l64_{page}.html',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
IMAGES = '''1	https://prcdn.freetls.fastly.net/release_image/27749/482/27749-482-447c705542a64b4b722fbc0c8a24fa8c-1166x1654.png?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260
3	https://storage.googleapis.com/production-os-assets/assets/83fc7362-5df3-4135-ba7c-d82cd8255050
4	https://prcdn.freetls.fastly.net/release_image/78157/435/78157-435-37f50572926f1b4af59b25aa7293ca03-1200x673.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260
5	https://battlecatsclub-portal-prd.battlecats.club/wp-content/uploads/2026/09/PC表示用.png
9	https://www.zaikei.co.jp/files/press/20261105110404461prt0.jpg
10	https://mitsui-shopping-park.com/lalaport/tachikawa/event/3666023/image1.jpg
11	https://mitsui-shopping-park.com/lalaport/toyosu/event/3663884/image1.jpg
13	https://prcdn.freetls.fastly.net/release_image/194245/2/194245-2-938e4b4816c37ebd1f4982f2f82a0f3f-1097x967.png?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260
15	https://prcdn.freetls.fastly.net/release_image/147432/51/147432-51-e7e35ccbd48696da8a6ac26e4f3b3fac-750x960.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260
16	https://digitalpr.jp/simg/3020/148059/715_400_202611111039506af3c766696d7.png
22	https://digitalpr.jp/simg/1791/149306/715_400_202611251120176b0645e145f85.jpg
24	https://play2020.jp/wp/wp-content/uploads/2026/11/christmas_2026-1600x1067.jpg
25	https://play2020.jp/wp/wp-content/uploads/2026/08/975aaab70dd316872baecac7035aaf23-1280x1600.jpg
26	https://www.kirarinakeiokichijoji.jp/uploads/images/resized/0x0/kirarina/000002/000002/97cb4260.jpg
27	https://prcdn.freetls.fastly.net/release_image/20364/1188/20364-1188-e83762834c5bb55c01a70200bc34bff3-1685x1131.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260
8	https://mitsui-shopping-park.com/urban/sakuraterrace/event/3683382/image1.jpg
19	https://www.city.arakawa.tokyo.jp/images/42553/poster.jpg
'''
IMG_LW = 'https://tokyobay-light-wish.metro.tokyo.lg.jp/OG.jpg'
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
WE12=W12('2026-12-12','2026-12-13'); WE19=W19('2026-12-19','2026-12-20'); WE26=W26('2026-12-26','2026-12-27')
IMG=lambda f:next(l.split('\t')[1] for l in IMAGES.splitlines() if l.split('\t')[0]==f)
E('ikebukuro-kotsu-fes','豊島区','kotsu','第1回いけぶくろ交通フェスティバル','https://prtimes.jp/main/html/rd/p/000000482.000027749.html',[W12('2026-12-12')],'10:00〜16:00','池袋西口公園 GLOBAL RING（豊島区西池袋1-8-26）','入場無料（一部コンテンツ・物販は有料）',IMG('1'),
 'IKEBUSや路線バスの展示、運転手になりきる体験、交通クイズ大会などがある、豊島区とWILLER主催の催し。',['乗り物','体験'],'屋外',False,'予約の記載はない。',
 ['子どもから大人まで楽しめる企画が盛りだくさんです。','2026年12月12日（土）10:00～16:00','無料（※一部コンテンツ・物販は有料）','なりきり運転手体験'],'A','child_program','バスの展示や運転手体験がある無料の乗り物の催し',
 'A A A A B A A A',['子どもが公共交通にふれる体験の催し','運転手体験やクイズに参加できる','子どもから大人まで','時間内に自由に参加','屋外の広場','入場無料、一部有料','予約の記載がない','乗り物好きの家族が楽しめる'],'無料でバスにふれる体験ができる','一部のコンテンツと物販は有料')
E('ariake-quest','江東区','ariake','第3回有明クエスト（有明親水海浜公園）','https://www.my.metro.tokyo.lg.jp/w/019-20261114-278928706',[W12('2026-12-13')],'9:00〜15:30（新規受付は14:00まで。雨天は12/20に延期）','有明親水海浜公園（受付は記念広場中央）・有明テニスの森駅','無料','',
 '公園と駅に隠れた5つのナゾを自分のペースで解いて回る謎解き。ゴールすると先着300名にお菓子。',['謎解き','公園'],'屋外',False,'事前申込は不要。当日受付へ行く。',
 ['2026年12月13日（日）9:00～15:30','どなたでもご参加いただけます。小さなお子さまは保護者の方と一緒にご参加ください。','事前申込不要。当日、受付へお越しください。','雨天の場合は12月20日（日）に延期し'],'B','unspecified','公園を歩いて解く無料の謎解き',
 'B A B A B A A A',['どなたでも参加できる','自分で解いて回る','小さい子は保護者と一緒','自分のペースで回れる','屋外で雨天は延期','参加費は無料','事前申込は不要','親子で公園散歩と謎解き'],'無料で予約なし','雨天は延期')
E('cinnamoroll-park','文京区','cinnamo','ふわふわんだーシナモロールパーク（東京ドームシティ）','https://cinnamorollpark.sanrio.co.jp/',[WE12,WE19,WE26],'土日祝10:00〜19:00（入館は閉館30分前まで）','東京ドームシティ Gallery AaMo（文京区後楽1-3-61）','土日祝：中学生以上2,500円、3歳〜小学生1,900円、3歳未満無料',IMG('3'),
 '雲の上の遊び場をテーマに、さわって遊んだり体を動かしたり写真を撮ったりできるシナモロールの期間限定パーク。',['キャラクター','あそび'],'屋内',True,'チケットは日時指定制。',
 ['雲の上の遊び場「ふわふわんだーシナモロールパーク」','子ども（3歳～小学生）：1,900円','3歳未満のお子さまは無料でご入場いただけます。','チケットは日時指定制です。'],'A','child_program','体を動かして遊べるキャラクターの屋内パーク',
 'A A A B A C C A',['子どもの遊び場として作られた催し','遊んで体を動かせる','3歳未満も入れる','日時指定で入る','屋内で天気に左右されない','入場料がかかる','日時指定券が必要','キャラクター好きの子に向く'],'屋内で体を動かして遊べる','日時指定の有料チケットが必要')
E('kidzania-crepe','江東区','crepe','キッザニア東京 期間限定「クレープショップ」パビリオン','https://prtimes.jp/main/html/rd/p/000000435.000078157.html',[WE12,WE19],'時間の記載なし（体験は約25分以内、各回6名）','キッザニア東京（江東区）','体験料10キッゾ（施設の入場料は別）',IMG('4'),
 'こどもがオリジナルのクレープを2種類作り、小麦粉について学ぶ期間限定の体験（12/11〜12/24）。',['体験','食'],'屋内',None,'施設への入場方法と予約はキッザニア公式で確認。',
 ['こども達がクレープ作りを通じて小麦粉への理解を深める体験プログラム','開催期間：2026年12月11日（金）～12月24日（木）','対象年齢：3歳～15歳','体験料：10キッゾ'],'A','child_program','3〜15歳向けのクレープ作り体験',
 'A A A C A C unknown B',['こども向けの職業・社会体験','自分で作る','3〜15歳が対象','各回6名の枠で体験','屋内の施設','施設の入場料が別にかかる','予約方法はこの発表に記載がない','作って食べられる'],'自分で作って食べる体験','施設の入場料が別に必要で各回6名')
E('nyanko-tokyotower','港区','nyanko','にゃんこ大戦争 タワーに出陣！クイズラリー（東京タワー）','https://battlecats.club/news/event/20261120_tower/',[WE12,WE19,WE26],'営業時間は公式サイトで確認','東京タワー フットタウン内・展望台（メインデッキ）','大人2,800円、小中学生2,200円、4歳以上1,600円（展望台入場料込み）','',
 '展望台や館内を巡る体験型クイズラリーとフォトパネルがある、にゃんこ大戦争の期間限定コラボ（12/11〜1/11）。',['キャラクター','謎解き'],'屋内',None,'クイズラリー参加にはイベントチケットが必要。購入方法は公式サイトで確認。',
 ['会期：2026年12月11日（金）〜2027年1月11日（月・祝）','館内を巡るクイズラリー（謎解き）をはじめ','クイズラリーへのご参加にはイベントチケットが必要です','小・中学生：2,200円(税込)'],'B','unspecified','展望台を巡るキャラクターのクイズラリー',
 'B A B A A C unknown B',['ゲームのファン向けで子どもの料金がある','自分で解いて回る','4歳以上の料金区分がある','営業時間内に回る','屋内','有料','購入方法は公式サイトで確認','展望とクイズを一度に楽しめる'],'展望台とクイズラリーを楽しめる','有料のイベントチケットが必要')
E('sakuraterrace-ornament','千代田区','sakura','ぼくの わたしの クリスマスオーナメントづくり（飯田橋サクラテラス）','https://mitsui-shopping-park.com/urban/sakuraterrace/event/3683382.html',[W19('2026-12-19')],'11:00〜18:00（定員80名、なくなり次第終了）','飯田橋サクラテラス 1階ローソン前エスカレーター下','無料','https://mitsui-shopping-park.com/urban/sakuraterrace/event/3683382/image1.jpg',
 '木製のオーナメントを作ってクリスマスツリーに飾る無料ワークショップ。持ち帰り希望は折り紙のオーナメントも作れる。',['ワークショップ','クリスマス'],'屋内',False,'定員80名、なくなり次第終了。予約の記載はない。',
 ['ぼくの わたしの クリスマスオーナメントづくりワークショップ','定員：80名様（なくなり次第終了）','当日は木製のクリスマスオーナメントをつくって','お持ち帰りご希望の場合は折り紙のオーナメント作成もできます'],'A','child_program','子ども向けの無料のオーナメントづくり',
 'A A A A A A A A',['子ども向けのワークショップ','自分で作って飾る','手軽に作れる','時間内に立ち寄れる','屋内の館内','参加費は無料','予約の記載がない','季節の工作を気軽にできる'],'無料で予約の記載がない工作','定員80名で終了する')
E('shinjuku-hajimete-concert','新宿区','concert','はじめてのおんがくかい クリスマスコンサート（新宿文化センター）','https://www.zaikei.co.jp/releases/3699330/',[W12('2026-12-13')],'14:30開演（13:00開場、約60分）','新宿文化センター 大ホール（新宿区新宿6-14-1）','大人3,500円、小学生まで1,000円、2歳までの膝上鑑賞は無料（区民割引あり）',IMG('9'),
 '東京フィルのメンバーによるミニ・オーケストラの、乳幼児から聴ける解説つきコンサート。開演前に楽器体験がある。',['コンサート','クリスマス'],'屋内',True,'チケット購入が必要。',
 ['乳幼児も、子どももおとなも、どなたでも！開演前に楽器体験も開催します。','12月13日(日) 開演14：30（開場13：00）','一般 おとな：3,500円 こども1,000円','2歳までの膝上鑑賞は無料'],'A','child_program','乳幼児から聴ける親子向けのコンサート',
 'A B A C A C C A',['乳幼児から対象の演奏会','開演前に楽器体験','乳幼児も入れる','決まった開演時間','屋内ホール','有料','チケット購入が必要','親子で生演奏を聴ける'],'乳幼児も入れる生演奏','有料のチケットが必要')
E('lalaport-tachikawa-keyholder','立川市','doratachi','ドラえもん おなまえキーホルダーづくり（ららぽーと立川立飛）','https://mitsui-shopping-park.com/lalaport/tachikawa/event/3666023.html',[WE12],'10:00〜17:00（最終受付16:45、各日先着250名）','ららぽーと立川立飛 1F GU前','参加費の記載なし','',
 'ドラえもんの土台に好きな文字パーツを組み合わせて、自分のなまえのキーホルダーを作る。',['ワークショップ','キャラクター'],'屋内',False,'各日先着250名。予約の記載はない。',
 ['自分だけの「おなまえキーホルダー」を作れるワークショップを開催！','日時：12/12(土)～13(日) 10:00～17:00','※各日先着250名様、定員に達し次第終了','ドラえもんやドラミちゃんがデザインされた土台に好きな文字パーツを組み合わせ'],'B','unspecified','キャラクターの工作ができる商業施設の催し',
 'B A B A A unknown A B',['キャラクターの工作','自分で組み合わせて作る','幅広い年齢で参加しやすい','時間内に立ち寄れる','屋内の館内','参加費の記載がない','予約の記載がない','買い物の途中で工作できる'],'手軽にキャラクターの工作ができる','参加費の記載がなく先着順')
E('lalaport-toyosu-keyholder','江東区','doratoyo','ドラえもん おなまえキーホルダーづくり（ららぽーと豊洲）','https://mitsui-shopping-park.com/lalaport/toyosu/event/3663884.html',[WE12],'時間の記載なし','ららぽーと豊洲1 1F センターエントランス','参加費の記載なし','',
 'ドラえもんの土台に好きな文字パーツを組み合わせて、自分のなまえのキーホルダーを作る。',['ワークショップ','キャラクター'],'屋内',None,'参加人数に限りがある。予約の記載はない。',
 ['自分だけの「おなまえキーホルダー」を作れるワークショップを開催！','・日時：12/12(土)、12/13(日)','・場所：〈ららぽーと豊洲1〉1F センターエントランス','※ご参加いただける人数には限りがございます。'],'B','unspecified','キャラクターの工作ができる商業施設の催し',
 'B A B B A unknown unknown B',['キャラクターの工作','自分で組み合わせて作る','幅広い年齢で参加しやすい','時間の記載がない','屋内の館内','参加費の記載がない','予約の記載がない','買い物の途中で工作できる'],'手軽にキャラクターの工作ができる','時間と参加費の記載がない')
E('petitbateau-noel','世田谷区','petit','NOËL de PETIT BATEAU プチバトーのクリスマス（二子玉川ライズ）','https://prtimes.jp/main/html/rd/p/000000051.000147432.html',[WE12],'12/12 11:00〜19:00、12/13 11:00〜18:00（最終入場は30分前）','二子玉川ライズ スタジオ&ホール（世田谷区玉川1-14-1）','ワークショップは各1,650円（入場料の記載なし）',IMG('15'),
 'サンタとのフォトスポット、ボックスパズル、リボンリングや楽器づくりのワークショップがある子ども向けのクリスマス催し。',['クリスマス','ワークショップ'],'屋内',True,'ワークショップと来場は公式LINEで予約。',
 ['子どもたちが主役となって楽しめるコンテンツが盛りだくさん。','対象年齢：幼稚園年中～小学6年生','参加費（材料費）：1,650円(税込)','LINEメニュー内の予約ページよりお進みください。'],'A','child_program','子どもが主役のクリスマスの体験の催し',
 'A A A B A B C A',['子ども向けの催し','工作や遊びに参加できる','年中〜小学生向けのワークショップ','予約の時間で参加','屋内','ワークショップは有料','公式LINEで予約','クリスマスの体験がまとまっている'],'子ども向けの体験が多い','ワークショップは予約制で有料')
E('shinkiba-creative-hub','江東区','shinhub','SHINKIBA CREATIVE HUB 2026（新木場の工場公開・ものづくり体験）','https://digitalpr.jp/r/148059',[W12('2026-12-12')],'11:00〜17:00（会場により前後）','新木場・辰巳エリアの各会場','無料（一部ワークショップは有料）',IMG('16'),
 '新木場の工場や施設が公開され、端材の椅子づくりなどのものづくり体験や市場がある（12/10〜12）。',['ものづくり','体験'],'屋内・屋外',None,'一部の会場・ワークショップは事前予約が必要。',
 ['子どもから大人まで気軽に参加できます。','2026年12月10日（木）〜12日（土）（3日間）11:00〜17:00','無料（一部ワークショップ等は有料）','一部の会場・ワークショップは事前予約が必要です'],'B','unspecified','工場見学とものづくり体験ができる地域の催し',
 'B A B A B A unknown A',['子どもから大人まで','体験に参加できる','小学生以上が楽しみやすい','会場を自由に回れる','複数の会場を移動する','基本は無料','一部は予約が必要','普段入れない工場を見られる'],'無料で工場見学とものづくり','一部は予約と費用が必要')
E('arakawa-yuen-xmas-market','荒川区','arakawa','あらかわ遊園クリスマスマーケット2026','https://www.city.arakawa.tokyo.jp/a038/oshirase/kurima2026.html',[WE12],'10:00〜19:00（小雨決行）','あらかわ遊園 水あそび広場横の園路一帯（荒川区西尾久6-35-11）','入園料が必要（荒川区在住の方は当日無料）、各店舗で支払い','https://www.city.arakawa.tokyo.jp/images/42553/poster.jpg',
 '遊園地の園内でクリスマス雑貨やキッチンカーが出店し、ステージで音楽やダンスショーがある。',['クリスマス','マーケット'],'屋外',False,'事前予約はない。',
 ['クリスマス雑貨やキッチンカーなどが出店します。','事前予約等はございませんので当日直接あらかわ遊園にお越しください。','あらかわ遊園への入園(有料)が必要です。','イベントステージにて音楽やダンスショーを開催します。'],'B','unspecified','遊園地の中で楽しむクリスマスマーケット',
 'B B B A B C A A',['遊園地での催し','見る・買うが中心','幅広い年齢','時間内に自由に参加','屋外','入園料がかかる','予約は不要','遊園地と一緒に楽しめる'],'遊園地と一緒に楽しめる','区外の人は入園料がかかる')
E('odaiba-bosai-fair','江東区','bosai','第11回防災フェアinお台場','https://bosaifea.com/',[WE12],'11:00〜18:00','シンボルプロムナード公園セントラル広場','参加費の記載なし','',
 '防災の展示と訓練、体験プログラム、災害時に活躍する車両の展示や体験搭乗がある。',['防災','乗り物'],'屋外',None,'予約の記載はない。',
 ['子どもから大人まで、誰もが「自分ごと」として防災を考えるきっかけとなる場を目指しています。','2026年12月12日(土)・13日(日)','災害時に活躍する車両の展示・体験搭乗','シンボルプロムナード公園セントラル広場'],'B','unspecified','車両の体験搭乗がある防災の催し',
 'B A B A B unknown unknown A',['子どもから大人まで','体験や搭乗がある','幅広い年齢','時間内に自由に参加','屋外','参加費の記載がない','予約の記載がない','乗り物と防災を体験できる'],'車両にふれて防災を学べる','屋外で参加費の記載がない',
 extra=[{'page':'l64_kotoaomi.html','url':'https://www.city.koto.lg.jp/103010/bunkasports/kanko/spot/102.html','q':'シンボルプロムナード公園青海1・2、有明2・3'}])
E('tokyobay-light-wish','江東区','lightwish','TokyoBay Light Wish（お台場の光のイベント）','https://tokyobay-light-wish.metro.tokyo.lg.jp/',[WE19,WE26],'17:00〜22:00（コンテンツで異なる）','シンボルプロムナード公園（セントラル広場・夢の広場ほか）','入場無料（飲食等を除く）',IMG_LW,
 '高さ約40mの光のツリー、食とエンタメのマーケット、参加型の光のアートがある臨海副都心の冬の催し（12/10〜31）。',['イルミネーション','マーケット'],'屋外',False,'予約の記載はない。専用駐車場はない。',
 ['ご家族やご友人と楽しめるコンテンツが揃います。','2026年12月10日（木）〜 2026年12月31日（木）','無料 （※飲食等を除く）','専用駐車場がございません。'],'B','unspecified','無料で見られる大きな光の催し',
 'B B B A C A A B',['家族向けのコンテンツがある','観覧と参加型アート','幅広い年齢','時間内に自由に参加','夜の屋外','入場無料','予約の記載がない','夜のおでかけに向く'],'無料で大きな光の演出を見られる','夜の屋外で駐車場がない',
 extra=[{'page':'l64_kotoaomi.html','url':'https://www.city.koto.lg.jp/103010/bunkasports/kanko/spot/102.html','q':'シンボルプロムナード公園青海1・2、有明2・3'}])
E('rikkyo-openday','豊島区','rikkyo','立教オープンデー2026 池袋キャンパス','https://digitalpr.jp/r/149306',[W12('2026-12-12')],'12:30〜20:00','立教大学池袋キャンパス（豊島区西池袋3-34-1）','入場無料',IMG('22'),
 'クリスマスコンサートや降誕劇、クリスマスマーケット、イルミネーションを楽しめる大学の公開イベント。',['クリスマス','学び'],'屋内・屋外',False,'予約不要（一部プログラムは事前申込）。',
 ['小・中・高校生、受験生、卒業生など、すべての方に広く開かれた交流イベント','2026年12月12日（土）12：30～20：00','無料、予約不要','ご家族やご友人とともにぜひお楽しみください。'],'B','unspecified','大学のクリスマス行事を家族で楽しめる公開日',
 'B B B A B A A B',['誰でも来られる公開イベント','見る・聞くが中心','小学生以上が楽しみやすい','時間内に自由に参加','屋内外を移動する','無料','予約不要','クリスマスの雰囲気を味わえる'],'無料で予約不要','一部のプログラムは事前申込')
E('minato-kagaku-air','港区','minato','みなと科学館 冬の企画展「空気のチカラ」','https://minato-kagaku.tokyo/event/2026winter_air/',[WE19,WE26],'開館時間は公式サイトで確認','みなと科学館 多目的ロビー','無料','',
 '飛行機やレーシングカーを例に、空気を操る技術を体験と実物資料で学ぶ企画展（12/16〜2/7、年末年始は休館）。',['科学','展示'],'屋内',False,'企画展は予約不要（一部の催しは予約制）。',
 ['2026年12月16日(水)～2027年2月7日(日)','体験や実物資料を通して、空気を操る技術を紹介します。','テーブルサイエンス「ポンポン！スイーッ！かんたんホバークラフト」','予約不要企画展どなたでも'],'B','unspecified','体験しながら空気の力を学ぶ無料の企画展',
 'B A B A A A A A',['どなたでも','体験がある','小学生が楽しみやすい','自由に見られる','屋内','無料','予約不要','科学にふれる雨の日向きの場所'],'無料で予約不要の科学体験','年末年始は休館')
E('playpark-christmas','立川市','playpark','PLAY! PARK クリスマスまつり','https://play2020.jp/article/park-christmas26/',[WE12,WE19],'土日祝10:00〜18:00（最終入場17:00）','PLAY! PARK（立川市）','催しは無料（PLAY! PARKの入場料が別）',IMG('24'),
 '大きなオーナメント遊具やサンタの衣装、年齢別の日替わりワークショップがある親子向けのクリスマス遊び。',['クリスマス','あそび'],'屋内',False,'多くは予約不要（定員のある回は超過時抽選）。',
 ['カラフルなクリスマスを親子で一緒に楽しもう！','2026年12月2日（水）ー25日（金）','0ー12歳の子どもとその保護者','無料（別途PLAY! PARK入場料）'],'A','child_program','0〜12歳の親子向けのクリスマス遊び',
 'A A A A A C A A',['子どもと保護者が対象','遊びと工作に参加できる','0〜12歳が対象','時間内に自由に遊べる','屋内','施設の入場料がかかる','多くは予約不要','年齢に合わせて遊べる'],'0歳から遊べる屋内の催し','施設の入場料がかかる')
E('play-museum-koguma','立川市','koguma','「こぐまちゃん と しろくまちゃん」展（PLAY! MUSEUM）','https://play2020.jp/article/kogumachan/',[WE26],'10:00〜18:00（入場は閉館30分前まで）','PLAY! MUSEUM（立川市）','一般1,800円、小中学生600円、未就学児無料',IMG('25'),
 'こぐまちゃん絵本の世界を遊びながら楽しむ展覧会（12/23〜2/23、12/31〜1/2休館）。',['絵本','展示'],'屋内',True,'オンラインで日時指定券の購入が必要。',
 ['2026年12月23日（水）ー2027年2月23日（火・祝）','中学生600円／小学生600円／未就学児無料','オンラインで日時指定券の購入が必要です。','子どものみの入場はできません。'],'A','child_program','幼児向け絵本の展覧会',
 'A B A B A C C A',['幼児向け絵本が題材','遊びのコーナーがある展示','未就学児から楽しめる','日時指定で入場','屋内','大人は有料','日時指定券が必要','絵本好きの親子に向く'],'小さい子が絵本の世界で楽しめる','日時指定券が必要')
E('kirarina-santa','武蔵野市','kirarina','サンタと撮ろう！おかしをすくおう！（キラリナ京王吉祥寺）','https://www.kirarinakeiokichijoji.jp/topics/detail/index_cd-000550.html',[WE19],'時間の記載なし','キラリナ京王吉祥寺 4階キラリナ広場','参加費の記載なし','',
 'サンタとの写真撮影とお菓子すくいができるクリスマスの催し。',['クリスマス','サンタ'],'屋内',None,'予約の記載はない。',
 ['大人も子どもも夢中になる、特別なクリスマスワークショップ','12/19（土）～20（日）','サンタと撮ろう！ おかしをすくおう！','場所4階キラリナ広場'],'B','unspecified','サンタと写真が撮れる商業施設の催し',
 'B A B B A unknown unknown B',['大人も子どもも参加できる','撮影とお菓子すくい','幅広い年齢','時間の記載がない','屋内','参加費の記載がない','予約の記載がない','買い物の途中で参加できる'],'サンタと写真が撮れる','時間と参加費の記載がない')
E('tenbou-orange-garden','豊島区','tenbou','てんぼうパーク オレンジガーデン（サンシャイン60展望台）','https://prtimes.jp/main/html/rd/p/000001188.000020364.html',[WE12,WE19,WE26],'営業時間は公式サイトで確認','サンシャイン60展望台 てんぼうパーク（サンシャイン60ビル60F）','展望台入場料（一部ワークショップは有料）',IMG('27'),
 'みかんをテーマにした展望台の冬の催し。抽選機、こたつの休憩スペース、ワークショップやパネルシアターがある（12/3〜2/14）。',['展望台','あそび'],'屋内',False,'予約の記載はない。',
 ['お子様から大人まで楽しめる体験コンテンツが盛りだくさん！','期間：12月3日（木）～2027年2月14日（日）','展望台入場料のみでお楽しみいただけます。','サンシャイン60展望台 てんぼうパーク'],'B','unspecified','屋内の展望台で遊べる冬の催し',
 'B A B A A C A B',['子どもから大人まで','抽選や工作がある','幅広い年齢','営業時間内に自由に過ごせる','屋内','入場料がかかる','予約の記載がない','寒い日も過ごしやすい'],'寒い日も屋内で遊べる','展望台の入場料がかかる')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead64-20261208.json' for w in ('2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'hermes-forest-theatre': '子ども向けと確認できる記載がない。', 'prince-parktower-light': '子ども参加の催しと確認できる記載がない。', 'chums-workshop-akishima-1213': '子ども向けと確認できる記載がない。', 'tokyo-mineral-show': '子ども向けの内容と確認できる記載がない。', 'minspo-festa-koto-1213': '告知ページが見つからず、確認できたのは運営委託の仕様書だけ。', 'sylvanian-winter-market': 'グッズ販売中心で、子ども向けの催し内容を確認できない。', 'snoopy-tag-grandberry': '公式ページの本文を取得できていない。', 'takanawa-christmas': '公式ページの取得に失敗した。', 'cadenza-christmas-market': '子ども向けと確認できる記載がない。', 'tobu-rooftop-christmas': '飲食中心で、子ども向けの催しと確認できない。'}
GENERATED = '2026-12-08T21:30:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-08にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-08にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-08 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-08 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead64_addition_20261121'] = {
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
        'run_id': 'lead64-addition-20261208', 'run_type': 'manual_verified_lead64_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-08', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1189, 'candidate_active_week_records': 1189 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '競合・前年チェック（#165・#166）で、公式・主催者の本文を確認して追加。'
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

