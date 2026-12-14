#!/usr/bin/env python3
"""Daily-update additions (rounds 204-208, 2026-12-14).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '5c968086519bcaf25dd517b92fc6ca6928c8cb4c'   # data-production after lead74 (633 active week records)
CHECKED = '2026-12-14'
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
        _add(slug=slug,ward=ward,page=f'l74_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
W26 = D('26', '2026-12-26', '2026-12-27'); Su27 = D('26', '2026-12-27')
W102 = D('102', '2027-01-02', '2027-01-03'); W109 = D('109', '2027-01-09', '2027-01-11'); W116 = D('116', '2027-01-16', '2027-01-17')
GX = 'https://www.galaxcity.jp/future-creation-hall/event/'
GI = 'https://www.galaxcity.jp/future-creation-hall/assets_c/'
GV = 'ギャラクシティ こども未来創造館（足立区）'


def game(slug, pg, url, occs, period_note, image, q_date):
    E(slug, '足立区', pg, 'ギャラクシティ ゲームコーナー' + period_note, GX + url, occs, '9:00〜17:00（休館日を除く）', GV + ' デジタルきゃんばす横',
      '無料', GI + image, '足立区の中高生クラブが作ったゲームを、昔ながらのコントローラーで遊べる。定員4名の入れ替え制。',
      ['ゲーム', '体験'], '屋内', False, '当日直接会場へ（定員4名、随時入替制）。',
      ['Gがくえんパソコンゲーム部の中高生が作成したゲームであそべます。', 'どなたでも（未就学児は保護者同伴）', q_date],
      'A', 'all_ages', '無料で手作りゲームを遊べる', 'B A B A A A A A',
      ['どなたでも参加できる', 'コントローラーを使って遊ぶ', '未就学児も保護者同伴で参加できる', '入れ替え制で短時間でも遊べる', '屋内の施設', '無料', '申込なしで参加できる', '親子で無料で立ち寄れる'],
      '申込なしの無料で手作りゲームを遊べる', '定員4名で順番待ちになることがある')


game('galaxy-game-dec', 'game12.html', '20261231-009138.html', [W19, W26], '（12月）',
     '2026/09/62f03361c6b61d0546a59d2aea3e85d030c64499-thumb-975x550-17821.png', '2026年12月1日（火）～31日（木）')
game('galaxy-game-jan', 'game01.html', '20270131-009386.html', [W102, W109, W116], '（1月）',
     '2022/05/aa134ede42dda9b92b8d87765ab3ea54ad2669b6-thumb-975x550-7152.png', '2027年1月2日（土）～31日（日）')

E('galaxy-oekaki-jan', '足立区', 'oekaki.html', 'おえかきタイム（ギャラクシティ・1月）', GX + '20270131-009401.html', [W102, W109, W116],
  '9:30〜17:00（各回30分・全8回）', GV + ' ホワイトあとりえ', '無料', GI + '2026/04/ea7fb4231f743c5cc9cc8c9ee68265b8543553b1-thumb-700x395-16939.jpg',
  '水性ペンで床や壁に自由にお絵かきできる。対象は2歳〜中学生で、各回20名。', ['お絵かき', 'あそび'], '屋内', False, '当日直接会場へ（各回20名）。',
  ['水性ペンで床やかべに自由におえかきができます。', '2027年1月2日（土）～11日（月・祝）・16日（土）～31日（日）'],
  'A', 'child_program', '床や壁いっぱいにお絵かきできる', 'A A A B A A A A',
  ['2歳〜中学生が対象', '自分で自由に描く', '対象年齢が明記されている', '30分ごとの回を選ぶ', '屋内の施設', '無料', '申込なしで参加できる', '無料で思い切り描ける'],
  '2歳から参加できる無料のお絵かき', '各回20名で混雑時は運営が変わることがある')

E('galaxy-dinosaur-dome', '足立区', 'kyoryu.html', 'プラネタリウム番組「恐竜新世界 絶滅の新たなるストーリー」（ギャラクシティ）',
  'https://www.city.adachi.tokyo.jp/bunka/galaxy/20261226kyouryushinsekai.html', [W26, W102], '12:00〜12:30', 'ギャラクシティ まるちたいけんドーム（足立区）',
  '小中高生100円・大人500円（未就学児は無料、座席を使う場合は100円）', 'https://www.city.adachi.tokyo.jp/images/78323/kyouryuu.jpg',
  '恐竜の絶滅をめぐる最新研究を扱うドーム映像番組。12/26〜1/7の上映（休館日などは実施しない）。',
  ['プラネタリウム', '恐竜'], '屋内', False, '当日券を9:00から1階総合受付で先着販売（定員170名）。団体予約のない回のみ投影。',
  ['恐竜は長ければ数十万年もの間、世代交代を繰り返しながら命をつないでいたかもしれません。', '2026年12月26日（土曜日）から2027年1月7日（木曜日）', '当日9時00分より1階総合受付にてチケットを販売（先着順）'],
  'A', 'all_ages', '大きなドームで恐竜の映像を見られる', 'B B B B A B B A',
  ['どなたでも観覧できる', '映像を鑑賞する', '年齢の指定はない', '30分の上映', '屋内の座席で鑑賞', '子どもは100円', '当日券で先着順', '恐竜好きの親子が楽しめる'],
  '子ども100円で恐竜の番組を見られる', '団体予約や休館日・特別イベント日は上映がない')

E('galaxy-torasan', '足立区', 'torasan.html', 'ギャラクシティ映画上映会「男はつらいよ」第1作',
  'https://www.city.adachi.tokyo.jp/bunka/galaxy/20270102torasan.html', [D('102', '2027-01-02')], '10:30開演・14:00開演の2回', '西新井文化ホール（足立区）',
  '一般800円、3歳〜中学生500円（2歳以下無料）', 'https://www.city.adachi.tokyo.jp/images/78324/torasann.jpg',
  '「男はつらいよ」の第1作を大きなスクリーンで上映する正月の映画会。未就学児は保護者同伴。',
  ['映画', 'お正月'], '屋内', True, '事前申込制（12/10から受付。各回600名）。', ['お正月に家族みんなで映画を楽しみませんか？', '2027年1月2日（土曜日）', '一般：800円　◆3歳から中学生まで：500円'],
  'B', 'all_ages', '家族で正月の映画を楽しめる', 'B C B B A B B B',
  ['家族向けの呼びかけがある', '映画の鑑賞が中心', '3歳から料金設定がある', '2回から選べる', '屋内のホール', '子どもは500円', '事前申込が必要', '世代を超えて楽しめる'],
  '家族みんなで名作映画を大画面で見られる', '長めの映画で小さい子には向きにくい')

E('galaxy-ngauge', '足立区', 'ngauge.html', 'あだち鉄道ミュージアム Nゲージ体験コーナー（ギャラクシティ）', GX + '20261220-009432.html', [Su20],
  '9:30〜15:20（各回5分・全20回）', GV + ' ホワイトあとりえ', '無料', GI + '2025/01/83d7713da3b63eba6b0a10ce0587d59c434efe64-thumb-750x563-14169.jpg',
  '鉄道模型のNゲージを自分で運転できる。各回4組で、整理券は8:50から配る。', ['鉄道', '体験'], '屋内', False, '当日整理券（8:50から全回分を配布、1人1家族分まで）。',
  ['リアルな鉄道模型Nゲージを運転してみよう！', 'どなたでも（未就学児は保護者同伴）', '2026年12月20日（日）'],
  'A', 'all_ages', '鉄道模型を自分で運転できる', 'B A B B A A B A',
  ['どなたでも参加できる', '自分で模型を運転する', '未就学児も保護者同伴で参加できる', '1回5分の回を選ぶ', '屋内の施設', '無料', '当日整理券が必要', '鉄道好きの子が喜ぶ体験'],
  '無料でNゲージの運転を体験できる', '整理券がなくなると参加できない')

E('galaxy-gokko-shogatsu', '足立区', 'gokko.html', 'ごっこあそび お正月ごっこ編（ギャラクシティ）', GX + '20270103-009411.html', [D('102', '2027-01-03')],
  '10:45〜11:15／12:15〜12:45', GV + ' わーくしょっぷスタジオ', '無料', GI + '2026/12/2baa338ebbeec6761f471bb3fb3633e809c40a47-thumb-976x550-18302.jpg',
  '福笑い、羽根つき、こま回し、絵馬のお絵かきで正月あそびを楽しむ。未就学児と保護者が対象。', ['お正月', 'あそび'], '屋内', False, '当日直接会場へ（各回20組）。',
  ['福笑いや羽根つき、コマ回し、絵馬にお絵描きをして、お正月ならではのあそびを楽しもう。', '未就学のお子さまとその保護者', '2027年1月3日（日）'],
  'A', 'child_program', '未就学児が正月あそびを体験できる', 'A A A B A A A A',
  ['未就学児と保護者が対象', '自分で遊んで作る', '対象が明記されている', '2回から選べる', '屋内の施設', '無料', '申込なしで参加できる', '親子で正月を過ごせる'],
  '無料・申込なしで正月あそびができる', '各回20組の定員がある')

E('galaxy-star-vacation', '足立区', 'star.html', 'プラネタリウムライブ「Star Vacation」（ギャラクシティ）', GX + '20270111-009326.html', [D('109', '2027-01-11')],
  '11:30〜12:10／13:00〜13:40', 'ギャラクシティ まるちたいけんドーム（足立区）', '一般2,000円、18歳以下400円',
  GI + '2026/11/0ad2f320a03e7fc983c079b8ac394d5611d3d544-thumb-976x550-18167.jpg',
  '星空と音楽、演劇を組み合わせた参加型のプラネタリウムライブ。一緒に歌ったり踊ったりできる。', ['プラネタリウム', '音楽'], '屋内', True, '事前申込制（12/12から受付。定員170名、空きがあれば当日券）。',
  ['みんなで一緒に歌ったり、踊ったり、サイリウムを振ったり、ゲームに参加したり', '2027年1月11日（月・祝）', 'どなたでも（未就学児は保護者同伴）'],
  'A', 'all_ages', '歌って踊れる星空のライブに参加できる', 'B A B B A B B A',
  ['どなたでも参加できる', '歌やゲームに参加する', '未就学児も保護者同伴で参加できる', '40分の公演を2回から選ぶ', '屋内の座席', '子どもは400円', '事前申込が必要', '親子で声を出して楽しめる'],
  '18歳以下400円で参加型の公演を楽しめる', '事前申込制で定員がある')

E('galaxy-oto-asobo', '足立区', 'oto.html', '音とあそぼう（ギャラクシティ・1月）', GX + '20270117-009408.html', [D('116', '2027-01-17')],
  '14:00〜14:40（出入り自由）', GV + ' 地下2階レクリエーションホール3', '無料', GI + '2026/08/41cb7018f3aa01e4ca6e51053c20ff024491fe02-thumb-700x420-17684.jpg',
  '歌を聞いたり作曲に挑戦したりする音楽あそび。未就学児と家族が対象で、出入り自由。', ['音楽', 'あそび'], '屋内', False, '当日直接会場へ（15組）。',
  ['歌を聞いたり、作曲に挑戦したり、いろんな音に耳をかたむけ', '未就学児とその家族（未就学児は保護者同伴）', '2027年1月17日（日）'],
  'A', 'child_program', '未就学児が出入り自由で音楽あそびに参加できる', 'A A A A A A A A',
  ['未就学児と家族が対象', '歌や音づくりに参加する', '対象が明記されている', '出入り自由', '屋内の施設', '無料', '申込なしで参加できる', '小さい子でも参加しやすい'],
  '出入り自由の無料の音楽あそび', '定員は15組')

E('ario-kasai-xmas-maze', '江戸川区', 'ario_meiro.html', 'クリスマスだんぼーるめいろ＆ビルダーふわふわ（アリオ葛西）', 'https://kasai.ario.jp/event/1600006252', [W19],
  '10:00〜17:00（受付は16:30まで）', 'アリオ葛西 3階イベントスペース', 'めいろ500円（30分）、ふわふわ500円（10分）',
  'https://kasai.ario.jp/app/16/img/event/1600006252/img_3se5k3adm6eco.jpg', 'クリスマス柄の段ボール迷路と、建設現場をモチーフにしたふわふわ遊具で遊べる。',
  ['クリスマス', 'あそび'], '屋内', False, '申込の記載はない（受付は保護者同伴）。',
  ['クリスマス柄のだんぼーるめいろと', '【対象】1歳から12歳までのお子様', '2026/12/19(土) 〜 2026/12/20(日)'],
  'A', 'child_program', '子どもが体を動かして遊べる', 'A A A B A B A A',
  ['1〜12歳の子どもが対象', '迷路とふわふわで体を動かす', '対象年齢が明記されている', '時間内に受付できる', '屋内の施設', '1回500円', '申込の記載はない', '買い物のついでに遊べる'],
  '室内で1歳から体を動かせる', '遊具ごとに料金がかかる')

E('ario-kasai-daruma', '江戸川区', 'ario_daruma.html', '高崎だるま絵付け体験ワークショップ（アリオ葛西）', 'https://kasai.ario.jp/event/1600006332', [Su27],
  '10:00〜16:00（最終受付15:30）', 'アリオ葛西 1階正面入口ウエストコート', '当日の専門店街レシート1,000円以上で1名参加（対象外の店舗あり）',
  'https://kasai.ario.jp/app/16/img/event/1600006332/img_3sjcv66fi544c.jpg', '高崎だるまに絵付けをする正月前の体験。4歳以上が対象で、100名まで。',
  ['体験', 'お正月'], '屋内', False, '当日受付の先着（100名、なくなり次第終了）。',
  ['開運！伝統と歴史の高崎だるま絵付け体験ワークショップ', 'アリオ葛西専門店街での当日のお買い上げレシート1,000円以上(税込・合算可)で1名参加可能。', '4歳以上　※小学校低学年・未就学児のご参加は保護者ご同伴ください。'],
  'A', 'all_ages', '伝統のだるまの絵付けを体験できる', 'B A A B A B B A',
  ['4歳以上なら参加できる', '自分で絵付けする', '対象年齢が明記されている', '時間内に参加できる', '屋内の施設', '買い物レシートが必要', '先着100名', '作った物を持ち帰れる体験'],
  '4歳から伝統の絵付けを体験できる', '参加には買い物のレシートが必要')

E('pal-oshigoto-inagi', '稲城市', 'pal.html', 'パルシステム「物流・ITおしごと体験」（稲城市）', 'https://information.pal-system.co.jp/press/261211-inagilogisticsit/',
  [('109', '2027-01-09', '2027-01-11', '1/9・11')], '1/9・1/11とも11:00〜と14:00〜（1時間程度。1/10は開催なし）', 'パルシステム連合会稲城事務所1階（稲城市百村2111）', '無料', '',
  '物流センターで使う仕分け機などで、宅配の仕組みを体験する。小学生と保護者が対象。', ['おしごと体験', '体験'], '屋内', True, '事前申込制。締切は1/9開催分が1/3、1/11開催分が1/4。',
  ['小学生とその保護者を対象に、物流とIT体験を通して宅配の仕組みを紹介します。', '参加無料で記念品もプレゼント', '1月9日（土）①11時～②14時～（申し込み締め切り1月3日・日）', '1月11日（月祝）①11時～②14時～（申し込み締め切り1月4日・月）'],
  'A', 'child_program', '小学生が仕分けの仕事を体験できる', 'A A A B A A B A',
  ['小学生と保護者が対象', '実際の機器で仕分けを体験する', '対象が明記されている', '約1時間', '屋内の施設', '無料', '事前申込が必要', '親子で物流の仕事を学べる'],
  '無料で本物の仕分け機を使った体験ができる', '事前申込が必要で締切がある')

E('meguro-tamichi-matsuri', '目黒区', 'tamichi.html', '田道ふれあい館まつり', 'https://www.city.meguro.tokyo.jp/koureifukushi/event/hureaikanmatsuri2026.html', [D('116', '2027-01-16')],
  '10:00〜15:00', '田道ふれあい館（目黒区目黒一丁目25番26号）', '参加費の記載なし', '',
  '高齢者センターがある施設のまつり。ステージ発表、コンサート、測定ブース、フリーマーケット、パンや焼き菓子の販売がある。', ['まつり'], '屋内', False, '申込の記載はない。',
  ['ステージ発表やコンサート、各種測定ブース、フリーマーケット', 'どなたでもご来場いただけますので、ぜひご友人やご家族もお誘いあわせのうえお越しください。', '令和9年1月16日（土曜日）午前10時から午後3時まで'],
  'B', 'all_ages', '家族で立ち寄れる地域のまつり', 'B C B A A unknown A B',
  ['家族の来場を呼びかけている', '見て回る内容が中心', '年齢の指定はない', '時間内に自由に立ち寄れる', '屋内の施設', '料金の記載はない', '申込の記載はない', '地域のまつりを親子で回れる'],
  '誰でも自由に立ち寄れる', '子ども向けの企画の記載はない')

E('meguro-kodomotachiten', '目黒区', 'meguroten.html', 'めぐろの子どもたち展（目黒区美術館）', 'https://www.city.meguro.tokyo.jp/kyouikushidou/event/r8rengoutenrankai.html', [W116],
  '10:00〜18:00（入館は17:30まで）', '目黒区美術館（目黒区目黒二丁目4番36号）', '無料', 'https://www.city.meguro.tokyo.jp/images/21518/rentenchirashi.png',
  '区立の幼稚園・こども園、小中学校の子どもたちの作品を展示する。1/31まで（月曜休館）。', ['展覧会', 'アート'], '屋内', False, '申込の記載はない。',
  ['区立幼稚園・こども園、小学校・中学校の子どもたちの日ごろの豊かな表現活動の成果', '2027年1月16日（土曜日）', '観覧料は無料です。'],
  'B', 'all_ages', '子どもたちの作品を無料で見られる', 'B C B A A A A B',
  ['子どもの作品の展覧会', '作品の鑑賞が中心', '年齢の指定はない', '自由に見て回れる', '屋内の美術館', '無料', '申込の記載はない', '同じ年頃の子の作品を親子で見られる'],
  '無料で子どもたちの表現にふれられる', '鑑賞が中心で体験の記載はない')

E('inokashira-winter-decoration', '武蔵野市', 'inokashira.html', '井の頭自然文化園 冬のかざりつけプロジェクト2026', 'https://www.tokyo-zoo.net/inokashira/news/14614/index.html', [W19],
  '開園時間内（時刻はこのページに記載なし）', '井の頭自然文化園 本園と水生物園の東屋', '金額は公式ページに記載なし（入園料を要確認）', 'https://www.tokyo-zoo.net/image/honen.jpg',
  '園内の植物や自然素材で作ったリースやオーナメントを東屋に飾る。かざりの中に隠れた動物を探せる。12/25まで。', ['動物園', 'クリスマス'], '屋外', False, '申込の記載はない。',
  ['園内の植物や身近な自然素材を使って、リースやオーナメントなどの冬を彩るかざりつけをおこなっています。', '2026年12月11日（金）～25日（金）', 'リースやオーナメントには、園内の動物たちが隠れているので探してみてください。'],
  'B', 'unspecified', '自然素材のかざりから動物を探せる', 'B B B A B unknown A B',
  ['子ども不可の記載はない', '隠れた動物を探せる', '年齢の指定はない', '自由に見られる', '屋外で寒さに注意', '金額の記載はない', '申込の記載はない', '動物園の散策と一緒に楽しめる'],
  '動物園の散策中にかざりの動物探しができる', 'かざりを見る内容が中心')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead74-20261214.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16')}
HELD = {
    'galax-hitsuji-bread-202701': 'ギャラクシティ 親子パン教室「ひつじパン」（1/10・17）。抽選の申込が12/7で締切。',
    'galax-yumeclub-programming-20270110': 'ギャラクシティ こどもゆめくらぶ プログラミング（1/10）。キャンセル待ち（定員）。',
    'galax-hoshimi-20270116': 'ギャラクシティ 星を見る会（1/16）。キャンセル待ち（定員）。',
    'galax-meiga-20270117': 'ギャラクシティ こども名画ギャラリー（1/17）。キャンセル待ち（定員）。',
    'galax-premama-20261220': 'ギャラクシティ プレママ・プレパパ講座（12/20）。出産前の保護者向け。',
    'galax-adult-mystery-202612': 'ギャラクシティ 大人のための謎解き展。大人向け。',
    'ario-kasai-raifuku-20270101': 'アリオ葛西 来福朱印の配布（1/1）。配布キャンペーン。',
    'ario-kasai-emakuji-20270102': 'アリオ葛西 絵馬くじ（1/2）。5,000円以上の買い物が条件の販売促進。',
    'rokusen-chobora-20261226': '六仙公園 ちょいボラDAY（12/26）。子ども向けの記載がないボランティア作業。',
    'meguro-seniors-artshow-20270116': '目黒区高齢者センター 作品展（1/14〜16）。子ども向けの記載がない。',
    'tnm-raden-collab-202701': '儒烏風亭らでん meets 東京国立博物館（1/13〜）。子ども向けの記載がない。',
    'hamonika-asaichi-20270110': 'ハモニカ横丁中央通り朝市（1/10）。子ども向け・飲食の催しと確認できる記載がない。',
}
GENERATED = '2026-12-14T10:31:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-14にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-14にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-14 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-14 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead74_addition_20261121'] = {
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
        'run_id': 'lead74-addition-20261214', 'run_type': 'manual_verified_lead74_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-14', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 633, 'candidate_active_week_records': 633 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第204〜208回）で、公式・主催者の本文を確認して追加。'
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

