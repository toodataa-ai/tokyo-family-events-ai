#!/usr/bin/env python3
"""Daily-update additions (rounds 199-203, 2026-12-13).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'b78a8be529ea48b70a985ffa9e84fae1d7e320ef'   # data-production after lead72 (595 active week records)
CHECKED = '2026-12-13'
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
SAT = {'19': '2026-12-19', '26': '2026-12-26', '102': '2027-01-02', '109': '2027-01-09', '116': '2027-01-16'}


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
        _add(slug=slug,ward=ward,page=f'l73_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

# ---- 12/19 ----
E('kitte-hiroshima-fair','千代田区','kitte.html','ひろしま広域都市圏特産品フェアin東京（KITTE丸の内）','https://marunouchi.jp-kitte.jp/event/item_eventnews.jsp?id=851',
  one('19','2026-12-19'),'11:00〜18:00（最終日。17・18日は19:00まで）','KITTE丸の内','入場料の記載なし','',
  '広島広域都市圏の名産品が集まる物産フェア。12/17〜19の開催で、最終日の19日は18時まで。',['グルメ','ショッピング'],'屋内',False,'申込の記載はない。',
  ['ひろしま広域都市圏特産品フェアin東京','広島広域都市圏の名産品が大集合','2026年12月17日（木）～12月19日（土）11:00～19:00（最終日は18:00まで）'],
  'B','unspecified','駅前で立ち寄れる物産フェア','B B B A A unknown A B',
  ['子ども不可の記載はない','産品を選んで買う','年齢の指定はない','時間内に自由に立ち寄れる','駅直結の屋内施設','料金の記載はない','申込の記載はない','親子で産地の品を選べる'],
  '東京駅そばで自由に立ち寄れる','子ども向けの内容の記載はない')

E('greensprings-tokyo-cleanup','立川市','greensprings.html','TOKYOクリーンアップアクション in GREEN SPRINGS','https://greensprings.jp/event/11096/',
  one('19','2026-12-19','2026-12-20'),'11:00〜18:00','GREEN SPRINGS リビングルームE','参加費の記載なし','https://greensprings.jp/wp/wp-content/uploads/2026/12/T_Cleanup_KV_FIX-scaled.jpg',
  'スマートボールや風呂敷の使い方講座などの体験を通じて、まちをきれいに保つ方法を学べる催し。',['体験','環境'],'屋内',False,'申込の記載はない。',
  ['本イベントでは、スマートボールや風呂敷使い方講座など体験コンテンツの中で、東京をきれいにする方法を学ぶことができます。','実施日：12/14(月)～12/20(日)','時間：11:00～18:00','場所：リビングルームE'],
  'B','unspecified','遊びながら学べる体験コーナー','B A B A B unknown A B',
  ['子ども不可の記載はない','スマートボールなどの体験がある','年齢の指定はない','時間内に自由に立ち寄れる','駅近くの施設内','料金の記載はない','申込の記載はない','親子で体験しながら学べる'],
  '体験しながら環境を学べる','対象年齢と料金の記載がない')

E('murayama-asobi-fitness','東村山市','murayama.html','むらやまウェルネスウィークエンド「あそびフィットネス」','https://www.city.higashimurayama.tokyo.jp/tanoshimi/kanko/kankoevent/murayama.html',
  one('19','2026-12-20'),'10:15〜11:00','萩山公園（東村山市萩山町3丁目）','無料','https://www.city.higashimurayama.tokyo.jp/tanoshimi/kanko/kankoevent/images/photo_20261022-032637.jpg',
  '公園で行う無料のフィットネスプログラム。子どもから大人まで参加できる。雨天中止。',['スポーツ','公園'],'屋外',False,'予約不要。直接会場へ（先着50名）。',
  ['公園という開放的な空間で、子供から大人まで楽しめるフィットネスプログラムを無料で実施します！','全日午前10時15分から11時','令和8年12月20日','（注記）予約不要ですので、直接会場にご来場ください。','萩山公園（東村山市萩山町3丁目27番地1）'],
  'A','all_ages','予約不要・無料で親子で体を動かせる','B A A B B A A A',
  ['子供から大人まで対象','体を動かすプログラム','幅広い年齢が対象','45分の決まった時間','屋外で雨天中止','無料','予約不要','親子で参加できる'],
  '予約不要で無料の運動プログラム','雨天は中止、先着50名')

# ---- 12/26 ----
E('kitte-hyogo-gokoku-fair','千代田区','kitte.html','兵庫五国フェア（KITTE丸の内 東京シティアイ）','https://marunouchi.jp-kitte.jp/event/item_eventnews.jsp?id=853',
  one('26','2026-12-26','2026-12-27'),'10:00〜19:00','KITTE丸の内 地下1階 東京シティアイパフォーマンスゾーン','入場料の記載なし','https://marunouchi.jp-kitte.jp/shop/caimage/photoeventnews?id=853&inc=0&m=640&r=100',
  '丹波の黒豆、淡路島の玉ねぎを使った商品、明石焼きなど兵庫の味が集まる物産フェア。',['グルメ','ショッピング'],'屋内',False,'申込の記載はない。',
  ['年末最後に相応しい物産フェア','2026年12月21日（月）〜12月27日（日）10:00～19:00','ＫＩＴＴＥ地下１Ｆ　東京シティアイパフォーマンスゾーン'],
  'B','unspecified','駅前で立ち寄れる物産フェア','B B B A A unknown A B',
  ['子ども不可の記載はない','産品を選んで買う','年齢の指定はない','時間内に自由に立ち寄れる','駅直結の屋内施設','料金の記載はない','申込の記載はない','親子で兵庫の味を選べる'],
  '東京駅そばで自由に立ち寄れる','子ども向けの内容の記載はない')

E('skytree-newyear-0101','墨田区','skytree.html','東京スカイツリータウンのお正月イベント（元日の獅子舞・鏡開き）','https://prtimes.jp/main/html/rd/p/000000469.000041446.html',
  one('26','2027-01-01'),'獅子舞10:00〜（ソラマチひろば）、鏡開き13:00','東京スカイツリータウン1階 ソラマチひろば ほか','ソラマチひろばの催しの料金の記載なし（天望デッキは入場券が必要）','https://prcdn.freetls.fastly.net/release_image/41446/469/41446-469-bb4c42e3270dc803b7ec9206644839ca-3900x2600.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260',
  '元日は獅子舞が出迎え、ソラマチひろばで鏡開きやネタ披露がある。天望デッキではお相撲さんとの力比べも。',['お正月','伝統芸能'],'屋内・屋外',False,'申込の記載はない（力比べは定員に達し次第締切）。',
  ['新年にあわせて獅子舞がお出迎えします。','お囃子の音色に合わせて踊りを披露し、無病息災を祈願します。','2027年1月1日(金・祝)','◇東京スカイツリータウン1階 ソラマチひろば','地元・墨田区の力士と一緒に力比べをして写真を撮ろう！'],
  'B','all_ages','元日に獅子舞を見られる','B B B A B unknown A B',
  ['年齢の制限はない','獅子舞の見物と力比べ','年齢の指定はない','出入り自由','混雑しやすい','広場の料金の記載はない','申込の記載はない','親子で正月の雰囲気を味わえる'],
  '駅前で正月の伝統行事を見られる','元日は混雑が見込まれる')

E('sunshine-shishimai-0101','豊島区','sunshine.html','サンシャインシティのお正月 獅子舞の練り歩き','https://co.sunshinecity.co.jp/press-room/news-release/2026-12-11-2.html',
  one('26','2027-01-01'),'11:30〜','サンシャインシティ内各所','獅子舞の料金の記載なし','https://co.sunshinecity.co.jp/archives/007/202612/11771d98ec4314af2edd684cc4c0d3d91b8965dfa1c37d14f83515655ca6e2fd.png',
  '獅子舞がサンシャインシティ内の各所を練り歩く。獅子に頭を噛んでもらうと1年幸せに過ごせるとされる。',['お正月','伝統芸能'],'屋内',False,'申込の記載はない。',
  ['お正月の風物詩、獅子舞が1月1日（金・祝）・2日（土）の2日間、サンシャインシティ内各所を練り歩きます。','2027年1月1日（金・祝）～1月4日（月）の期間に、お正月にまつわる様々なイベントが各所で開催されます。'],
  'B','all_ages','屋内で獅子舞を見られる','B B B A A unknown A B',
  ['年齢の制限はない','獅子舞を間近で見る','年齢の指定はない','出入り自由','屋内で歩きやすい','料金の記載はない','申込の記載はない','親子で縁起物の体験ができる'],
  '屋内で獅子舞を体験できる','時間が短く混雑する可能性がある',
  extra=[{'url':'https://prtimes.jp/main/html/rd/p/000001199.000020364.html','page':'l73_sunshine_pr.html','q':'１月１日（金・祝）・２日（土）の２日間限定で、サンシャイン水族館やサンシャイン60展望台、専門店街アルパ等を獅子舞が練り歩きます。'}])

E('tnm-hatsumode-0101','台東区','tnm.html','博物館に初もうで（元日の獅子舞・新春歌唱）','https://www.tnm.jp/modules/r_event/index.php?controller=dtl&cid=5&id=11845',
  one('26','2027-01-01'),'13:00〜15:30ごろ','東京国立博物館（表慶館前ほか）','観覧料 一般1,000円・大学生500円（高校生以下・18歳未満は無料）','https://www.tnm.jp/uploads/fckeditor/event/202701/uid000360_2026120110360589ae7616.jpg',
  '正月恒例の特集展示とあわせて、元日は獅子舞と新春の歌唱がある。高校生以下は無料。',['お正月','博物館'],'屋内・屋外',False,'催しの申込の記載はない。',
  ['2027年1月1日・2日・3日、恒例の和太鼓、獅子舞をはじめ新春限定の企画を開催します。','14時15分　獅子舞　葛西囃子中村社中','13時00分　新春歌唱（オペラ）'],
  'B','all_ages','高校生以下無料で正月の催しを見られる','B B B A B B A A',
  ['年齢の制限はない','演芸を見る','年齢の指定はない','館内を自由に回れる','荒天時は中止あり','子どもは無料で大人は観覧料','申込の記載はない','展示と伝統芸能を一度に楽しめる'],
  '高校生以下は無料で伝統芸能を見られる','大人の観覧料がかかる',
  extra=[{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'観覧料：一般1,000円、大学生500円'},{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'高校生以下および満18歳未満、満70歳以上の方は無料。'}])

E('yomiuriland-shishimai-0101','稲城市','yomiuriland.html','よみうりランドのお正月 獅子舞披露・新春太鼓','https://www.yomiuriland.com/event/syougatsu2027/',
  one('26','2027-01-01'),'獅子舞10:00・11:00・12:00、太鼓13:00','よみうりランド（入園口・太陽の広場ステージ ほか）','観覧無料（入園料が別途必要）','https://www.yomiuriland.com/wp/assets/data/syougatsu2026_shishi_low.jpeg',
  '元日は稲城市の囃子保存会による獅子舞とお囃子、和太鼓の演奏がある。',['お正月','遊園地'],'屋外',False,'申込の記載はない。雨天・荒天中止。',
  ['稲城市青渭(あおい)囃子保存会による獅子舞とお囃子を披露します。','大迫力の和太鼓演奏や新年をお迎えする縁起のいい獅子舞演舞を開催します。','2027年1月1日（金祝）'],
  'B','all_ages','遊園地で正月の伝統芸能を見られる','B B B A B B A B',
  ['年齢の制限はない','獅子舞と太鼓を見る','年齢の指定はない','園内で自由に過ごせる','屋外で雨天中止','入園料が必要','申込の記載はない','遊びと正月行事を楽しめる'],
  '遊園地の一日に正月行事を加えられる','入園料が必要で雨天は中止')

# ---- 1/2 : Tokyo metropolitan gardens ----
def garden(slug,ward,pg,park,title,fname,img,desc,fee,quotes,overall,basis,timex,strength,limit,act):
    E(slug,ward,pg,f'{park}「{title}」','https://www.tokyo-park.or.jp/special/shogatsu/'+fname,[J1],timex,park,
      f'入園料 {fee}（小学生以下及び都内在住・在学の中学生は無料）','https://www.tokyo-park.or.jp/special/shogatsu/'+img,desc,['お正月','庭園'],'屋外',False,'申込の記載はない。雨天は一部中止。',
      quotes+['※小学生以下及び都内在住・在学の中学生は無料','1月2日（土）・3日（日）'],overall,basis,strength,
      f'{"A" if basis=="child_program" else "B"} {"A" if overall=="A" else "B"} B A B B A {"A" if overall=="A" else "B"}',
      ['子ども向けのコーナーがある' if basis=='child_program' else '年齢の制限はない',act,'年齢の指定はない','園内を自由に回れる','屋外で寒さと雨に注意','小学生以下は無料で大人は入園料','申込は不要（記載なし）','親子で正月を過ごせる'],
      strength,limit)

garden('garden-hamarikyu-shogatsu','中央区','g_hamarikyu.html','浜離宮恩賜庭園','浜離宮で華やかなお正月','hamarikyu.html','images/Hama-rikyuGardens_Falconry.jpg',
  '1/2は鷹狩の技「放鷹術」の実演、1/3は獅子舞と合気道の演武。両日とも羽根つきやけん玉の遊び広場がある。','一般300円',
  ['羽根つきやけん玉などの正月遊びをお楽しみください。','将軍家の御鷹場おたかばであった浜離宮恩賜庭園で､伝統ある鷹狩たかがりの技「放鷹術」を行います。'],
  'A','all_ages','10:00〜15:30ごろ（実演は11時・14時）','放鷹術や獅子舞と正月遊びを楽しめる','屋外の実演は雨天中止','正月遊びができる')
garden('garden-koishikawa-shogatsu','文京区','g_koishikawa.html','小石川後楽園','大名庭園でお正月','koishikawa.html','images/KoishikawaKorakuen_NewYearsgames.jpg',
  '松原の広場で羽根つきや独楽まわしなどの正月遊びができる。記念撮影コーナーや庭園ガイドもある。','一般300円',
  ['羽根つきや独楽こままわしなどの正月遊びをお楽しみください。'],
  'B','all_ages','10:00〜16:00ごろ','庭園で昔ながらの正月遊びができる','屋外の催しは雨天中止','正月遊びができる')
garden('garden-rikugien-shogatsu','文京区','g_rikugien.html','六義園','新春を六義園でお祝いしましょう','rikugien.html','images/RikugienGardens_Kimono2026.jpg',
  '縁起物の花壇、ちょうちんと半纏での記念撮影、庭園ガイドがある。着物で来ると絵はがきがもらえる。','一般300円',
  ['六義園特製ちょうちんを片手に半纏姿はっぴすがたで記念撮影をお楽しみいただけます。','皆様に福をもたらすような、縁起物の植物を用いた花壇です。'],
  'B','unspecified','9:00〜16:30','半纏姿の記念撮影ができる','体験の遊びは少ない','記念撮影ができる')
garden('garden-iwasaki-shogatsu','台東区','g_iwasaki.html','旧岩崎邸庭園','旧岩崎邸の華～和洋の花に彩られた邸宅で過ごすお正月','iwasaki.html','images/kyuuiwa_tenji2026.jpg',
  '独楽まわしや輪投げで遊べる「正月ミニこども広場」、願いごとを書くカード、生花の展示がある。','一般400円',
  ['独楽こま廻しや輪投げなど、懐かしい子ども遊びが楽しめます。','旧岩崎邸庭園オリジナルウィッシングカードに新年の抱負や夢願い事を書いてウィッシングブースに掛けることができます。'],
  'A','child_program','9:00〜17:00（こども広場は10:00〜16:00）','こども広場で独楽や輪投げを楽しめる','こども広場は雨天中止','独楽や輪投げで遊べる')
garden('garden-kiyosumi-shogatsu','江東区','g_kiyosumi.html','清澄庭園','下町気分でお正月','kiyosumi.html','images/NewYearsgames.jpg',
  '池のほとりの涼亭で福笑いなどのお正月遊びができる。寄せ植え展示や庭園ガイドもある。','一般150円',
  ['福笑いなどのお正月遊びを楽しみながら、初春のひとときをゆったりとお過ごしください。'],
  'B','all_ages','9:30〜16:00','池を眺めながら正月遊びができる','遊びの種類は限られる','福笑いなどで遊べる')
garden('garden-furukawa-shogatsu','北区','g_furukawa.html','旧古河庭園','大正ロマンの庭園でお正月','furukawa.html','images/KyuFuukawa_Koma_Plaza2026.jpg',
  '芝生広場で羽根つきと独楽のお正月遊びと記念撮影ができる。','一般150円',
  ['新春の空の下、お正月遊びをお楽しみください。','お正月の雰囲気あふれる撮影スポットで、記念撮影をお楽しみいただけます。'],
  'B','all_ages','10:00〜16:00','芝生で羽根つきと独楽を楽しめる','雨天は中止','羽根つきと独楽で遊べる')
garden('garden-tonogayato-shogatsu','国分寺市','g_tonogayato.html','殿ヶ谷戸庭園','殿ヶ谷戸庭園でお正月を祝おう','tonogayato.html','images/Tonogayato_Photo_Spot2026.jpg',
  'かるた・けん玉・独楽まわしの正月遊び広場と、赤い実の縁起植物の展示がある。','一般150円',
  ['新春の空の下、カルタ、ケン玉、独楽（こま）まわし等のお正月遊びをお楽しみください。'],
  'B','all_ages','10:00〜15:00（正月遊び広場）','駅近くの庭園で正月遊びができる','遊び広場は雨天中止','かるたやけん玉で遊べる')
garden('garden-shibarikyu-shogatsu','港区','g_shibarikyu.html','旧芝離宮恩賜庭園','旧芝離宮で祝うお正月','sibarikyu.html','images/Kyu-Shiba-rikyuGardens_NewYearsgames.jpg',
  '羽根つきや独楽まわしの昔遊びと、こども用半纏を羽織れる記念撮影コーナーがある。','一般150円',
  ['羽根つきや独楽まわしなどの正月遊びをお楽しみください。','こども用半纏はんてんを羽織り、記念撮影をしていただけます。'],
  'A','child_program','10:00〜15:30ごろ','こども向けの半纏撮影と昔遊びがある','雨天は中止','昔遊びと撮影ができる')

E('jindai-newyear-plants','調布市','g_jindai.html','神代植物公園 新春の植物展・小学生の絵画展','https://www.tokyo-park.or.jp/special/shogatsu/jindai.html',
  [J1,D('109','2027-01-09','2027-01-11')],'9:30〜16:30（屋外展示は17:00まで）','神代植物公園 植物会館1階展示室・屋外特設展示場','入園料 一般500円・中学生200円（小学生以下及び都内在住・在学の中学生は無料）','https://www.tokyo-park.or.jp/special/shogatsu/images/jindai_shokubututen2026.jpg',
  '春の七草や松竹梅などお正月の植物展示と、地元の小学生が描いた公園内の絵の展示。',['お正月','展示'],'屋内・屋外',False,'申込の記載はない。',
  ['春の七草、松竹梅、千両、万両など、お正月ならではの植物展示を行います。','会場では、深大寺小学校の児童による神代植物公園内の写生絵画も展示します。','1月2日（土）～11日（月祝）','※小学生以下及び都内在住・在学の中学生は無料'],
  'B','unspecified','植物と子どもの絵を見られる展示','B B B A A B A B',
  ['年齢の制限はない','展示を見る','年齢の指定はない','自由に見て回れる','園内の展示室','小学生以下は無料','申込の記載はない','親子で季節の植物を見られる'],
  '小学生以下無料でお正月の植物を見られる','体験の催しではない')

E('tatemonoen-shogatsu','小金井市','tatemonoen.html','江戸東京たてもの園でお正月','https://www.tatemonoen.jp/event/page/2027_newyear.php',
  [J1],'10:00〜16:00ごろ（公演は10:30〜）','江戸東京たてもの園（都立小金井公園内）','観覧無料','https://www.tatemonoen.jp/event/page/images/2027_newyear/top_eye.jpg',
  '太神楽・曲独楽・餅つきなどの伝統芸能と、羽根つき遊び、おみくじがある。観覧無料。',['お正月','伝統芸能'],'屋内・屋外',False,'申込の記載はない。',
  ['門松やしめ縄を飾った園内で、新年にふさわしい伝統芸能をお楽しみください。','伝統的なお正月あそびの羽根つきで、新春のひとときを楽しみましょう。','2027年（令和9）1月2日（土）・3日（日）'],
  'A','all_ages','無料で伝統芸能と羽根つきを楽しめる','B A A A B A A A',
  ['年齢の制限はない','羽根つきで遊べる','幅広い年齢が楽しめる','出入り自由','屋外は寒さに注意','観覧無料','申込の記載はない','遊びと公演を一度に楽しめる'],
  '無料で羽根つきと太神楽を楽しめる','屋外の催しが中心')

E('midtown-shogatsu','港区','midtown.html','東京ミッドタウンのお正月2027','https://digitalpr.jp/r/150133',
  [J1],'11:00〜17:00（催しにより異なる）','東京ミッドタウン（赤坂）アトリウム・ガレリア','催しは無料','https://digitalpr.jp/simg/1579/150133/715_400_202612031800366b112fb489535.jpg',
  '約180cmの巨大紙相撲、獅子舞、和楽器演奏会、好きな文字を書いてもらえる年賀状など。',['お正月','体験'],'屋内',False,'申込の記載はない（年賀状は各日先着500名）。',
  ['約180cmのダンボール製力士たちが迫力満点の取組を繰り広げる、巨大紙相撲が初登場。','【開催日】2027年1月2日（土）～1月3日（日）','【料　金】無料','厄除けと一年の健康を願う獅子舞が、ガレリア館内をめぐります。'],
  'A','all_ages','無料の巨大紙相撲に参加できる','B A A A A A A A',
  ['年齢の制限はない','紙相撲に参加できる','幅広い年齢が楽しめる','出入り自由','屋内で駅直結','催しは無料','申込の記載はない','親子で参加型の遊びができる'],
  '屋内・無料で参加型の催しがある','年賀状は先着制')

E('roppongi-shogatsu','港区','roppongi.html','六本木ヒルズのお正月 2027','https://www.roppongihills.com/events/2027/01/0660.html',
  [J1],'1/2 12:00〜15:00、1/3 11:00〜16:00','六本木ヒルズアリーナ','昔遊びは無料','https://www.roppongihills.com/assets/images/events/2027/20270102_0660_pic_01.jpg',
  '獅子舞と和太鼓の演奏、3日はコマ回しやけん玉などの昔遊び体験と琴体験もある。餅つきは整理券制。',['お正月','伝統芸能'],'屋外',False,'申込の記載はない（振舞酒・餅つきは整理券）。荒天中止あり。',
  ['親子で遊べる昔遊び体験コーナーや琴体験なども開催。','コマ回し、けん玉、ベイゴマ、お手玉などの昔遊び体験コーナーのほか、琴体験などをお楽しみいただけます。','※昔遊びは無料。','2027年1月2日（土）、1月3日（日）'],
  'A','child_program','親子向けの昔遊びコーナーがある','A A A A B A A A',
  ['親子で遊べると案内がある','昔遊びを体験できる','幅広い年齢が楽しめる','出入り自由','屋外で寒さに注意','昔遊びは無料','申込は不要（一部整理券）','親子で参加できる'],
  '親子で遊べる昔遊び体験がある','荒天は中止になる場合がある')

E('azabudai-shishimai','港区','azabudai.html','麻布台ヒルズのお正月 獅子舞','https://www.azabudai-hills.com/whats_on/2027/01/0476.html',
  [J1],'時刻の記載なし','麻布台ヒルズ 神谷町駅前広場ほか','料金の記載なし','https://www.azabudai-hills.com/assets/images/events/2027/20270102_0476_pic_05.jpg',
  '太鼓や笛のお囃子に合わせて、神谷町駅前広場や館内各所に獅子舞が登場する。',['お正月','伝統芸能'],'屋内・屋外',False,'申込の記載はない。',
  ['新年らしい太鼓や笛のお囃子に合わせて、神谷町駅前広場や館内各所に獅子舞が登場します。','日程：2027年1月2日（土）・1月3日（日）','出演：大丸囃子保存会（東京都稲城市）'],
  'B','all_ages','街なかで獅子舞を見られる','B B B A A unknown A B',
  ['年齢の制限はない','獅子舞を見る','年齢の指定はない','出入り自由','駅前の広場','料金の記載はない','申込の記載はない','親子で正月の風物を見られる'],
  '駅前で獅子舞を気軽に見られる','時刻が公表されていない')

E('azabudai-hagoita-workshop','港区','azabudai.html','麻布台ヒルズ 羽子板制作ワークショップ','https://www.azabudai-hills.com/whats_on/2027/01/0476.html',
  [D('109','2027-01-09','2027-01-11')],'時刻の記載なし','麻布台ヒルズ タワープラザ1F 特設会場','参加費の記載なし','https://www.azabudai-hills.com/assets/images/events/2027/20270102_0476_pic_06.jpg',
  'お絵描き羽子板や江戸押絵羽子板を作れるワークショップ。当日受付。',['体験','お正月'],'屋内',False,'当日受付（状況により整理券の場合あり）。',
  ['子供の成長を願い、「厄を跳ね返す」意味を持つ羽子板。','お絵描き羽子板、江戸押絵羽子板など新年にぴったりな羽子板制作ワークショップを行います。','日程：2027年1月9日（土）～1月11日（月・祝）','予約方法：当日受付'],
  'B','unspecified','羽子板を作れる体験','B A B A A unknown A A',
  ['子ども不可の記載はない','羽子板を作る','年齢の指定はない','当日受付で都合に合わせられる','屋内','参加費の記載はない','当日受付','親子で正月の工作ができる'],
  '当日受付で羽子板づくりを体験できる','参加費が公表されていない')

E('skytree-shodo-0102','墨田区','skytree.html','東京スカイツリータウン 初空書道パフォーマンスとお相撲さんと力比べ','https://prtimes.jp/main/html/rd/p/000000469.000041446.html',
  [J1],'書道13:00（約30分）、力比べ9:30〜15:00の各回','東京スカイツリータウン1階 ソラマチひろば・天望デッキ','広場の書道の料金の記載なし（天望デッキは入場券が必要）','https://prcdn.freetls.fastly.net/release_image/41446/469/41446-469-bb4c42e3270dc803b7ec9206644839ca-3900x2600.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260',
  '1階ソラマチひろばで書道家の大きな書初め実演。天望デッキでは墨田区の力士と力比べができる。',['お正月','パフォーマンス'],'屋内・屋外',False,'申込の記載はない（力比べは定員で締切）。書道は雨天中止。',
  ['墨田区出身の書道家である鈴木 猛利氏による書道パフォーマンスを開催します。','2027年1月2日(土)、3日(日)','地元・墨田区の力士と一緒に力比べをして写真を撮ろう！'],
  'B','all_ages','力士と力比べができる','B A B A B unknown A B',
  ['年齢の制限はない','力士との力比べに参加できる','年齢の指定はない','時間内に立ち寄れる','混雑しやすい','天望デッキは有料','申込の記載はない','親子で相撲を身近に感じられる'],
  '力士と力比べができる','天望デッキの入場券が必要')

E('sunshine-shishimai-0102','豊島区','sunshine.html','サンシャインシティのお正月 獅子舞の練り歩き（2日）','https://co.sunshinecity.co.jp/press-room/news-release/2026-12-11-2.html',
  one('102','2027-01-02'),'11:30〜','サンシャインシティ内各所','獅子舞の料金の記載なし','https://co.sunshinecity.co.jp/archives/007/202612/11771d98ec4314af2edd684cc4c0d3d91b8965dfa1c37d14f83515655ca6e2fd.png',
  '獅子舞がサンシャインシティ内の各所を練り歩く。1/2も11:30から。',['お正月','伝統芸能'],'屋内',False,'申込の記載はない。',
  ['お正月の風物詩、獅子舞が1月1日（金・祝）・2日（土）の2日間、サンシャインシティ内各所を練り歩きます。'],
  'B','all_ages','屋内で獅子舞を見られる','B B B A A unknown A B',
  ['年齢の制限はない','獅子舞を間近で見る','年齢の指定はない','出入り自由','屋内で歩きやすい','料金の記載はない','申込の記載はない','親子で縁起物の体験ができる'],
  '屋内で獅子舞を体験できる','時間が短く混雑する可能性がある',
  extra=[{'url':'https://prtimes.jp/main/html/rd/p/000001199.000020364.html','page':'l73_sunshine_pr.html','q':'１月１日（金・祝）・２日（土）の２日間限定で、サンシャイン水族館やサンシャイン60展望台、専門店街アルパ等を獅子舞が練り歩きます。'}])

E('tnm-hatsumode-0102','台東区','tnm.html','博物館に初もうで（和太鼓・獅子舞）','https://www.tnm.jp/modules/r_event/index.php?controller=dtl&cid=5&id=11845',
  [J1],'11:00〜14:30ごろ（各30分程度）','東京国立博物館（表慶館前ほか）','観覧料 一般1,000円・大学生500円（高校生以下・18歳未満は無料）','https://www.tnm.jp/uploads/fckeditor/event/202701/uid000360_2026120110360589ae7616.jpg',
  '2・3日は和太鼓と獅子舞が各2回ずつ。特集「博物館に初もうで」の展示もある。高校生以下は無料。',['お正月','博物館'],'屋内・屋外',False,'催しの申込の記載はない。',
  ['2027年1月1日・2日・3日、恒例の和太鼓、獅子舞をはじめ新春限定の企画を開催します。','11時00分　和太鼓　湯島天神白梅太鼓','11時45分　獅子舞　葛西囃子中村社中'],
  'B','all_ages','高校生以下無料で和太鼓と獅子舞を見られる','B B B A B B A A',
  ['年齢の制限はない','演奏と獅子舞を見る','年齢の指定はない','館内を自由に回れる','荒天時は中止あり','子どもは無料で大人は観覧料','申込の記載はない','展示と伝統芸能を一度に楽しめる'],
  '高校生以下は無料で和太鼓と獅子舞を見られる','大人の観覧料がかかる',
  extra=[{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'観覧料：一般1,000円、大学生500円'},{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'高校生以下および満18歳未満、満70歳以上の方は無料。'}])

E('yomiuriland-sheep','稲城市','yomiuriland.html','よみうりランド 羊のふれあい体験と新春太鼓','https://www.yomiuriland.com/event/syougatsu2027/',
  [J1],'羊ふれあい10:30〜15:40（各回）、太鼓13:00','よみうりランド ふれあい芝生広場・太陽の広場ステージ','ふれあいは無料（入園料が別途必要）','https://www.yomiuriland.com/wp/assets/data/sheep-1024x771.jpg',
  '未年にちなみ、羊とのふれあいやエサやりができる。参加には当日の整理券が必要。',['お正月','動物'],'屋外',False,'当日配布の時間指定整理券が必要。',
  ['羊とのふれあいや記念撮影、エサやり体験ができます。','2027年1月2日（土）・3日（日）','9:30よりふれあい芝生広場にて配布する時間指定整理券が必要です。'],
  'A','all_ages','羊にエサやりできる','B A A B B B B A',
  ['年齢の制限はない','羊とふれあえる','幅広い年齢が楽しめる','回ごとの時間指定','整理券の配布に並ぶ','入園料が必要','当日整理券が必要','親子で動物に触れられる'],
  '未年の正月に羊とふれあえる','整理券がなくなると参加できない')

E('sumida-shiryokan-hogaku','墨田区','sumida.html','資料館でお正月！邦楽演奏（尺八・箏）','https://www.city.sumida.lg.jp/sisetu_info/siryou/kyoudobunka/info/shinsyun07.html',
  one('102','2027-01-03'),'13:30〜14:30','すみだ郷土文化資料館（墨田区向島2-3-5）','入館料 個人100円（中学生以下は無料）','https://www.city.sumida.lg.jp/sisetu_info/siryou/kyoudobunka/info/shinsyun07.images/koto_s.jpeg',
  '新春にふさわしい尺八と箏の演奏会。中学生以下は入館無料。',['お正月','音楽'],'屋内',False,'事前申込は不要（先着25名、超える場合は立ち見）。',
  ['すみだ郷土文化資料館では、新春にふさわしい邦楽や伝統芸能の鑑賞会を開催します。','令和9年1月3日（日曜日） 午後1時30分から2時30分まで','事前申込みは不要です。定員を超えた場合は立ち見となります。','中学生以下と身体障害者手帳'],
  'B','all_ages','安価に和楽器の生演奏を聴ける','B B B B A A A B',
  ['年齢の制限はない','演奏を聴く','年齢の指定はない','1時間の公演','屋内','中学生以下無料・大人100円','申込不要','親子で和楽器に触れられる'],
  '中学生以下無料で和楽器を聴ける','1時間の鑑賞で体験は少ない')

E('kasai-suizokuen-shogatsu','江戸川区','kasai.html','葛西臨海水族園 水族園のお正月2027','https://www.tokyo-zoo.net/kasai/news/14307/index.html',
  [J1],'9:30〜17:00（催しにより異なる）','葛西臨海水族園','入園料の記載なし（このページ）','https://www.tokyo-zoo.net/image/14100_01.jpg',
  'ペンギンのお出迎え、観察シート配布（記念品あり）、寄席、3日は和太鼓の演奏と打つ体験がある。',['お正月','水族園'],'屋内・屋外',False,'申込の記載はない（観察シートは各日先着5,000部）。',
  ['葛西臨海水族園では、毎年恒例のお正月イベントをおこないます。','シートを持って、園内の生き物を観察してみましょう。','演奏のほか、太鼓を打つ体験ができます。','2027年1月2日（土）、3日（日）'],
  'A','child_program','観察シートで楽しめる','A A A A A unknown A A',
  ['家族向けの参加企画がある','観察シートと太鼓体験','幅広い年齢が楽しめる','自分のペースで回れる','園内は屋内が中心','このページに料金の記載はない','申込不要','親子で生き物を観察できる'],
  '観察シートと太鼓体験がある','入園料は水族園の公式案内で確認が必要')

E('inokashira-shogatsu','武蔵野市','inokashira.html','井の頭自然文化園 未年の新年イベント','https://www.tokyo-zoo.net/inokashira/news/14087/index.html',
  [J1],'9:30〜（催しにより異なる）','井の頭自然文化園 正門先広場ほか','入園料の記載なし（このページ）','https://www.tokyo-zoo.net/image/14087_02.jpg',
  'お正月の祝福芸能（2日）、園長と着ぐるみのお出迎え、動物おみくじ、干支クイズラリーがある。',['お正月','動物園'],'屋外',False,'申込の記載はない（おみくじは各日先着300名）。',
  ['当園では未年にぴったりの企画をご用意してみなさまのお越しをお待ちします。','新春にご来園いただいたみなさまを、園長と着ぐるみの動物がお出迎えします。','園内のスポットをめぐりながら、ヒツジや動物たちについて学んでみませんか？'],
  'A','child_program','クイズラリーで動物を学べる','A A A A B unknown A A',
  ['家族向けの参加企画がある','クイズラリーに参加できる','幅広い年齢が楽しめる','自分のペースで回れる','屋外で寒さに注意','このページに料金の記載はない','申込不要','親子で干支の動物を学べる'],
  '干支クイズラリーに参加できる','入園料は公式案内で確認が必要')

E('inokashira-eto-quiz','武蔵野市','inokashira.html','井の頭自然文化園 干支クイズラリー','https://www.tokyo-zoo.net/inokashira/news/14087/index.html',
  [D('109','2027-01-09','2027-01-11'),D('116','2027-01-16','2027-01-17')],'開園時間内','井の頭自然文化園','入園料の記載なし（このページ）','',
  '園内をめぐってヒツジや動物について学ぶクイズラリー。2/14まで開催。',['動物園','体験'],'屋外',False,'申込の記載はない。',
  ['2027年の干支はヒツジ（未）です。ヒツジの体つきなどの特徴にちなんだクイズラリーです。','2027年1月2日（土）～2月14日（日）','園内のスポットをめぐりながら、ヒツジや動物たちについて学んでみませんか？'],
  'A','child_program','クイズで動物を学べる','A A A A B unknown A A',
  ['家族向けの参加企画がある','クイズラリーに参加できる','幅広い年齢が楽しめる','自分のペースで回れる','屋外で寒さに注意','このページに料金の記載はない','申込不要','親子で干支の動物を学べる'],
  '園を歩きながら学べる','入園料は公式案内で確認が必要')

# ---- 1/9 ----
E('ota-boccia-experience','大田区','boccia.html','大森ボッチャまつり ボッチャ体験会','https://www.city.ota.tokyo.jp/event/event_sports/oomoriboccya.html',
  one('109','2027-01-11'),'13:30〜16:00（受付13:00から）','大森スポーツセンター メインアリーナ','無料','',
  '子どもから大人まで楽しめるボッチャの体験会。当日だれでも参加できる（交流大会は申込終了）。',['スポーツ','体験'],'屋内',False,'体験会は事前申込不要（大会の申込は終了）。',
  ['ボッチャは子どもから大人まで、障がいのあるなしに関わらず、すべての人が楽しめるスポーツで、パラリンピックの正式種目にもなっています。','当日は交流大会の他にボッチャ体験会も開催いたします。','事前申込不要ですので、当日どなたでもご参加いただけます。','令和9年1月11日（月曜日・祝日）13時30分から16時まで（受付は13時から）'],
  'A','all_ages','申込不要で親子で体験できる','B A A A A A A A',
  ['子どもから大人まで対象','ボッチャを体験できる','幅広い年齢が楽しめる','時間内に立ち寄れる','屋内','参加費は無料','体験会は申込不要','親子で一緒にできるスポーツ'],
  '申込不要・無料でだれでも体験できる','体験会の細かな内容は当日案内')

E('nogawa-plant-walk','三鷹市','nogawa.html','野川公園 植物観察会（1月）','https://musashinoparks.com/event/event-7395/',
  one('109','2027-01-11'),'11:00〜12:30（受付10:50から）','野川公園 自然観察センター正面入口前','無料','',
  '公園のボランティアの案内で、冬の植物から小さな春を探す観察会。雨天中止。',['自然','公園'],'屋外',True,'事前申込制・先着順（50名、12/8受付開始）。',
  ['野川公園 緑の愛護ボランティアの会による植物観察会です','12/8(火)より受付開始','50名（事前申込制・先着順）','1月11日(月)  11：00～12：30'],
  'B','unspecified','冬の公園で植物を観察できる','B A B B B A B B',
  ['子ども不可の記載はない','歩いて植物を観察する','年齢の指定はない','決まった時間に参加','屋外で寒さに注意','参加費は無料','事前申込が必要','親子で自然に親しめる'],
  '無料で専門のボランティアと観察できる','事前申込が必要')

E('musashino-place-puppet','武蔵野市','puppet.html','どっきんどようび人形劇「さるカニ合戦」ほか（武蔵野プレイス）','https://www.city.musashino.lg.jp/heiwa_bunka_sports/toshokan/event_toshokan/1055397.html',
  one('109','2027-01-09'),'14:30〜（開場14:15、約50分）','武蔵野プレイス 4階フォーラム','料金の記載なし','',
  '幼児・小学生と保護者向けの人形劇。事前申込不要で、当日先着100名。',['人形劇','図書館'],'屋内',False,'事前申込不要（当日先着100名）。',
  ['幼児・小学生とその保護者','演目：人形劇『さるカニ合戦』ほか（約50分）','100名（当日先着順）','事前申し込みは不要です。','令和9年1月9日（土曜日）'],
  'A','child_program','幼児から楽しめる人形劇','A B A B A unknown A A',
  ['幼児・小学生と保護者が対象','人形劇を見る','対象年齢に合った内容','約50分の公演','屋内の図書館施設','料金の記載はない','申込不要','親子で物語を楽しめる'],
  '申込不要で親子で人形劇を見られる','先着100名')

E('yomiuriland-illust-rally','稲城市','yomiuriland.html','よみうりランド お正月イラスト探しラリー','https://www.yomiuriland.com/event/syougatsu2027/',
  [D('109','2027-01-09','2027-01-11')],'開園〜16:00（用紙配布は15:00まで）','よみうりランド 太陽の広場 特設会場','参加無料（入園料が別途必要）','',
  '園内をめぐってお正月のイラストを探しながらクイズを解く周遊ラリー。正解するとお菓子がもらえる。',['お正月','遊園地'],'屋外',False,'申込の記載はない。荒天中止。',
  ['園内を歩きながらお正月にちなんだイラストに関わるクイズを解いていき、一つの答えを導き出す園内周遊型ラリー。','正解するとお菓子が貰えます。','2027年1月1日（金祝）～11日（月祝）'],
  'A','child_program','クイズでお菓子がもらえる','A A A A B B A A',
  ['家族で参加できる周遊ラリー','クイズに挑戦する','幅広い年齢が楽しめる','自分のペースで回れる','屋外で荒天中止','入園料が必要','申込不要','親子で協力して解ける'],
  '園内を歩きながら謎解きができる','入園料が必要')

# ---- 1/16 ----
E('ota-senzoku-birdwatching','大田区','senzoku.html','自然観察会 洗足池 冬のバードウォッチング','https://www.city.ota.tokyo.jp/seikatsu/sumaimachinami/kankyou/hogo/shizennkansatsukai.html',
  one('116','2027-01-17'),'10:00〜12:00','洗足池公園（集合：洗足池図書館 多目的室）','参加費の記載なし','https://www.city.ota.tokyo.jp/seikatsu/sumaimachinami/kankyou/hogo/shizennkansatsukai.images/kinkurohajiro.jpg',
  '池のまわりを歩きながら冬の水鳥の見分け方と生態を学ぶ観察会。小学生以下は保護者同伴。雨天時は室内講義。',['自然','体験'],'屋外',True,'超過時抽選（定員20名）。締切は12月24日必着（往復はがき・電子申請）。',
  ['冬の洗足池に集まる様々な鳥を観察してみましょう！','20名（定員を超えた場合は抽選）','令和８年12月24日（木曜日）必着','（注釈）小学生以下は保護者同伴','令和９年1月17日（日曜日）午前10時から正午'],
  'A','all_ages','親子で水鳥を観察できる','B A A B B unknown B A',
  ['小学生以下は保護者同伴で参加できる','歩いて鳥を観察する','小学生も参加できる','決まった時間に参加','屋外で寒さに注意','参加費の記載はない','抽選の申込が必要','親子で自然を学べる'],
  '身近な池で水鳥の見分け方を学べる','12/24締切の申込が必要')

E('tnm-noto-bunka','台東区','tnm.html','能登とつながる文化まつり（東京国立博物館）','https://www.tnm.jp/modules/r_event/index.php?controller=dtl&cid=5&id=11845',
  one('116','2027-01-16','2027-01-17'),'10:00〜16:30ごろ','東京国立博物館 平成館ほか','観覧料 一般1,000円・大学生500円（高校生以下・18歳未満は無料）。沈金体験は2,000円','',
  '能登の文化を伝える催し。公式プレスリリースでは輪島塗の沈金体験などが案内されている。',['博物館','文化'],'屋内・屋外',False,'事前申込不要（当日の観覧料が必要）。',
  ['当館において能登の文化の魅力を発信するとともに、令和6年能登半島地震および令和6年奥能登豪雨からの復興を応援するイベントを開催します。','2027年1月16日（土）・17日（日）'],
  'B','unspecified','能登の伝統文化に触れられる','B B B A A B A B',
  ['子ども不可の記載はない','体験や公演がある','年齢の指定はない','館内を自由に回れる','屋内中心','子どもは無料','申込不要','親子で能登の文化を知れる'],
  '高校生以下無料で能登の文化に触れられる','体験の参加費と内容は当日の案内を確認',
  extra=[{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'能登とつながる文化まつり※事前申込不要、ただし当日の観覧料が必要です'},{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'■輪島塗沈金体験参加費2,000円（税込）'},{'url':'https://www.tnm.jp/uploads/r_press/350.pdf','page':'l73_tnm.txt','q':'高校生以下および満18歳未満、満70歳以上の方は無料。'}])

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead73-20261213.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16')}
HELD = {
    'uminomori-new-year-wreath-20261227': '海の森学校 お正月リース作り（12/27）。定員に達し申込締切。',
    'tokyo-park-marche-christmas-20261219': 'TOKYO PARK MARCHE Christmas（12/19・20）。第三者サイトのみで公式本文を確認できない。',
    'gap-felt-workshop-202612': 'Gap フェルトワークショップ。会員限定。',
    'musashino-ecoresort-workshop-202701': 'むさしのエコreゾート 1月ワークショップ。日付等の詳細が外部ページのみで確認できない。',
    'sumida-stargazing-20270116': '墨田区の星空観察会（1/16）。区内在住等の限定。',
    'musashino-central-library-movie-20261226': '武蔵野中央図書館 映画会（12/26）。中高生・大人向け。',
    'ogi-lecture-20270117': '講演会（1/17）。大人向け。',
}
GENERATED = '2026-12-13T12:00:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-13にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-13にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-13 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-13 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead73_addition_20261121'] = {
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
        'run_id': 'lead73-addition-20261213', 'run_type': 'manual_verified_lead73_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-13', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 595, 'candidate_active_week_records': 595 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第199〜203回）で、公式・主催者の本文を確認して追加。'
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

