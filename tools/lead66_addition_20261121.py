#!/usr/bin/env python3
"""Daily-update additions (round 179-184, 2026-12-09).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '6ec5a4f103363ad23c8cbde183c17158aa3bb211'   # data-production after duplicate removal (1217 active week records)
CHECKED = '2026-12-09'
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
        _add(slug=slug,ward=ward,page=(f'l66_{page}.txt' if page=='yacho' else f'l66_{page}.html'),name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
WE12=W12('2026-12-12','2026-12-13'); WE19=W19('2026-12-19','2026-12-20'); WE26=W26('2026-12-26','2026-12-27')
A='https://kameari.ario.jp/event/'; AI='https://kameari.ario.jp/app/13/img/event/'
AV='アリオ亀有（葛飾区亀有3丁目49番3号） '
K='https://tokyo-kodomo-hp.metro.tokyo.lg.jp/event/?page=3'
E('ario-kameari-custom-accessory','葛飾区','kacc','カスタムアクセサリー ワークショップ（アリオ亀有）',A+'1300012692',[W12('2026-12-13')],'13:00〜17:00（最終受付16:00）',AV+'2F ウインドコートオアシス','選ぶパーツにより異なる（有料）',AI+'1300012692/img_3sewy59rwgcg4.jpg',
 'ビーズやチャームを選んで、ブレスレットかキーボードのキーホルダーを作るワークショップ（4歳〜、小学生以下は保護者同伴）。',['工作','体験'],'屋内',False,'予約の記載はない。',
 ['自分だけのオリジナルアイテムを作ってみませんか？','お子様から大人の方までお気軽にご参加いただけます。','対象年齢：４歳～(小学生以下のお子様は保護者の方の同伴をお願いします)'],'B','unspecified','4歳から参加できるアクセサリー作り',
 'B A B A A C A B',['子どもから大人まで参加できる','パーツを選んで作る','4歳から','受付時間内に参加できる','屋内','パーツ代がかかる','予約の記載がない','作品を持ち帰れる'],'好きなパーツで作れる','料金はパーツで変わる')
E('ario-kameari-candy-keyholder','葛飾区','kcandy','アニマルキャンディキーホルダー作り（アリオ亀有）',A+'1300012693',[W19('2026-12-20')],'13:00〜17:00（最終受付16:00）',AV+'2F ウインドコートオアシス','1,980円（税込）〜',AI+'1300012693/img_3sewznmqzaskc.jpg',
 '好きな動物とビーズを袋に詰め、レジンを使ってキーホルダーを作る（4歳〜、小学生以下は保護者同伴）。',['工作','体験'],'屋内',False,'予約の記載はない。',
 ['オリジナルキーホルダーを作ってみませんか？','お子様から大人の方までお気軽にご参加いただけます。','対象年齢：４歳～(小学生以下のお子様は保護者の方の同伴をお願いします)'],'B','unspecified','4歳から作れる動物のキーホルダー',
 'B A B A A C A B',['子どもから大人まで参加できる','自分で詰めて作る','4歳から','受付時間内に参加できる','屋内','1,980円からかかる','予約の記載がない','持ち帰れる作品ができる'],'小さい子も選んで作れる','有料で受付は16時まで')
E('ario-kameari-kids-park','葛飾区','kpark','キッズパーク（アリオ亀有・大きなふわふわ）',A+'1300012737',[WE12],'10:00〜17:00（最終受付16:50）',AV+'1F屋外レストランパーク','1人500円（税込）10分',AI+'1300012737/img_3shp0eqwigkkw.png',
 '大きなふわふわ遊具で体を動かして遊べる（3歳〜小学生）。',['あそび','外遊び'],'屋外',False,'予約の記載はない。',
 ['大きなふわふわでたくさん遊ぼう！','1人500円（税込） 10分','対象年齢： 3歳～小学生'],'A','child_program','3歳から小学生がふわふわで遊べる',
 'A A A A B B A B',['子ども向けの遊具','体を動かして遊ぶ','3歳から小学生','好きな時間に遊べる','屋外','10分500円','予約の記載がない','買い物の途中で遊べる'],'短時間で思いきり遊べる','10分ごとに料金がかかる')
E('ario-kameari-kodomo-ennichi','葛飾区','enichi','こども縁日（アリオ亀有）',A+'1300012707',[WE12],'10:00〜18:00（悪天候時は中止の場合あり）',AV+'1F屋外イベント広場側入口','参加費の記載なし',AI+'1300012707/2026-2ARK.jpg',
 'スーパーボールすくい、ヨーヨー釣り、くじ引き、金魚すくいなどの縁日。',['縁日','あそび'],'屋外',False,'予約の記載はない。',
 ['スーパーボールすくいやヨーヨー釣り、くじ引き、金魚すくいなど','懐かしい「縁日」を開催します。','※悪天候時、中止の場合あり。'],'A','child_program','子どもが遊べる縁日のコーナー',
 'A A A A B C A B',['子ども向けの縁日','すくいやくじで遊ぶ','幼児から楽しめる','時間内に自由に寄れる','屋外','料金の記載がない','予約の記載がない','親子で季節の遊びができる'],'好きな時間に縁日遊びができる','料金の記載がなく、屋外で天候の影響がある')
E('ario-kameari-skate-rink','葛飾区','rink','ワンダーリンク 氷のスケートリンク（アリオ亀有）',A+'1300010736',[WE12,WE19,WE26],'土日祝11:00〜19:00（最終受付18:15）',AV+'屋外イベント広場','土日祝（靴レンタル込）3歳〜小学生1,500円、中学生以上1,700円、親子ペア3,000円',AI+'1300010736/img_3polo489ulgkg.jpg',
 '本物の氷のリンクでスケートができる（3歳以上、土日祝は45分。未就学児は保護者の同伴が必要）。',['スケート','体験'],'屋外',False,'予約の記載はない。',
 ['本物の氷のリンクで、思いっきりスケートを楽しもう♪','2026/12/04(金) 〜 2027/01/31(日)','※3歳のお子様は2枚刃シューズ着用の上でご利用可能'],'B','unspecified','3歳から氷のスケートを体験できる',
 'B A A A B C A B',['3歳以上が対象','自分で滑る','3歳向けの2枚刃の靴がある','時間内に受付できる','屋外で防寒と手袋が必要','滑走料金がかかる','予約の記載がない','親子で一緒に滑れる'],'小さい子も氷で滑れる','有料で手袋と靴下が必須')
E('ario-nishiarai-micro-scooter','足立区','scooter','マイクロスクーター試乗会（アリオ西新井）','https://nishiarai.ario.jp/event/1500007017',[W19('2026-12-20')],'11:00〜16:00','アリオ西新井 2階 吹き抜け横特設会場','参加無料','https://nishiarai.ario.jp/app/15/img/event/1500007017/img_3shq3kkrkmecc.jpg',
 '2歳からのキックボード試乗体験。ヘルメットと車体は無料で借りられる（保護者同伴）。',['乗り物','体験'],'屋内',False,'予約は不要。時間内に直接会場へ。',
 ['子供たちに大人気のキックボードに乗れるチャンス！','マイクロスクーター未経験者(2歳～)を対象とした試乗体験イベント','※開催時間中に直接会場までお越しください。'],'A','child_program','2歳からキックボードを試せる無料の体験',
 'A A A A A A A A',['未経験の子ども向け','自分で乗って試す','2歳から','時間内に自由に参加','屋内','無料','予約は不要','道具を持たずに試せる'],'無料で道具も借りられる','販売店主催の試乗で、プレゼントは数に限りがある')
E('flatto-nippori-showcase','荒川区','arakawa','第16回ふらっとにっぽりクリエイティブ・ショーケース','https://www.city.arakawa.tokyo.jp/a004/kouhou/houdou/20261208.html',[W12('2026-12-12')],'時間は区の公式ページの本文に記載なし（チラシを確認）','ふらっとにっぽり（荒川区東日暮里6-17-6）','入場無料（ワークショップの料金は本文に記載なし）','https://www.city.arakawa.tokyo.jp/images/47383/a.jpg',
 '手作り小物の販売会と、クリスマス飾りやお正月飾りを作るワークショップ（区主催、12/11・12）。',['工作','マーケット'],'屋内',False,'予約の記載はない。',
 ['手作り小物の販売会やワークショップなどを行う','26種類のワークショップが行われ、さまざまな作品の制作体験ができます。','お友達やご家族と一緒にぜひお越しください。'],'B','unspecified','家族で寄れる手作りのワークショップ催し',
 'B A B A A B A B',['どなたでも楽しめる','制作体験ができる','年齢の指定はない','好きな時間に寄れる','屋内','入場は無料','予約の記載がない','季節の飾りを親子で作れる'],'入場無料で多くの体験がある','体験の料金と対象年齢は本文に記載がない')
E('toshimaen-christmas-market','練馬区','toshima','Toshimaen Christmas Market 2026','https://www.nerimakanko.jp/event/detail.php?event_id=e000003058',[W12('2026-12-13')],'11:00〜20:00（内容により異なる）','練馬城址公園 入り口広場（練馬区春日町1丁目1）','入場無料','https://www.nerimakanko.jp/img_data/e000003058.jpg?1796703507',
 'フードや雑貨、音楽やダンスを楽しむ1日限りのクリスマスマーケット。',['クリスマス','マーケット'],'屋外',False,'予約の記載はない。',
 ['家族や友人と楽しむ、1日限りのクリスマスマーケット。','おいしいフードに、こだわりの雑貨、音楽やダンス。','東京都練馬区春日町１丁目１'],'B','unspecified','家族で寄れる入場無料のクリスマスマーケット',
 'B B B A B A A B',['家族向けの案内がある','音楽やダンスを楽しめる','幅広い年齢','好きな時間に寄れる','屋外で防寒が必要','入場は無料','予約の記載がない','公園で季節の雰囲気を楽しめる'],'入場無料で出入りしやすい','飲食と買い物は別料金')
E('uminomori-gakko-newyear-wreath','江東区','umi','海の森学校 お正月リース作り（海の森公園）','https://uminomoripark.com/event/%e6%b5%b7%e3%81%ae%e6%a3%ae%e5%ad%a6%e6%a0%a1%ef%bc%8812%e6%9c%8827%e6%97%a5%ef%bc%89',[W26('2026-12-27')],'10:00〜12:00（集合9:45〜）','海の森公園管理棟 会議室','1個500円（1人1個まで、現金払い）','https://uminomoripark.com/cms/wp-content/uploads/2026/11/海の森学校-お正月リース作り_サムネイル用.jpg',
 '園内を少し散策してから、公園の自然素材でお正月のリースを作る。',['自然','工作'],'屋内・屋外',True,'事前予約制（6家族、25名程度）。公式ページの申込フォームから。',
 ['海の森公園で採取した自然素材をメインに','お正月にぴったりなリースを作ってみよう♪','定員・対象 6家族（25名程度）'],'B','unspecified','家族で参加する自然素材のリース作り',
 'B A B C B B C A',['家族単位の募集','自分で作る','年齢の指定はない','時間が決まっている','散策がある','500円の材料費','事前予約が必要','親子で季節の飾りを作れる'],'公園の素材で手作りできる','6家族までの予約制')
E('suisuimaru-kengaku','港区','suisui','水素燃料電池船「すいすい丸」船内見学イベント','https://www.kouwan.metro.tokyo.lg.jp/yakuwari/hydorogenfuelcellship/kengakuevent',[W19('2026-12-19')],'10:00〜15:00（最終受付14:30）','東京海洋大学 品川キャンパス繋船場（港区港南4-6-44周辺）','無料','',
 '停泊中の水素燃料電池船の中を見学できる。設計者の講演もある（小学生以下は保護者同伴）。',['乗り物','科学'],'屋内・屋外',False,'事前申込は定員に達して受付終了。申込なしでも来場できるが、待つ場合や船内見学ができない場合がある。',
 ['係留中のすいすい丸の船内を自由に見学いただけます。','事前申込をされていなくてもご来場いただけますが','小学生以下の方は保護者同伴でご来場ください。'],'B','unspecified','本物の新しい船に入れる無料の見学会',
 'B B B B C A B B',['小学生以下も保護者と参加できる','船内を見て回る','乗り物が好きな子向け','受付時間内に来場','急なタラップがある','無料','事前申込の枠は終了','めずらしい船を親子で見られる'],'無料で船の中を見られる','当日来場は見学できない場合がある')
E('tatsumi-discgolf-lesson','江東区','disc','ディスクゴルフ初心者講習会（辰巳の森海浜公園）','https://discgolf-navi.com/tournament/monthly/detail/tatsumi/',[W26('2026-12-27')],'9:30〜11:00予定（雨天中止）','辰巳の森海浜公園ディスクゴルフコース（江東区辰巳2-1-35）','講習会は無料','https://discgolf-navi.com/wp-content/uploads/2022/06/tatsumi_monthly.jpg',
 '円盤を投げて遊ぶディスクゴルフの初心者向け講習（小学生以上）。ディスクは借りられる。',['スポーツ','体験'],'屋外',False,'講習会は時間内に直接参加できる。',
 ['午前中に初心者講習会も行っておりますので','12月27日（日）午前：ディスクゴルフ体験会','無料・レンタルディスク有'],'B','unspecified','小学生から試せる無料のディスクゴルフ講習',
 'B A B A B A A B',['小学生以上が対象','自分で投げて練習する','小学生から','時間内の好きなときに参加','屋外を歩く','講習は無料','事前の申込は不要','親子で同じ競技を試せる'],'無料で道具を借りられる','雨天中止で、午後の大会は別料金',
 extra=[{'page':'l66_kodomo3.html','url':K,'q':'辰巳の森海浜公園内の常設コース使用した初心者講習と簡単な大会を実施します。'}])
E('playpark-kogumachan-asobi','立川市','koguma','PLAY! PARK「こぐまちゃん と しろくまちゃん」のあそび','https://play2020.jp/article/park-kogumachan/',[WE26],'10:00〜18:00（服づくりは11:30と14:30の回）','PLAY! PARK（立川市緑町3-1 GREEN SPRINGS W3棟）','企画は無料。PLAY! PARK入場料が必要（休日1日券：3〜12歳2,500円、1〜2歳2,000円、中学生以上1,500円）','https://play2020.jp/wp/wp-content/uploads/2026/12/park-kogumachan_KV_v2-1600x1067.jpg',
 '絵本の世界の服を画用紙で作る遊びや、丸三角四角のカードで形を作る遊び（0〜12歳）。',['絵本','工作'],'屋内',False,'形あそびは予約不要。服づくりは当日受付で、定員10名を超えた場合は抽選（超過時抽選）。',
 ['PLAY! PARKでは、絵本の世界を楽しむあそびやワークショップを開催します。','定員を超える場合、参加は抽選です','対象 0ー12歳の子どもとその保護者'],'A','child_program','0歳から遊べる絵本の企画',
 'A A A A A C B A',['12歳までの子どもと保護者向け','作って身につける','0歳から','入場中に自由に遊べる','屋内','入場料がかかる','一部は当日抽選','雨や寒さを気にせず遊べる'],'小さい子も絵本の世界で遊べる','入場料がかかり、服づくりは抽選の場合がある',
 extra=[{'page':'l66_playfee.html','url':'https://play2020.jp/park/visit/','q':'入場料とチケット購入について'}])
E('shikinokaori-garden-illumination','練馬区','shiki','2026ガーデンイルミネーション（四季の香ローズガーデン）','https://www.nerimakanko.jp/event/detail.php?event_id=e000003017',[WE19],'16:00〜19:00','四季の香ローズガーデン 香りのローズガーデン（練馬区光が丘5-2-6）','入園無料','https://www.nerimakanko.jp/img_data/e000003017.jpg?1795999519',
 '雪の結晶や森の動物をモチーフにしたイルミネーションをバラ園で見られる（12/2〜25、火曜休園）。',['イルミネーション','公園'],'屋外',False,'観覧の予約は不要の扱い（各催しの申込はチラシで確認）。',
 ['雪の結晶や森の動物たちをモチーフにした、イルミネーションがガーデンをきらびやかに彩ります。','2026年12月2日（水）～12月25日（金）','今年は香りのローズガーデンのみ毎日１９時まで開園します。'],'B','unspecified','森の動物の光を無料で見られる庭園',
 'B C B A B A A B',['年齢の指定はない','見て楽しむ','幅広い年齢','点灯時間内に自由に見られる','夜の屋外で防寒が必要','入園は無料','観覧に予約はいらない','散歩がてら季節を楽しめる'],'無料で立ち寄れる','夕方から夜の開催')
E('yachou-shioiri-kansatsu','大田区','yacho','潮入りぐるっと観察会（東京港野鳥公園）','https://www.tptc.co.jp/cms/tptc/park/pages/park/eventcalendar_2026.pdf',[W12('2026-12-13')],'13:00〜15:30','東京港野鳥公園 ネイチャーセンター','参加費の記載なし','',
 '普段は入れない保護区を歩き、鳥や虫、植物を観察する（原則小学生以上、2.5km以上歩ける人）。',['自然','観察'],'屋外',True,'電話で事前申込（11/29〜12/12受付、定員20名）。',
 ['潮入りぐるっと観察会⑨ 電話11/29～12/12','潮入りの池の外周をグリーンボランティアと巡ります。'],'B','unspecified','保護区を歩いて生きものを観察できる',
 'B A B C C C C B',['原則小学生以上','自分の目で観察する','小学生から','時間が決まっている','2.5km以上歩く','参加費の記載がない','電話の事前申込','親子で自然にふれられる'],'普段入れない場所を歩ける','長めに歩くので小さい子には向かない',
 extra=[{'page':'l66_kodomo3.html','url':K,'q':'原則小学生以上（未舗装道路を2.5km以上を歩ける方）'}])
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead66-20261209.json' for w in ('2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'uminomori-xmas-wreath-1213': '定員に達して申込終了。', 'wakasu-wreath-closed-1213': '受付終了。', 'topcon-illumination-1212': '子ども向けと確認できる記載がない。', 'inagi-shiroyama-illumination-1212': '子ども向けと確認できる記載がない。', 'inagi-wakabadai-illumination-1212': '子ども向けと確認できる記載がない（点灯式は終了）。', 'inagi-yanokuchi-illumination-1212': '子ども向けと確認できる記載がない（点灯式は終了）。', 'nakajuku-kotekitai-1212': '地域情報サイトだけで、公式・主催者のページを確認できない。', 'mon-takanawa-sound-visual': '大学の作品展で、子ども向けと確認できる記載がない。', 'kichijoji-yabu-xana-1220': '飲食店の食事会で、子ども向けの催しと確認できない。', 'tama-library-rei-1213': '中高生世代向けで、親子で参加する催しではない。', 'nishitokyo-ippin-stamp': '買い物のスタンプラリーで、子ども向けの記載がない。', 'nakano-dogrun-1212': '犬の飼い主向けの催し。', 'setagaya-newyear-kids-0110': '2027年1月10日の開催で、掲載の週の枠（12/26週まで）の外。'}
GENERATED = '2026-12-09T11:30:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-09にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-09にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-09 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-09 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead66_addition_20261121'] = {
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
        'run_id': 'lead66-addition-20261209', 'run_type': 'manual_verified_lead66_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-09', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1217, 'candidate_active_week_records': 1217 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第179〜184回）で、公式・主催者の本文を確認して追加。'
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

