#!/usr/bin/env python3
"""Daily-update additions (round 171-177, 2026-12-08).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'ab8eb18680b89bf35e07b76fcddab9fbed8e95d9'   # data-production after lead64 (1219 active week records)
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
        _add(slug=slug,ward=ward,page=f'l65_{page}.html',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
WE12=W12('2026-12-12','2026-12-13'); WE19=W19('2026-12-19','2026-12-20'); WE26=W26('2026-12-26','2026-12-27')
G='https://www.galaxcity.jp/future-creation-hall/event/'
GI='https://www.galaxcity.jp/future-creation-hall/assets_c/'
GV='ギャラクシティ こども未来創造館（足立区）'
E('fuchu-playpark','府中市','fuchu','府中公園プレーパーク','https://www.city.fuchu.tokyo.jp/shisetu/kankyo/koen/kouen_katsudou/fuchuplaypark.html',[W12('2026-12-12')],'13:00〜16:00（雨天中止）','府中公園内（府中市府中町2丁目26）','無料','https://www.city.fuchu.tokyo.jp/shisetu/kankyo/koen/kouen_katsudou/fuchuplaypark.images/R081212playpark.jpg',
 '禁止事項をできるだけ少なくし、子どもが思い切り遊べる野外の遊び場。府中市の公園の指定管理者が開く。',['公園','外遊び'],'屋外',False,'事前申込は不要。定員はない。',
 ['子どもが思い切り遊べるよう、禁止事項をできるだけ少なくし','令和8年12月12日土曜日13時00分から16時00分','定員はありません。参加費は無料です。','事前申込不要です。当日会場へお越しください。'],'A','child_program','子どもが外で自由に遊べる無料のプレーパーク',
 'A A A A B A A A',['子どもが遊ぶための催し','自分で遊びを選んで体を動かす','子ども向けの遊び場','時間内に自由に参加','汚れてもよい服装が必要','参加費は無料','事前申込は不要','親子で外遊びができる'],'無料で予約なしの外遊び','雨天は中止')
E('tama-geminids','多摩市','tama','流星群のメカニズムを知ろう！＆ふたご座流星群を観よう！（多摩市）','https://www.city.tama.lg.jp/kenkofukushi/1008238/toshokan/event/1021501.html',[W12('2026-12-13')],'18:00〜21:00（第1部18:00〜19:20、第2部20:00〜21:00）','多摩市立中央図書館2階 活動室1、多摩中央公園 大芝生広場','無料','',
 '天文学者のトークで流れ星のしくみを学び、公園の芝生でふたご座流星群を観察する催し。どちらかだけの参加もできる。',['星空','自然'],'屋内・屋外',False,'申込は不要。各部50名。',
 ['流星群のしくみを学び、ふたご座流星群の観察を楽しみましょう。','2026年12月13日（日曜日）','小学生以下は、保護者同伴','多摩中央公園大芝生広場'],'B','unspecified','学んでから観察できる無料の星空の催し',
 'B A B A C A A B',['どなたでも参加できる','観察を自分で楽しむ','小学生以下は保護者同伴','片方の部だけでもよい','夜の屋外で防寒が必要','費用はかからない','申込は不要','親子で流星観察ができる'],'無料で申込なしの流星観察','夜の開催で防寒が必要')
E('ario-kitasuna-capsule-ornament','江東区','kitaorn','クリスマスカプセルオーナメントをつくろう！（アリオ北砂）','https://kitasuna.ario.jp/event/1400007625',[W19('2026-12-19')],'10:30／11:30／13:00／14:00／15:00／16:00の各回','アリオ北砂 1F リーフコート','当日の専門店街のお買い上げレシート1,500円（税込・合算可）以上の提示が条件','https://kitasuna.ario.jp/app/14/img/event/1400007625/img_3sh9pgxkl6qsc.jpg',
 '松ぼっくりや赤い実をカプセルに詰め、模様を描いてオーナメントを作るワークショップ。',['クリスマス','工作'],'屋内',False,'予約は不要。10時から全回の整理券を先着で配る（各回16名、計96名）。',
 ['クリスマスカプセルオーナメントを作ろう！','お買い上げレシート1,500円(税込・合算可)以上のご提示で','参加整理券：10時より実施場所にて全ての回の参加整理券を先着順にて配布いたします。'],'B','unspecified','買い物と合わせて参加できるクリスマス工作',
 'B A B B A C A B',['年齢の指定はない','自分で材料を詰めて描く','幅広い年齢が取り組める','回ごとの入れ替え','屋内','買い物のレシートが必要','当日の整理券','持ち帰れる作品ができる'],'自分で作って持ち帰れる','レシート条件と整理券の先着がある')
E('ario-kitasuna-kuromi-stage','江東区','kuromi','クロミ クリスマスミニステージ（アリオ北砂）','https://kitasuna.ario.jp/event/1400007609',[W19('2026-12-20')],'11:00〜／13:00〜／15:00〜','アリオ北砂 1F リーフコート','参加無料','https://kitasuna.ario.jp/app/14/img/event/1400007609/img_3sgskzrbsqec8.jpg',
 'クロミのミニステージとハイタッチ会。優先観覧エリアは先着160名（撮影会はない）。',['キャラクター','ステージ'],'屋内',False,'予約は不要。優先観覧エリアは先着。',
 ['【12/20(日)】クロミクリスマスミニステージ','ミニステージ＆ハイタッチ会を予定しております。','優先観覧エリアは、先着160名様'],'B','unspecified','無料で見られるキャラクターのステージ',
 'B B B B B A A B',['年齢の指定はない','ハイタッチ会がある','幅広い年齢が楽しめる','回ごとに完全入れ替え','先着のため並ぶ場合がある','参加は無料','予約は不要','キャラクター好きの子と楽しめる'],'無料でキャラクターに会える','優先エリアは先着で、撮影会はない')
E('ario-kasai-smile-train','江戸川区','smile','スマイルトレイン アリオ葛西号がやってくる！','https://kasai.ario.jp/event/1600006133',[WE12],'11:00〜17:00（最終乗車16:55）','アリオ葛西 3階 イベントスペース','子ども500円、保護者（18歳以上）300円（税込）。1歳未満は無料','https://kasai.ario.jp/app/16/img/event/1600006133/img_3s7av28cpless.jpg',
 '商業施設の中を走る乗り物に親子で乗れる催し。未就学児は保護者の同乗が必要。',['乗り物','あそび'],'屋内',False,'予約の記載はない。',
 ['スマイルトレインアリオ葛西号がやってくる！','●お子様1名様500円(税込)','未就学のお子様は保護者様の同乗が必要です。'],'A','child_program','小さい子が乗って楽しめる乗り物',
 'A B A A A B A B',['子どもが乗るための催し','乗車を体験する','未就学児も保護者と乗れる','時間内の好きなときに乗れる','屋内','乗車料金がかかる','予約の記載がない','買い物の途中で楽しめる'],'小さい子も乗れる','乗車は有料')
E('yomiuriland-aipri-gumi-show','稲城市','aipri','おねがいアイプリ ショー（よみうりランド・12/27）','https://www.yomiuriland.com/show/aiprigumi/',[W26('2026-12-27')],'11:00〜／14:00〜（各30分程度）','よみうりランド 太陽の広場','観覧無料（別途、よみうりランドの入園料が必要）','https://www.yomiuriland.com/wp/assets/data/aiprigumi.jpg',
 'アイプリのキャラクターショー。終了後は整理券制の無料の握手会がある。小学生以下向けのキッズエリアあり。',['キャラクター','ショー'],'屋外',False,'観覧の予約は不要。握手会は当日の整理券制。',
 ['おねがいアイプリショー','別途、入園料がかかります。','お一人で観覧できる小学生以下のお子さまが対象となります。'],'A','child_program','子ども向けのキッズエリアがあるキャラクターショー',
 'A B A B B C A B',['子ども向けキャラクターのショー','握手会に参加できる','小学生以下のキッズエリアがある','決まった回を見る','屋外で天候の影響がある','入園料がかかる','予約は不要','遊園地と合わせて楽しめる'],'子どもが前方で見られる','入園料がかかり、天候で中止がある')
E('galaxcity-railway-quiz','足立区','tetsudo','鉄道クイズラリー（ギャラクシティ）',G+'20261213-009256.html',[WE12],'9:00〜18:00',GV,'無料',GI+'2023/10/58eb985b4753812adabc5a83738791ac67f1dd1b-thumb-750x423-11297.png',
 '館内でクイズを解きながら鉄道を知るラリー。全問正解でプレゼント（高校生以下）。',['鉄道','クイズ'],'屋内',False,'申込は不要。当日直接会場へ。',
 ['楽しくクイズを解きながら鉄道について知ってみよう！','2026年11月7日（土）～12月13日（日）','全問正解者のプレゼントは高校生以下の方に限ります。','どなたでも（未就学児は保護者同伴）'],'A','child_program','鉄道好きの子が館内を回れる無料のクイズ',
 'A A A A A A A A',['高校生以下に景品がある','自分で解いて回る','未就学児は保護者と一緒','好きな時間に回れる','屋内','無料','申込は不要','雨でも親子で楽しめる'],'無料で申込なし','景品は高校生以下の全問正解者')
E('galaxcity-xmas-quiz','足立区','xquiz','クリスマスクイズラリー（ギャラクシティ）',G+'20261225-009405.html',[WE19],'9:00〜17:30',GV,'無料',GI+'2026/12/6a531871d554ff205697930c914249e75c62f2e3-thumb-976x550-18288.jpg',
 '館内に隠されたクリスマスのクイズに挑戦してキーワードを集める期間限定のラリー（12/15〜25）。',['クリスマス','クイズ'],'屋内',False,'申込は不要。当日直接会場へ。',
 ['館内に隠されたクリスマスのクイズに挑戦してキーワードを集めよう！','2026年12月15日（火）～25日（金）','どなたでも（未就学児は保護者同伴）'],'B','unspecified','クリスマスの館内クイズラリー',
 'B A B A A A A A',['どなたでも参加できる','クイズを解いて回る','未就学児は保護者同伴','自分のペースで回れる','屋内','無料','申込は不要','季節の行事を親子で楽しめる'],'無料で自由な時間に回れる','期間は12/25まで')
E('galaxcity-oekaki-time','足立区','oekaki','おえかきタイム（ギャラクシティ）',G+'20261231-009276.html',[WE12,WE19,WE26],'9:30〜17:00の30分ごとの回（12/12・19は午後の回のみ）',GV+' ホワイトあとりえ','無料',GI+'2026/10/oekakitime-thumb-976x550-18078.jpg',
 '水性ペンで床や壁に自由におえかきができる（2歳〜中学生、各回20名）。',['お絵かき','あそび'],'屋内',False,'申込は不要。当日直接会場へ。',
 ['水性ペンで床やかべに自由におえかきができます。','12月12日（土）、19日（土）、22日（火）は⑤～⑧回のみ実施','2歳～中学生定員各20名料金無料'],'A','child_program','2歳から床や壁に描ける無料のおえかき',
 'A A A B A A A A',['2歳から中学生が対象','自由に描ける','対象年齢が広い','30分の回ごと','屋内','無料','申込は不要','小さい子ものびのび遊べる'],'無料で床や壁に描ける','各回20名で、時間は30分')
E('galaxcity-holiday-craft','足立区','kousaku','ギャラクシティの工作教室【休日】（12月）',G+'20261231-009397.html',[WE12,WE19,WE26],'10:00〜12:00／13:30〜16:00（受付は各回終了15分前まで）',GV,'無料',GI+'2023/04/94a4043a58b9f642d6b401b98345483f7ebb91cc-thumb-1024x732-9803.jpg',
 '紙コップや割り箸など身近な材料で、季節や行事にちなんだ工作をする（1人1作品）。部屋は日によって変わる。',['工作','体験'],'屋内',False,'申込は不要。当日直接会場へ。混雑時は受付終了が早まる。',
 ['紙コップや割り箸など身近な材料をつかって季節や行事にちなんだ工作を楽しもう！','12日（土）・13日（日）・19日（土）・20日（日）・26日（土）～31日（木）','どなたでも（未就学児は保護者同伴）'],'B','unspecified','予約なしでできる季節の工作',
 'B A B A A A A A',['どなたでも参加できる','自分で作る','未就学児は保護者同伴','時間内に随時入れ替え','屋内','無料','申込は不要','作品を持ち帰れる'],'無料で予約なしの工作','混雑時は受付が早く終わることがある')
E('galaxcity-keion-winter-live','足立区','keion','Gがくえん けいおん部 Winter Live（ギャラクシティ）',G+'20261213-009376.html',[W12('2026-12-13')],'18:10〜19:00（開場18:00）',GV+' 地下2階 音楽室2','無料',GI+'2026/11/IMG_2166-thumb-750x564-18253.jpg',
 'ギャラクシティの中高生の部活動によるバンドライブ（定員22名）。',['音楽','ライブ'],'屋内',False,'申込は不要。当日直接会場へ。',
 ['中高生の部活動「Gがくえんけいおん部」によるバンドライブを開催します！','2026年12月13日（日）18：10～19：00','どなたでも（小学生以下は保護者同伴）'],'B','unspecified','中高生のバンド演奏を無料で聴ける',
 'B C B C C A A B',['どなたでも観覧できる','聴いて楽しむ催し','小学生以下は保護者同伴','開演時間が決まっている','夜の開催','無料','申込は不要','生の演奏にふれられる'],'無料で生演奏を聴ける','夜の開催で定員22名')
E('galaxcity-inclusive-play','足立区','minna','障がいのある子もない子もみんなであそぼう（ギャラクシティ）',G+'20261227-009356.html',[W26('2026-12-27')],'10:45〜11:15／12:15〜12:45',GV+' わーくしょっぷスタジオ','無料',GI+'2026/11/a61cddff47dbc75238a72aabd451dc5285d0e89f-thumb-500x282-18228.jpg',
 '障がいのある子もない子も、室内の遊具で一緒に遊ぶ場（未就学児と保護者、各20組）。',['あそび','乳幼児'],'屋内',False,'申込は不要。当日直接会場へ。',
 ['室内に設置された遊具で一緒に楽しいひと時を過ごしませんか。','2026年12月27日（日）①10：45～11：15','未就学のお子さまとその保護者定員各20組'],'A','child_program','未就学児が室内遊具で遊べる無料の場',
 'A A A B A A A A',['未就学児のための催し','遊具で体を動かす','未就学児と保護者向け','30分の回ごと','屋内','無料','申込は不要','周りを気にせず親子で遊べる'],'未就学児が安心して遊べる','各回30分で、混雑時は待つことがある')
E('galaxcity-sound-space-memory','足立区','natsu','あの夏の音、宇宙の記憶（ギャラクシティ）',G+'20261226-009319.html',[W26('2026-12-26')],'13:05〜13:55（開場12:50）',GV+' まるちたいけんドーム','無料',GI+'2026/11/anonatsu_HPposter_GALAXITY_FINAL-thumb-1536xauto-18218.jpg',
 '映像や星空の投影をせず、暗闇の中で立体的な音と物語を楽しむ音声作品（小学生以上、100名）。',['音','プラネタリウム'],'屋内',True,'事前申込制（先着順）。定員に達し次第終了。',
 ['暗闇の中で立体的な音と物語を楽しんでいただく音声作品です。','2026年12月26日（土）13：05～13：55','小学生以上定員100名','事前申込制（先着順）'],'B','unspecified','暗闇で音の物語を体験する無料の催し',
 'B C B C B A C B',['小学生以上が対象','聴いて楽しむ催し','小学生から','開演後は入れない','暗闇が苦手な子は注意','無料','先着の事前申込','見え方にかかわらず一緒に楽しめる'],'無料でめずらしい音の体験','事前申込が必要で、映像はない')
E('tobu-museum-kids-concert','墨田区','tobu','みんな集まれ！キッズコンサート（東武博物館）','https://www.tobu.co.jp/museum/information/2026/20261201.html',[W26('2026-12-27')],'11:05〜／12:30〜／13:45〜（各回約20分）','東武博物館 デハ1形5号電車前（墨田区東向島4-28-16）','参加費は無料（入館が必要。入館料はこのページに記載なし）','https://www.tobu.co.jp/museum/information/2026/images/20261201_main.jpg',
 '保存電車の前で、歌って踊れる子ども向けの演奏会を聴ける冬休みイベント。',['音楽','鉄道'],'屋内',False,'予約の記載はない。',
 ['みんな集まれ！キッズコンサート','愉快な奏者たちが楽しい音楽を演奏します','歌って、踊って、賑やかに今年を締めくくろう！'],'A','child_program','電車の前で歌って踊れる子ども向けコンサート',
 'A B A A A C A A',['子ども向けの演奏会','歌って踊れる','小さい子も楽しめる内容','約20分で3回','屋内','入館が必要','予約の記載がない','電車の見学と合わせて楽しめる'],'短い回で小さい子も見やすい','博物館への入館が必要')
E('shinagawa-shotengai-nazo','品川区','nazo','リアル謎解きゲーム in しながわ「探偵しなにゃん ザ・ファーストミッション」','https://shinagawa-kanko.or.jp/event/nazonyan2026/',[WE12,WE19,WE26],'参加推奨時間帯10:00〜21:00','中延商店街・戸越銀座商店街・武蔵小山商店街パルム','無料','https://shinagawa-kanko.or.jp/wp-content/uploads/2026/09/KV_FIX-e1793059568149.png',
 '3つの商店街を歩きながら冊子の謎を解く周遊ゲーム（11/14〜1/17）。クリアすると賞品の抽選に参加できる（景品は抽選）。',['謎解き','商店街'],'屋外',False,'予約の記載はない。冊子は配布場所で受け取る（数に限りあり）。',
 ['商店街に潜む新たな謎を解き明かしていきます。','誰でも商店街散策をしながら楽しめるイベント','2026年11月14日（土）～2027年1月17日（日）','配布冊子は数に限りがあるため'],'B','unspecified','商店街を歩いて解く無料の謎解き',
 'B A B A B A A A',['誰でも参加できる','自分で謎を解く','幅広い年齢','好きな日に回れる','3商店街を歩く','無料','予約の記載がない','親子で散歩しながら楽しめる'],'無料で期間中いつでも回れる','冊子がなくなる場合があり、歩く距離がある')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead65-20261208.json' for w in ('2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'ukima-park-stargazing-1212': '公式の告知がXだけで、公式ページの本文を確認できない。', 'musashino-chuo-universal-sports-1219': '公式ページが画像だけで、本文を確認できない。', 'toshima-change-raptures-1227': '豊島区在住・在学・在勤の人だけが対象。', 'kokubunji-choibora-flower-1212': '子ども向けと確認できる記載がない。', 'tobu-museum-goods-1226': '物販が中心で、子ども向けの催しと確認できない。', 'galaxcity-shippo-1213': '受付終了。', 'galaxcity-fragrance-1213': '受付終了。', 'galaxcity-panettone-1220': '受付終了。', 'galaxcity-meiga-1227': '受付終了。', 'takata-online-math-1226': 'オンラインだけの開催で、会場がない。'}
GENERATED = '2026-12-08T10:32:00+09:00'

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
        run['lead65_addition_20261121'] = {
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
        'run_id': 'lead65-addition-20261208', 'run_type': 'manual_verified_lead65_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-08', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1219, 'candidate_active_week_records': 1219 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第171〜177回）で、公式・主催者の本文を確認して追加。'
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

