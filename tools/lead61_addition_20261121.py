#!/usr/bin/env python3
"""Daily-update additions (round 156-159, 2026-12-05).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'f93c278c4e2acd61f9bfdd7ce987b91e54dafaa8'   # data-production after lead60 (1147 active week records)
CHECKED = '2026-12-05'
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
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l61_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit)
W05=lambda a,b=None:D('05',a,b)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
YL='有料（観覧無料。別途よみうりランドの入園料が必要）'
def show(slug,page,url,name,occs,img,date_q,desc,perk):
    E(slug,'稲城市',page,name,url,occs,'11:00〜／14:00〜（本編は30分程度）','よみうりランド 太陽の広場',YL,img,desc,['ショー','遊園地'],'屋外',False,'観覧の予約の記載はない。自由席。',
      [date_q,'観覧無料　※別途、入園料がかかります。','天候、高気温により、ショーの内容を変更・中止する場合がございます。'],'A','child_program',perk,
      'A B A B C C A A',['子ども向けのキャラクターショー','観覧が中心','未就学児から楽しみやすい','30分程度の回を選べる','屋外で席の確保が必要','入園料が別途かかる','観覧の予約が不要','好きなキャラクターに会える'],perk,'入園料が別にかかり、天候で中止がある')
B='https://www.yomiuriland.com'
show('yl-precure-show','precure.html',B+'/show/tanpre2/','名探偵プリキュア！ ショー（よみうりランド）',[W12('2026-12-12'),W26('2026-12-26')],B+'/wp/assets/data/2tanpre1024-768.jpg','12/12(土)、12/26(土)','よみうりランド太陽の広場のプリキュアショー。有料のサイン会もある。','プリキュアのショーを小学生以下向けの席から見られる')
show('yl-anpanman-show','anpan.html',B+'/show/anpan-2/','それいけ！アンパンマン ショー（よみうりランド）',[W12('2026-12-13')],B+'/wp/assets/data/1024-768anpanman2025.jpg','12/13(日)、12/30(水)','アンパンマンショー。ショーの後に無料の握手会がある。','ショーの後に無料の握手会がある')
show('yl-rider-myth-show','myth.html',B+'/show/1219myth/','仮面ライダーマイス スペシャルショー（よみうりランド）',[W19('2026-12-19')],B+'/wp/assets/data/mythdcdx1024-768.jpg','仮面ライダーマイス','仮面ライダーのスペシャルショー。ショー後に有料のサイン会がある。','仮面ライダーのショーを間近の広場で見られる')
show('yl-ultraman-teo-show-1220','teo.html',B+'/show/teotiga/','ウルトラマンテオ ショー（よみうりランド・12/20）',[W19('2026-12-20')],B+'/wp/assets/data/1024-768ultra1220.jpg','ショー終了後、無料のハイタッチ会がございます。','ウルトラマンテオとティガのショー。ショー後に無料のハイタッチ会がある。','ショーの後に無料のハイタッチ会がある')
A='https://ariake.shopping-sumitomo-rd.com'
E('ariake-bouquet-ws','江東区','bouquet.html','クリスマス＆お正月ワークショップ「ブーケデザイン」（有明ガーデン）',A+'/event/5249/',[W12('2026-12-12','2026-12-13'),W19('2026-12-19','2026-12-20')],'10:00〜18:00（土日）','有明ガーデン モール2F カルディコーヒーファーム前柱周り','有料（1,650円〜3,300円・税込）',A+'/wp-content/uploads/2026/10/メイン画像最終.jpg',
 'フェルトリースやボトルツリー、お正月飾りを作る花のワークショップ。',['ワークショップ','クリスマス'],'屋内',False,'予約の記載はない。',
 ['子供から大人まで、家族や友人で楽しめる季節のひとときをお楽しみください。','12/12・13はクリスマスグッズ、12/19・20はお正月飾りも作るお花のワークショップを開催','モール2F カルディコーヒーファーム前柱周り'],'B','unspecified','子どもから大人まで季節の飾りを手作りできる',
 'B A B A A C B B',['子どもから大人まで対象','自分で作る','作品で難易度が選べる','10〜25分程度で参加できる','屋内の商業施設','1作品1,650円からの有料','予約の記載がない','作品を持ち帰れる'],'短い時間で飾りを作って持ち帰れる','作品ごとに料金がかかる')
E('ariake-joycandle-ws','江東区','joycandle.html','キャンドルワークショップ「ジョイキャンドル」（有明ガーデン）',A+'/event/5325/',[W19('2026-12-19','2026-12-20'),W26('2026-12-26','2026-12-27')],'10:00〜18:00（17:00最終受付）','有明ガーデン モール4F キッズ有明ガーデン横 特設スペース','有料（基本料金1,430円〜）',A+'/wp-content/uploads/2026/10/261028_有明ガーデン様_JC_XM_HP01Main_01-2.jpg',
 '色砂とガラス細工でキャンドルを作る。対象は3歳以上。作成は20分程で、受け取りまで別に約40分。',['ワークショップ','クリスマス'],'屋内',False,'事前予約は行っていない。在庫がなくなり次第終了。',
 ['対象年齢：3歳以上','基本料金：1,430円～','※事前予約は行っておりません。','12/19,20,26,27はモール4F キッズ有明ガーデン横 特設スペース'],'B','unspecified','3歳から自分だけのキャンドルを作れる',
 'B A B B B C A B',['3歳以上が対象','自分で作る','幼児から参加しやすい','受付時間内に参加できる','受け取りまで待ち時間がある','有料','予約が不要','作品を持ち帰れる'],'予約なしで3歳から作れる','受け取りまで約40分待ち、在庫切れで終了する')
K='https://kasai.ario.jp'
E('ario-kasai-xmas-market','江戸川区','kasaimarket.html','アリオ葛西クリスマスマーケット2026',K+'/event/1600006277',[W19('2026-12-19','2026-12-20')],'10:00〜17:00','アリオ葛西 1階正面入口ウエストコートほか','参加費の記載なし（ワークショップ・飲食の料金は会場で確認）',K+'/app/16/img/event/1600006277/img_3sgbwc3jqgo44.jpg',
 '地域の団体によるダンスや音楽のステージ、ワークショップ、キッチンカーが出るクリスマスマーケット。',['クリスマス','まつり・イベント'],'屋内・屋外',False,'予約の記載はない。',
 ['お子さまも大人も、人気のワークショップでクリスマスの思い出づくりを！','12月19日（土）・20日（日）　10:00～17:00','ダンスと音楽、ものづくりにグルメまで。'],'B','unspecified','子どもの出演するステージとワークショップを楽しめる',
 'B A B A B unknown B A',['子どもも大人も対象','ワークショップがある','幅広い年齢で楽しめる','時間内に自由','混雑がありうる','参加費の記載がない','予約の記載がない','ステージと工作を一度に楽しめる'],'ステージ鑑賞と工作を同じ会場で楽しめる','内容ごとの料金が本文で分からない')
E('ario-kasai-candle-ws','江戸川区','kasaicandle.html','リサイクルガラスを使ったクリスマスキャンドル作り（アリオ葛西）',K+'/event/1600006190',[W05('2026-12-06')],'10:00〜16:00（最終受付15:30）','アリオ葛西 1階 正面入口ウエストコート','対象の専門店の当日レシート1,000円以上（2名は2,000円以上）と公式LINEの提示で参加',K+'/app/16/img/event/1600006190/img_3sbcekjig46cg.png',
 '3歳〜小学生の子どもと保護者向けのキャンドル作り。先着100名。',['ワークショップ','クリスマス'],'屋内',False,'先着100名。予定数に達し次第終了。',
 ['※3歳～小学生のお子様と保護者でご参加ください。','【定員】先着１００名様','学びのSDGsリサイクルガラスを使ったクリスマスキャンドル作り'],'A','child_program','3歳から小学生が親子でキャンドルを作れる',
 'A A A B B B B A',['3歳〜小学生向け','自分で作る','対象年齢が明確','受付時間内に参加','混雑時は待つ','買い物レシートが必要','先着で終了がある','親子で季節の工作ができる'],'親子向けの工作に当日参加できる','レシート条件があり先着で終了する')
E('ario-kasai-laq','江戸川区','laq.html','LaQ®であそぼう！（アリオ葛西）',K+'/event/1600006181',[W12('2026-12-12','2026-12-13')],'12/12 10:30〜18:00、12/13 10:00〜17:00（受付終了16:30）','アリオ葛西 1階正面入口ウエストコート','参加無料',
 'https://kasai.ario.jp/app/16/img/event/1600006181/1212-13LaQ-100.jpg',
 'ブロックのLaQで小さな作品を作る体験。完成品は子どもにプレゼント（なくなり次第終了）。保護者同伴。',['体験','あそび'],'屋内',False,'予約の記載はない。',
 ['完成した作品はプレゼント！(お子様のみ/なくなり次第終了)','はじめてでもカンタン！LaQで手のひらサイズの作品を作ってみよう。','※保護者同伴でご参加ください。'],'A','child_program','無料でブロックの作品を作って持ち帰れる',
 'A A B A B A A A',['子ども向けの体験','自分で組み立てる','初めてでも参加しやすい','時間内に自由に参加','混雑がありうる','参加無料','予約の記載がない','作品を持ち帰れる'],'無料で初めてでも作れる','プレゼントはなくなり次第終了')
N='https://nishiarai.ario.jp'
E('ario-nishiarai-felt-wreath','足立区','felt.html','えらんで♪飾って♪ フェルトクリスマスリースを作ろう！（アリオ西新井）',N+'/event/1500006941',[W19('2026-12-19')],'10:30・11:30・13:00・14:00・15:00・16:00の回','アリオ西新井 2階 吹き抜け横特設会場','専門店の当日レシート1,000円以上（2人は2,000円以上）の提示で参加',N+'/app/15/img/event/1500006941/img_3sblbijxfiyoo.png',
 '小学生までの子ども向けのリース飾り。先着80名で、当日10時から整理券を配る。',['ワークショップ','クリスマス'],'屋内',False,'先着80名。当日10時から整理券を配布。',
 ['親子で一緒に作って飾って、クリスマスを楽しもう！','※小学生までのお子様','当日は10時より会場にて、全ての回の整理券を配布します。','先着80名様(各回13～14名様)'],'A','child_program','親子でクリスマスリースを飾り付けできる',
 'A A A B C B B A',['小学生までが対象','自分で飾る','対象が明確','回を選んで参加','整理券を取る必要がある','買い物レシートが必要','先着で終了がある','親子で季節の工作ができる'],'回を選んで親子で作れる','整理券とレシートが必要')
E('higashifushimi-craft-picnic','西東京市','fushimi.html','東伏見公園 クラフトPICNIC DAY!','https://musashinoparks.com/event/event-7221/',[W05('2026-12-05')],'10:30〜15:00（雨天は12/6に順延、キッチンカーなし）','東伏見公園 あずまや前','無料','https://musashinoparks.com/wp/wp-content/uploads/2026/11/チラシ_クラフトピクニック-.jpg',
 '自然の素材を使ったクラフトを楽しむ公園の催し。キッチンカーも出る。',['公園','ワークショップ'],'屋外',False,'当日会場で受付。',
 ['ピクニック気分でクラフトを楽しもう！','自然の素材を活用したクラフトを用意しました！','当日会場で受付'],'B','unspecified','無料の自然素材クラフトに当日参加できる',
 'B A B A B A A A',['どなたでも参加できる','自分で作る','幅広い年齢で参加','時間内に自由','屋外で天候に左右される','無料','当日受付','公園遊びと工作を楽しめる'],'無料で当日参加できる','屋外で雨天は順延')
E('kokubunji-challenge-caravan','国分寺市','caravan.html','チャレンジキャラバン2026（武蔵国分寺公園）','https://musashinoparks.com/event/event-7137/',[W05('2026-12-06')],'10:00〜15:00（雨天中止）','武蔵国分寺公園 円形広場','無料','',
 '年齢別の記録に挑戦するスポーツや、ボッチャ・モルックなどを体験できる。親子の忍者あそびのみ事前予約。',['スポーツ','公園'],'屋外',False,'当日受付。親子de忍者あそびは先着の事前予約。',
 ['子ども～大人まで多世代で楽しめるイベントです！！','当日、気軽にふらっと参加ができて体を動かせる！','「忍者あそび」のみ事前にご予約が必要です','年齢別の最高回数や最速タイムを目指して挑戦してみよう！'],'A','child_program','親子でいろいろな運動を無料で体験できる',
 'A A A A B A B A',['子どもから参加するスポーツ体験','体を動かす','年齢別の種目がある','時間内に自由','屋外で雨天中止','無料','一部は事前予約','親子で長く遊べる'],'無料で多くの運動を試せる','忍者あそびは予約が必要で雨天中止')
M='https://musashino-kanko.com'
E('musashino-illumination','武蔵野市','musaillum.html','武蔵野イルミネーション2026（吉祥寺・三鷹北口・武蔵境）',M+'/musashino-event/musashino-illumination2026/',[W05('2026-12-05','2026-12-06'),W12('2026-12-12','2026-12-13'),W19('2026-12-19','2026-12-20'),W26('2026-12-26','2026-12-27')],'夕方から点灯（吉祥寺は16:00〜25:00。12/25まで）','吉祥寺駅北口・三鷹駅北口・武蔵境駅周辺','参加費の記載なし',M+'/wp/wp-content/uploads/2026/10/cc4d31291f8b5feca114d266423114f6.jpg',
 '駅前のイルミネーション。吉祥寺は12/25まで、三鷹北口は2027/1/31まで、武蔵境は1/24まで。',['イルミネーション','季節の催し'],'屋外',False,'予約の記載はない。',
 ['吉祥寺エリア・三鷹北口エリア・武蔵境エリアの3か所で、今年もイルミネーションが行われます！','令和8年11月19日（木曜日）～令和9年1月31日（日曜日）','令和8年11月3日（火曜日・祝日）～令和8年12月25日（金曜日）'],'B','unspecified','駅前の光を買い物の帰りに親子で見られる',
 'C C B A B unknown A B',['子ども向けの記載はない','鑑賞が中心','幅広い年齢で見られる','自由に歩ける','夜の屋外','参加費の記載がない','予約の記載がない','季節の思い出になる'],'3つの駅周辺で自由に見られる','エリアで点灯期間が違い、吉祥寺は12/25まで')
H='https://shinagawa-kanko.or.jp'
E('shinagawa-intercity-illumination','港区','intercity.html','品川インターシティ イルミネーション',H+'/event/intercityillm2026/',[W05('2026-12-05','2026-12-06'),W12('2026-12-12','2026-12-13'),W19('2026-12-19','2026-12-20'),W26('2026-12-26','2026-12-27')],'16:30〜22:00頃','品川インターシティ（港区港南2-15-4）','無料',H+'/wp-content/uploads/2026/11/IMG_3820.jpg',
 '品川駅港南口の通路や木々を彩るイルミネーション。写真撮影スポットもある。2027/2/12まで（予定）。',['イルミネーション','季節の催し'],'屋外',False,'予約の記載はない。',
 ['2026年11月9日（月）～2027年2月12日（金）（予定）','エントランスゲートやセントラルガーデンには写真撮影スポットも点在しています。','16:30～22:00頃'],'B','unspecified','駅の近くで無料の光の通路を歩ける',
 'C C B A B A A B',['子ども向けの記載はない','鑑賞が中心','幅広い年齢で見られる','自由に歩ける','夜の屋外','無料','予約の記載がない','季節の思い出になる'],'駅から徒歩5分で無料で見られる','夜の屋外の鑑賞が中心')
E('musashikoyama-bousai','品川区','bousai.html','みんなの防災展 by THE MALL（武蔵小山）',H+'/event/themallbousai/',[W12('2026-12-12')],'11:00〜15:00','THE MALL（品川区小山3-15-1）','入場無料',H+'/wp-content/uploads/2026/12/21fe516e1c7d8b3d433a2517c8f02787.jpg',
 '119番通報、ロープワーク、AED、消防車の展示と防火服の体験など。3つ体験してスタンプを集めるとプレゼント。',['防災','体験'],'屋内・屋外',False,'予約不要。',
 ['大人も、子どもも、楽しく学べる！体験型防災イベント。（入場無料、予約不要）','7つの防災体験から3つにチャレンジ！'],'B','unspecified','消防車や防火服の体験を予約なしで楽しめる',
 'B A B A B A A A',['子どもも大人も対象','体験型','幅広い年齢で参加','時間内に自由','混雑がありうる','入場無料','予約不要','楽しみながら防災を学べる'],'無料・予約不要で防災を体験できる','混雑すると体験を待つことがある')
E('kamikitazawa-candle-ws','世田谷区','kamikita.html','上北沢児童館わくわく工作「オリジナルキャンドルをつくろう」（12/19）','https://www.city.setagaya.lg.jp/03083/37178.html',[W19('2026-12-19')],'10:30〜12:30／14:00〜16:00','上北沢児童館とんとんルーム','無料','',
 '小学1年生〜中高生世代向けのキャンドル工作。各回8名。',['児童館','ワークショップ'],'屋内',True,'事前申込。区の案内では12日(土)まで。定員になり次第締切。',
 ['自分だけのオリジナルキャンドルを作ろう！','小学1年生～中高生世代各回8名','定員になり次第、受付を締め切ります。','2026年12月19日（土曜日）'],'A','child_program','小学生以上が無料でキャンドルを作れる',
 'A A B B B A C A',['小学生〜中高生向け','自分で作る','未就学児は対象外','決まった回に参加','申込の手続きが必要','材料費無料','定員制の事前申込','作品を持ち帰れる'],'材料費無料で工作できる','定員8名で、オンラインや電話では申し込めない')
E('tachikawa-recycle-glass','立川市','glass.html','キラキラ光る！リサイクルガラスアート体験（錦学習館）','https://www.city.tachikawa.lg.jp/event/e-kouza/1028638.html',[W12('2026-12-12')],'10:00〜11:30','錦学習館 第2実習室','有料（500円・材料代ほか）','https://www.city.tachikawa.lg.jp/_res/projects/default_project/_page_/001/028/638/gazou.png',
 '廃材ガラスで光る絵を作る親子向けの講座。立川市内在住・在勤・在学の方が優先。追加募集2名。',['ワークショップ','環境'],'屋内',True,'追加募集2名（先着順）。締切は12/10。市内在住・在勤・在学の方優先。',
 ['4歳～小学生と保護者','立川市内在住・在勤・在学の方優先','空きが出たため、2名追加募集します（先着順）。','2026年12月10日（木曜日）'],'A','child_program','4歳から親子でガラスアートを作れる',
 'A A A B C B C B',['4歳〜小学生と保護者向け','自分で作る','対象年齢が明確','90分の講座','募集枠が少ない','500円','先着の事前申込','作品を作れる'],'4歳から親子で参加できる','追加枠は2名で、市内の方が優先')
E('laqua-jumpzone-december','文京区','jump.html','ジャンプゾーン！（東京ドームシティ ラクーア・12月）','https://www.tokyo-dome.co.jp/laqua/event/8456',[W05('2026-12-05','2026-12-06'),W12('2026-12-13'),W19('2026-12-19','2026-12-20'),W26('2026-12-26','2026-12-27')],'11:00〜19:00（雨天中止）','東京ドームシティ ラクーア 1F噴水広場','有料（1,200円・税込）','https://www.tokyo-dome.co.jp/files/event/laqua/jumpzone.jpg',
 'ゴムの力で大きく跳ぶトランポリン遊具。対象は3歳以上、体重12〜55kg。',['あそび','体験'],'屋外',False,'予約の記載はない。',
 ['3歳以上、体重12㎏～55㎏','1,200円（税込）','開催日：5日(土)･6日(日)、13日(日)、19日(土)･20日(日)、26日(土)～31日(木)','最大7mの大ジャンプを体験していただけます！'],'B','unspecified','3歳から大きなジャンプを体験できる',
 'B A B B B C B B',['3歳以上が対象','体を使う','体重の条件がある','短時間の体験','屋外で雨天中止','1回1,200円','予約の記載がない','特別な体験になる'],'3歳から大きく跳べる','体重制限と雨天中止がある')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead61-20261205.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {
    'nogawa-plants-20261206': '子ども向けと確認できる記載がない。',
    'shimoshinmei-gagaku-20261206': '子ども向けと確認できる記載がない。',
    'shinagawa-roblox-20261212': '子ども向けと確認できる記載がない。',
    'wanoshina-marche-20261212': '競馬場イルミネーションの入場料が必要な販売会で、子ども向けの内容が確認できない。',
    'arakawa-ally-festival-20261213': '映画会と対話の催しで、子ども向けと確認できない。',
    'curian-charity-live-20261212': '有料のチャリティー公演で、子ども向けと確認できない。',
    'ario-nishiarai-flower-tree-20261212': '子ども向けと確認できる記載がない。',
    'kichijoji-candle-night': '子ども向けの記載と参加条件が確認できない。',
    'yoyogi-furusato-christmas': '確認できたのは第三者の案内サイトだけで、主催者の公式ページを未確認。',
    'ueno-thai-festival-20261212': '確認できたのは第三者の案内サイトだけで、子ども向けの記載もない。',
    'meguro-heart-art-christmas': '観光協会の個別ページが404で取得できない。',
    'ariake-garden-christmas': '週末の主な内容がレストラン利用者向けか販売で、サンタ撮影は平日のみ。',
}
GENERATED = '2026-12-05T10:32:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-05にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-05にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-05 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-05 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead61_addition_20261121'] = {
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
        'run_id': 'lead61-addition-20261205', 'run_type': 'manual_verified_lead61_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-05', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1147, 'candidate_active_week_records': 1147 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新で、新しい公式ページの本文を確認して追加。'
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

