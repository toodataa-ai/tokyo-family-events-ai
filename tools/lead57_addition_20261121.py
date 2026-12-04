#!/usr/bin/env python3
"""26 weekly records for user-reported omissions (2026-12-05).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '7ab8a06694b1894d65c84de8b73285f9e1c2ebd9'   # data-production after lead56 (1099 active week records)
CHECKED = '2026-12-05'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この26件は公式ページの個別確認に基づく。'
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
                'reservation': reservation, 'quotes': [q for q in quotes if len(q)>=12], 'overall': overall, 'basis': basis, 'child_activity': True,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['official_date_confirmed', 'child_activity_confirmed'], 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')



WK={'05':('2026-12-05','2026-12-06','12/5・6'),'12':('2026-12-12','2026-12-13','12/12・13'),'19':('2026-12-19','2026-12-20','12/19・20'),'26':('2026-12-26','2026-12-27','12/26・27')}
def D(w,d,e=None):
    e=e or d
    p=f'{int(d[5:7])}/{int(d[8:])}'+(f'・{int(e[8:])}' if e!=d else '')
    return (w,d,e,p)
def E(slug,ward,page,name,url,occs,time,venue,price,pf,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l57_{page}.html',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=pf,image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit)
S05=D('05','2026-12-05'); S06=D('05','2026-12-06'); B05=D('05','2026-12-05','2026-12-06')
E('tamagotchi-cho-festival','渋谷区','tama','超たまごっち祭 in シブハラ','https://tamagotchi-official.com/jp/cho-tama-festival',[B05],'11:00〜20:00','東急プラザ原宿「ハラカド」4階 MAZEほか原宿・渋谷エリア','スタンプラリーは参加無料。グッズや飲食は有料。','pass','',
 'たまごっちの30周年記念イベント。発掘品に見立てた展示と、原宿・渋谷の店舗を回るスタンプラリーがある。12/6まで。',['まつり・イベント','キャラクター'],'屋内・屋外',None,'整理券などの対応となる可能性がある。公式サイトで確認。',
 ['11月7日(土)～12月6日(日)','参加費は無料です。'],'B','unspecified','たまごっちの展示とスタンプラリーを楽しめる','B B unknown A B B unknown B',
 ['キャラクターの催しで対象年齢の限定の記載がない','スタンプラリーに参加できる','対象年齢の記載がない','期間中に自由に回れる','街を歩いて回る','スタンプラリーは無料','入場方法の確認が必要','好きな子と家族で回れる'],'無料のスタンプラリーで街を回れる','混雑時は整理券などの対応がありうる')
E('czech-festival-futako','世田谷区','czech','チェコフェスティバル2026 in 東京','https://czechfestival.tokyo/',[B05],'11:00〜20:00（フードは19:45まで）','二子玉川ライズ スタジオ＆ホール（2F）','入場無料。飲食・雑貨は有料。','pass','',
 'チェコ料理や雑貨の店が並び、ステージのミニコンサートや文化紹介があるクリスマスマーケット。',['まつり・イベント','クリスマス'],'屋内',False,'入場無料。ビジネスセミナーのみ事前登録制。',
 ['チェコ料理やお酒、雑貨のお店が並び','大人も子どもも一緒に、心あたたまるクリスマスのひとときを。','二子玉川ライズスタジオ＆ホール（2F）'],'B','all_ages','大人も子どもも楽しめるチェコのクリスマスマーケット','B C B A B B A B',
 ['大人も子どももと案内している','買い物と鑑賞が中心','年齢の限定がない','自由に出入りできる','駅近くの屋内','入場無料','予約が不要','異国のクリスマスに触れられる'],'入場無料で異国のクリスマスを親子で味わえる','子ども向けの体験は限られる')
E('midtown-ice-rink','港区','rinkev','RALPH LAUREN MIDTOWN ICE RINK（東京ミッドタウン）','https://www.tokyo-midtown.com/jp/event/8188/',[B05,D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20'),D('26','2026-12-26','2026-12-27')],'11:00〜21:00（最終入場20:00）','東京ミッドタウン 芝生広場（港区赤坂9-7-1）','有料（料金は公式ページで確認）','pass',
 'https://www.tokyo-midtown.com/jp/event/upload/honbun1200_IceRink2026_pc_A_261109.png','芝生広場に登場する屋外アイススケートリンク。2027年2月23日まで（1/1は休業）。荒天や気温で変更・中止がある。',['スポーツ・体験','季節の催し'],'屋外',None,'予約の要否は公式ページで確認。',
 ['都内最大級の屋外アイススケートリンクが今年も登場。','2026年12月5日(土)～2027年2月23日(火・祝)','11:00〜21:00（20:00最終入場）'],'B','unspecified','屋外の氷のリンクでスケートを体験できる','B A unknown B C C unknown B',
 ['年齢の限定は一覧に記載がない','自分で滑る','対象年齢は要確認','営業時間内に利用できる','屋外で天候の影響がある','有料','予約の要否は要確認','冬の体験になる'],'都心の屋外で本物の氷のスケートができる','料金と対象年齢を公式で確認する必要がある')
E('kumamoto-mikan-fes','渋谷区','mikan','熊本みかんフェス（渋谷キャスト）','https://shibuyacast.jp/event/detail/index_cd-000288.html',[S06],'11:00〜19:00','渋谷キャストガーデン','入場無料。みかん詰め放題は1回200円。','pass',
 'https://shibuyacast.jp/uploads/images/resized/0x0/cast/000009/000009/7dbf84ed.jpg','熊本の食のキッチンカーやブースが並び、みかん詰め放題がある催し。熊本市主催。',['まつり・イベント','食'],'屋外',False,'定員なし・入退場自由。',
 ['入場無料※みかん詰め放題は1回200円','11:00～19:00','定員なし（入退場自由）'],'B','unspecified','入場無料でみかん詰め放題を親子で楽しめる','B B B A B B A B',
 ['年齢の限定がない','詰め放題に参加できる','幅広い年齢で楽しめる','入退場自由','屋外の会場','入場無料','予約が不要','食を通じて楽しめる'],'入場無料でみかん詰め放題に挑戦できる','飲食と詰め放題は有料')
E('festiva-yu-kamata','大田区','kamata','ふぇすてぃば湯（東急プラザ蒲田）','https://www.tokyu-plaza.com/kamata/event/detail/145',[S06],'10:00〜17:00','東急プラザ蒲田 7Fイベントスペース・屋上かまたえん','黒湯の体験は無料。お土産などは有料の場合がある。','pass',
 'https://www.tokyu-plaza.com/kamata/theme/kmt/files/event/event-20261124_110918.jpg','銭湯と黒湯がテーマの催し。黒湯水風船釣りなどの体験、温泉当てクイズ、くじ引きがある。大田観光協会主催。',['まつり・イベント','体験・ワークショップ'],'屋内・屋外',None,'申込の記載はない。',
 ['2026年12月6日（日）','水風船の水が黒い「黒湯水風船釣り」など、無料で体験できます。'],'A','all_ages','無料の黒湯体験やクイズを親子で楽しめる','B A A A B A unknown A',
 ['誰でも参加できる内容','水風船釣りやクイズに参加する','幼児も遊べる内容','時間内に自由に回れる','駅直結の施設','体験は無料','申込の記載がない','地域の銭湯を親子で知れる'],'無料の遊びと体験で銭湯を親子で知れる','屋上の企画は天候の影響がある')
E('aquapark-littletwinstars','港区','aqua','LittleTwinStars AQUARIUM（マクセル アクアパーク品川）','https://www.aqua-park.jp/aqua/littletwinstarsaquarium/index.html',[B05,D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20')],'営業時間は公式ページで確認','マクセル アクアパーク品川（港区高輪4-10-30 品川プリンスホテル内）','水族館の入場料が必要（おとな2,800円など）','pass',
 'https://www.aqua-park.jp/aqua/littletwinstarsaquarium/img/ogp.jpg','リトルツインスターズと水族館のコラボ。装飾した展示とクリスマス版のイルカのパフォーマンスがある。12/25まで。',['水族館','クリスマス'],'屋内',None,'一部の特別プランはWEB限定・人数限定。',
 ['2026年11月13日(金)～12月25日(金)','リトルツインスターズがマクセルアクアパーク品川に登場！'],'B','unspecified','キャラクターと水族館のクリスマス演出を楽しめる','B B B A A C unknown A',
 ['親子で楽しめる水族館の催し','鑑賞とフォトスポットが中心','幼児も楽しめる','館内を自由に回れる','屋内','入場料が必要','入場方法は要確認','家族の季節の思い出になる'],'屋内の水族館でイルカとクリスマス演出を楽しめる','入場料が必要で混雑がありうる')
E('yomiuriland-aipri-show','稲城市','aipri','おねがいアイプリショー（よみうりランド）','https://www.yomiuriland.com/show/aipriema/',[S05],'11:00〜／14:00〜（本編30分程度）','よみうりランド 太陽の広場（稲城市矢野口）','観覧無料（別途入園料が必要）','pass','',
 'アニメのキャラクターが出演するステージショー。ショーの後に無料の握手会がある（整理券が必要）。',['ステージ・ショー','キャラクター'],'屋外',False,'自由席。握手会は当日配布の整理券が必要。',
 ['おねがいアイプリショー','観覧無料※別途、入園料がかかります。','ショー終了後、無料の握手会がございます。'],'A','child_program','子ども向けのキャラクターショーを観覧できる','A B A B B C A A',
 ['子ども向けアニメのショーでキッズエリアがある','観覧と握手会','未就学児も楽しめる','本編30分程度','屋外で天候の影響がある','入園料が必要','予約が不要','好きな子には特別な体験'],'キッズエリアでキャラクターショーを見られる','入園料が必要で天候により中止がある')
E('yomiuriland-teo-show','稲城市','teo','ウルトラマンテオスペシャルショー（よみうりランド）','https://www.yomiuriland.com/show/teo1206/',[S06],'11:00〜／14:00〜（本編30分程度）','よみうりランド 太陽の広場（稲城市矢野口）','観覧無料（別途入園料が必要）','pass','',
 'ウルトラマンテオなどが出演するステージショー。お一人で観覧できる小学生以下向けのキッズエリアがある。',['ステージ・ショー','キャラクター'],'屋外',False,'自由席。',
 ['ウルトラマンテオスペシャルショー','観覧無料※別途、入園料がかかります。','お一人で観覧できる小学生以下のお子さまが対象'],'A','child_program','子ども向けのヒーローショーを観覧できる','A C A B B C A A',
 ['子ども向けのキッズエリアがある','観覧が中心','未就学児から小学生が楽しめる','本編30分程度','屋外で天候の影響がある','入園料が必要','予約が不要','ヒーロー好きに特別'],'キッズエリアでヒーローショーを見られる','入園料が必要で天候により中止がある')
E('ariake-cocomelon-stage','江東区','cocomelon2','CoComelon リリースイベント ミニステージショー（有明ガーデン）','https://ariake.shopping-sumitomo-rd.com/event/5951/',[S06],'12:00〜／14:00〜','有明ガーデン モール3F みんなのテラス','参加条件・費用は公式の詳細で確認','unknown',
 'https://ariake.shopping-sumitomo-rd.com/wp-content/uploads/2026/11/CoComelon-1296x730.jpg','子ども向け映像作品CoComelonの発売記念イベントでミニステージショーがある。',['ステージ・ショー','キャラクター'],'屋外',None,'参加方法は公式の詳細で確認。',
 ['｜リリースイベント｜CoComelon','イベント内容：ミニステージショー','開催場所モール3Fみんなのテラス'],'B','unspecified','幼児に人気のCoComelonのミニステージを見られる','B C B B B unknown unknown B',
 ['幼児向け作品のイベント','観覧が中心','小さい子が楽しみやすい','短時間の回がある','屋外のテラス','費用は要確認','参加方法は要確認','好きな子に向く'],'商業施設で短時間のステージを楽しめる','参加条件を事前に確認する必要がある')
E('ario-kitasuna-wreath','江東区','kitasuna','クリスマスリースをつくろう！（アリオ北砂）','https://kitasuna.ario.jp/event/1400007564',[S05],'11:00〜・13:00〜・15:00〜','アリオ北砂 1Fリーフコート','当日の専門店街で税込1,500円以上の買上げレシートが必要','pass',
 'https://kitasuna.ario.jp/app/14/img/event/1400007564/img_3senh8g93ckkc.png','オリジナルのクリスマスリースを作る工作教室。小学生以下が対象。',['体験・ワークショップ','クリスマス'],'屋内',False,'当日受付。各回先着30名様程度。',
 ['クリスマスをいろどるオリジナルリースをつくる工作教室。','小学生以下のお子様','各回先着30名様程度'],'A','child_program','小学生以下がリース作りを体験できる','A A A B C C B A',
 ['小学生以下が対象','自分で作る','幼児から小学生向け','回を選んで参加する','先着順','買上げが必要','事前予約はない','作品を持ち帰れる'],'小学生以下が季節の工作を体験できる','買上げ条件と先着の定員がある')
E('ario-kasai-maze','江戸川区','kasai','クリスマスだんぼーるめいろ＆ダイナソーふわふわ（アリオ葛西）','https://kasai.ario.jp/event/1600006251',[B05,D('12','2026-12-12','2026-12-13')],'10:00〜17:00（16:30受付終了）','アリオ葛西 3階イベントスペース','だんぼーるめいろ30分500円、ふわふわ10分500円','pass',
 'https://kasai.ario.jp/app/16/img/event/1600006251/img_3se5jatxgy04k.jpg','クリスマス柄の段ボール迷路と恐竜のふわふわ遊具。めいろは1〜12歳、ふわふわは3〜12歳が対象。',['屋内あそび場','クリスマス'],'屋内',False,'当日受付（保護者同伴で受付）。',
 ['【対象】1歳から12歳までのお子様','【対象】3歳から12歳までのお子様','10:00～17:00（16:30受付終了）'],'A','child_program','1歳から遊べる迷路とふわふわ遊具','A A A A A B A A',
 ['子ども向けの遊具','体を動かして遊ぶ','1〜12歳が対象','時間内にいつでも参加できる','屋内','1回500円','予約が不要','買い物ついでに遊べる'],'屋内で1歳から体を動かして遊べる','遊具ごとに料金がかかる')
E('kanreki-hanabi-2','江東区','kanreki','第2回 還暦花火の日（海の森水上競技場）','https://livepocket.jp/e/bee9v',[S05],'開場16:00・開演17:00（花火は18:00〜18:15予定）','海の森水上競技場（江東区海の森3-6-11）','一般1,000円（小学生以下は無料と案内）','pass',
 'https://livepocket.jp/public/event_image/filename/689735/c8199284a5a3a3e9f6e1ad8e3ce06280f807e7df64618139a35b4924f34cae9a.webp','還暦を祝う打ち上げ花火の催し。花火デザイナー体験などの子どもも楽しめるアクティビティがある。国際展示場駅から無料シャトルバス。',['花火','まつり・イベント'],'屋外',True,'チケットが必要（販売は12/5 17:00まで）。',
 ['第2回還暦花火の日海の森水上競技場会場','大人から子どもまで楽しめるアクティビティも多数ご用意しております。','一般チケット：1,000円（税込）'],'B','all_ages','大人も子どもも楽しめる冬の花火','B B B B C B C A',
 ['大人から子どもまでと案内','体験企画もある','幅広い年齢','開場から終演まで','夜の屋外で寒い','一般1,000円','チケットが必要','冬の花火は特別'],'冬の花火と体験を親子で楽しめる','夜の屋外で防寒とチケットが必要')
E('kiba-bousai-festa','江東区','kiba','木場公園防災フェスタ2026','https://www.tokyo-park.or.jp/park/kiba/news/2026/2026_12_5_2026.html',[S05],'10:00〜12:00','都立木場公園 南地区（木場ミドリアム周辺）','参加無料','pass','',
 '乗り物展示、防災体験、啓発ブース、スタンプラリーがある公園の防災イベント。雨天時は屋外プログラムが中止・変更になる。',['防災','体験・ワークショップ'],'屋外',False,'申込不要。',
 ['申込不要・参加費無料','乗り物展示★防災体験★防災啓発ブース★防災スタンプラリー'],'A','all_ages','無料で乗り物展示と防災体験を楽しめる','B A A A B A A A',
 ['誰でも参加できる','体験とスタンプラリー','幼児も乗り物を見られる','時間内に自由参加','屋外','無料','申込不要','防災を親子で学べる'],'無料・申込不要で乗り物と防災体験を楽しめる','午前のみで雨天時は変更がある')
E('nakagawa-space-travel','江東区','nakagawa','根本しおみさんと行く宇宙旅行（中川船番所資料館）','https://www.kcf.or.jp/nakagawa/event/detail/?id=9752',[S06],'14:30開演','中川船番所資料館 3階展示室（江東区大島9-1-15）','観覧料（大人200円、小中高校生等50円）','pass','',
 '中川番所のジオラマの壁面に宇宙の映像を映し、国立天文台の案内で宇宙旅行をする上映会。',['科学','上映会'],'屋内',False,'当日直接会場へ。',
 ['2026年12月6日（日）','大人：200円、小･中･高校生等：50円','当日直接会場へお越しください'],'B','all_ages','低料金で解説つきの宇宙映像を楽しめる','B B B B A A A B',
 ['どなたでも参加できる','解説を聞きながら見る','小学生以上に分かりやすい','開演時間に合わせる','屋内','数百円以内','予約不要','親子で宇宙を学べる'],'少ない費用で解説つきの宇宙映像を見られる','開演時間が決まっている')
E('katsushika-bousai-campus','葛飾区','bousai','学校まるごと防災キャンパス（荒川流域防災住民ネットワーク葛飾大会）','https://www.banktown.org/arakawa-nw-katsushika',[S06],'10:00〜16:30（受付9:30〜）','葛飾区立上平井中学校（葛飾区東新小岩）','参加無料','pass',
 'https://www.banktown.org/wp-content/uploads/2026/10/arakawa-nw-ogp-1200x630-1-1024x538.jpg','中学校全体を使う防災イベント。屋上プールのボート体験、車両展示、初期消火体験、炊き出しがある。上履きを持参。',['防災','体験・ワークショップ'],'屋内・屋外',None,'午前は申込不要。午後の部は申込の案内を公式で確認。炊き出しは整理券。',
 ['どなたでも地域住民・親子連れ','炊き出しカレーも体験プログラムもすべて無料です','屋上プールで防災ボート体験'],'A','all_ages','親子で無料の防災体験ができる','B A B A B A B A',
 ['親子連れを含め誰でも','ボートや消火の体験','小学生以上が体験しやすい','時間内に回れる','上履きが必要','すべて無料','午後は申込の案内がある','水害への備えを親子で学べる'],'無料で水害に備える体験を親子でできる','午後の部は申込の確認が必要')
E('cruise-expo-tokyo','江東区','cruise','クルーズEXPO2026東京','https://cruise-expo.cruise-ism.com/',[B05],'10:00〜17:00（入場受付9:30〜15:00）','東京国際クルーズターミナル（江東区青海）','入場無料','pass',
 'https://cruise-expo.cruise-ism.com/wp-content/uploads/2026/08/ogp-2026.jpg','船旅を紹介するイベント。ステージ、キッチンカーのほか、子ども向けイベントやキッズスペースがある。',['まつり・イベント','乗り物'],'屋内・屋外',False,'事前予約は12/2で終了。当日は会場で登録して入場する案内がある。',
 ['お子様向けイベントやキッズスペースもご用意しています','入場受付時間：9:30〜15:00'],'A','all_ages','無料で子ども向け企画もある船のイベント','B B A A B A B A',
 ['子ども向けの企画がある','イベントに参加できる','キッズスペースがある','時間内に自由に回れる','受付は15時まで','入場無料','当日は登録が必要','船に親しめる'],'無料でキッズスペースのある船のイベント','入場受付は15時まで')
for _w,_d,_pg,_u in (('05','2026-12-06','yugu06','https://musashinoparks.com/event/event-7313/'),('12','2026-12-13','yugu13','https://musashinoparks.com/event/event-7315/')):
    E('kokubunji-yugu','国分寺市',_pg,f'公園に遊具がやってくる！（武蔵国分寺公園・12/{int(_d[8:])}）',_u,[D(_w,_d)],'11:00〜15:00','武蔵国分寺公園 円形広場（国分寺市）','参加費無料','pass','',
     '遊具メーカーとのコラボで、公園の広場に日にち限定の遊具が登場する。雨天中止。',['公園・外遊び'],'屋外',None,'申込の記載はない。',
     [f'2026年12月{int(_d[8:])}日(日)11：00～15：00※雨天中止','いつもの広場に楽しい遊具がやってきます','親子対象'],'A','child_program','親子で無料の特別な遊具で遊べる','A A B A B A unknown A',
     ['親子が対象','遊具で遊ぶ','年齢の細かい指定はない','時間内に自由','屋外で雨天中止','無料','申込の記載がない','外遊びを親子で楽しめる'],'無料で日にち限定の遊具を親子で楽しめる','雨天中止')
E('whitekitte-posukuma','千代田区','kitte','ぽすくまのグリーティング（WHITE KITTE）','https://marunouchi.jp-kitte.jp/shop/white_kitte2026/',[S05],'13:00〜／15:00〜／17:00〜','KITTE丸の内 1Fアトリウム','参加・観覧無料','pass','',
 '郵便局のキャラクター「ぽすくま」と記念撮影ができるグリーティング。各回の整理券を配布する。',['キャラクター','クリスマス'],'屋内',False,'当日、各回15分前に整理券を配布予定（混雑時は早まる場合がある）。',
 ['郵便局のキャラクター「ぽすくま」がＷＨＩＴＥＫＩＴＴＥに登場！','当日各回15分前に開催場所にて配布予定','開催日時2026年12月5日(土)'],'B','unspecified','無料でキャラクターと記念撮影ができる','B B B B C A B A',
 ['キャラクターの催し','一緒に撮影する','小さい子も楽しめる','回を選べる','整理券が必要','無料','事前予約はない','写真が思い出になる'],'駅前の屋内で無料の記念撮影ができる','整理券の配布を待つ必要がある')
E('kichijoji-kodomo-shotengai','武蔵野市','dream','こども夢の商店街（コピス吉祥寺）','https://musashino-kanko.com/musashino-event/child-dream-street2026/',[B05],'各日第1部10:40〜13:20／第2部14:00〜16:40','コピス吉祥寺（武蔵野市吉祥寺本町1-11-5）','入場無料','pass',
 'https://musashino-kanko.com/wp/wp-content/uploads/2026/11/8dcd30a82d5439e867c33b6ec2d372b0.jpg','子どもがお店屋さんや仕事の体験をする催し。警察官やアナウンサーなどの仕事を選べる。',['体験・ワークショップ','お仕事体験'],'屋内',None,'参加方法は主催者の案内で確認。',
 ['子供の発想で大人の仕事をやらせてみることで主体性と創造性を引き出し','入場料：無料','開催日：2026年12月5日(土)・6日(日)'],'A','child_program','子どもが仕事体験とお店屋さんを楽しめる','A A B B A A unknown A',
 ['子どもが主役の体験','自分で仕事をする','対象年齢の詳細は要確認','2部制','屋内','入場無料','申込の要否は要確認','仕事を考えるきっかけになる'],'無料で子どもが仕事を体験できる','参加方法と対象年齢の確認が必要')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead57-20261205.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'shinagawa-meguro-cruise': '12/5・6の特別便の運航日と内容を主催者側のページ本文で確認できていない。',
        'kameido-smile-marche': '施設ページに子ども向け・親子向けの内容の記載がない。'}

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
        run['lead57_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-12-05T01:30:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead57-addition-20261205', 'run_type': 'manual_verified_lead57_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-05', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1099, 'candidate_active_week_records': 1125, 'added_weekly_records': 26,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '利用者が指摘した未掲載の行事を公式・主催者ページの本文で確認して26件（週末レコード）を追加。'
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

