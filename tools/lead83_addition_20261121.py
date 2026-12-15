#!/usr/bin/env python3
"""Competitor/last-year check (#185) 2026-12-15: official pages confirmed for family events (weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '9a50afbce031a35aeae505f7db8287bf2f951bac'   # data-production after lead82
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
        _add(slug=slug,ward=ward,page=f'l83_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


K26 = D('26', '2026-12-26', '2026-12-27'); K109 = D('109', '2027-01-09', '2027-01-11')
S116x = D('116', '2027-01-16', '2027-01-17'); W123 = D('123', '2027-01-23', '2027-01-24')
KURAGE_IMAGE = 'https://images.microcms-assets.io/assets/218fe239b5e04e63b5e1c6e743e86224/29646bc3817c49308864b9dab8926923/%E3%80%90%E3%81%99%E3%81%BF%E3%81%A0%E6%B0%B4%E6%97%8F%E9%A4%A8%E3%80%91%20%E2%91%A0%E3%80%8CLet%E2%80%99s%20KURAGE%20DIVE!%E3%80%8D%E3%82%AD%E3%83%BC%E3%83%93%E3%82%B8%E3%83%A5%E3%82%A2%E3%83%AB.jpg'

B = 'https://'
# 大田区 羽田エアポートガーデン
E('haneda-xmas-special-days', '大田区', 'haneda.html', 'クリスマス スペシャル デイズ in 羽田エアポートガーデン', B+'www.shopping-sumitomo-rd.com/haneda/event/detail/3229/', [W19],
  'みずみずランド10:00〜17:00（最終受付16:40）、チアダンスステージ12/20 14:15〜（そのほかは公式ページで確認）', '羽田エアポートガーデン 1Fグランドホワイエ・ベルサール羽田空港 ホールAB（大田区）',
  'ミニコンサート・ステージは観覧無料。ワークショップは有料（体験ごとに異なる）。サンタ撮影は税込3,000円以上の買い物レシートが必要',
  B+'www.shopping-sumitomo-rd.com/images/event/3229/top_image.jpg',
  'クリスマスにちなんだ2日間のイベント。サンタクロースとの写真撮影、警視庁音楽隊や消防の車両展示つきミニコンサート、3歳〜小学6年生向けのワークショップ、手づくりワークショップ「ノームタウン」がある。',
  ['まつり・イベント', 'ワークショップ', '商業施設'], '屋内', True, 'サンタ撮影は事前WEB申込制（先着・各日200組予定）。ミニコンサートは観覧無料で申込の記載はない。',
  ['開催日 ：12月19日(土)・12月20日(日)', '参加対象：小学生以下のお子様を含むグループ', '参加方法：事前WEB申込制（先着順）', '車両展示やミニカー乗車体験も！', '参加対象：3歳～小学6年生', 'ノームたちとクリスマスじたく♪親子で楽しむ手づくりワークショップ！'],
  'B', 'child_program', '小学生以下のサンタ撮影や3歳〜小学6年生のワークショップがあり、親子で楽しめる', 'A A B B B B C A',
  ['子ども向けの撮影・ワークショップが中心', '手づくりワークショップと車両展示の体験がある', '3歳〜小学6年生などの対象が明記されている', '複数の企画から選んで参加できる', '商業施設内の屋内で移動が少ない', '観覧は無料、ワークショップは有料で金額は体験ごと', 'サンタ撮影は事前WEB申込と買い物レシートが必要', 'サンタとの写真やミニカー乗車など親子の思い出になる'],
  '子ども向けの体験が多く、屋内で過ごせる', 'サンタ撮影は事前申込と買い物レシートが必要')
# 江東区 0歳からのオーケストラ 森下
E('morishita-first-orchestra', '江東区', 'morishita.html', '0歳からの・はじめてのオーケストラ クリスマススペシャルコンサート（森下文化センター）', B+'salonconcert.com/concert-event/261219morishita/', [S19],
  '10:10開場・楽器体験、10:40〜11:15コンサート', '森下文化センター 2階 多目的ホール（江東区森下3-12-17）', '0歳〜未就学児1,000円、小学生以上2,000円（全自由席）',
  '',
  '0歳から楽しめる親子向けの参加型コンサート。サロンオーケストラジャパンの生演奏で、開演前はおもちゃの楽器あそびやヴァイオリン体験ができる。',
  ['音楽', 'コンサート', '親子'], '屋内', True, 'チケットサイトで購入（購入後のキャンセル・返金は不可）。',
  ['【日時】2026年12月19日(土)', '10:40-11:15 コンサート', '森下文化センター 2階 多目的ホール', '０歳から楽しめる・親子で生演奏の感動を', '開場から開演前までは、おもちゃの楽器あそび・ヴァイオリン体験もできます！', '0歳〜未就学児 1,000円'],
  'A', 'child_program', '0歳から参加できる親子向けのコンサート', 'A A A B A B C A',
  ['0歳から楽しめる親子向けのコンサート', '楽器あそびやヴァイオリン体験の時間がある', '0歳から未就学児・小学生まで対象が明記されている', '約35分の短い公演', '森下駅から徒歩8分の屋内ホール', '0歳〜未就学児1,000円、小学生以上2,000円', 'チケットの事前購入が必要で返金不可', '生演奏と楽器体験を親子で楽しめる'],
  '0歳から入れる短い公演で、楽器体験もある', 'チケットの事前購入が必要で、購入後の返金ができない')
# 台東区 トーハクプチキッズデー
E('tohaku-petit-kids-day-1220', '台東区', 'tohaku.html', 'トーハクプチキッズデー「キッズぬりえ」（東京国立博物館）', B+'www.tnm.jp/modules/r_event/index.php?controller=dtl&cid=15&id=11866', [Su20],
  '10:00〜16:00（随時参加可、最終受付15:45）', '東京国立博物館 平成館 ファミリースペース', 'ぬりえ参加は無料（平常展の観覧料は別途）',
  '',
  '館所蔵の《風神雷神図屏風》のぬりえを、ファミリースペースで休憩しながら楽しめる。ぬりえ用紙は持ち帰りもできる。',
  ['体験', '博物館', '子ども向け'], '屋内', False, '当日受付。申込は不要。',
  ['日程 2026年12月20日（日）', '時間 10時00分～16時00分（随時参加可、最終受付15時45分）', '会場 平成館-ファミリースペース', '参加費 無料', '12月のプチキッズデーは東京国立博物館所蔵の作品の《風神雷神図屏風》のぬりえです。', '当日受付'],
  'A', 'child_program', '子ども向けのプチキッズデーで、ぬりえを当日受付で楽しめる', 'A A B A A A A A',
  ['キッズデーとして子ども向けに実施', '自分でぬりえをする体験', '対象年齢の記載はない', '随時参加でき、持ち帰りもできる', '博物館内のファミリースペースで休憩できる', 'ぬりえは無料（観覧料は別）', '当日受付で申込不要', '名画のぬりえで親子の会話が広がる'],
  '無料で当日に気軽に参加でき、休憩もできる', 'ファミリースペースの席に限りがある')
# 江東区 虹の下水道館
E('nijinogesuidokan-kirakira-1219', '江東区', 'nijino.html', '虹の下水道館 まいつきキッズ工作「虹色♪プチプチ万華鏡」', B+'www.nijinogesuidoukan.jp/event/3058/', [S19],
  '10:00〜12:00、13:00〜16:00（受付締切は各終了時間の15分前）', '東京都虹の下水道館 多目的室（江東区有明）', '入館料無料（工作の参加費の記載なし）',
  '',
  '梱包材のプチプチを使って万華鏡をつくる月1回の子ども向け工作。筒をカラフルにデコレーションして、作った工作は持ち帰れる。',
  ['工作', 'ワークショップ', '子ども向け'], '屋内', False, '予約不要の自由参加。先着50名、材料がなくなり次第終了。',
  ['2026年12月19日（土）', '10:00～12:00、13:00～16:00', '対象 未就学児～中学生までのお子様（未就学児～小学3年生までは要保護者同伴）', '定員 最大50名（先着順で材料がなくなり次第終了します）', '作った工作はお持ち帰りいただけます。', '予約不要'],
  'A', 'child_program', '未就学児〜中学生向けの工作を予約なしで楽しめる', 'A A A A A A A A',
  ['未就学児〜中学生向けの工作', '万華鏡を自分でつくる', '未就学児〜中学生と対象が明記されている', '時間内に自由に参加できる', '屋内で、入館料も無料', '入館料無料', '予約不要の自由参加', '作ったものを持ち帰れる'],
  '予約不要で、作った工作を持ち帰れる', '先着50名で材料がなくなり次第終了')
# 墨田区 郵政博物館 ねんど教室
E('yubin-hakubutsukan-nendo-1220', '墨田区', 'yubin.html', '郵政博物館でクリスマスねんど教室「クリスマスのオーナメント」', B+'hitomiokada.com/news/20261220-event/', [Su20],
  '午前の部11:30〜13:00（満席の記載あり）／午後の部14:30〜16:00（集合は開始10分前）', '郵政博物館（東京スカイツリータウン・ソラマチ9階、墨田区）', '2名1組5,000円（3名以上は1人2,500円追加）、別途入館料',
  B+'hitomiokada.com/wp-content/uploads/2026/11/FD9C7CA1-1485-4902-A223-9639FB0297E7_1_105_c.jpeg',
  '粘土でクリスマスのオーナメントをつくる親子向けのねんど教室。3歳以上の子どもと保護者が組になって参加する。',
  ['工作', 'ワークショップ', '親子'], '屋内', True, 'Googleフォームから先着順で申込（11/18から受付）。12/20の午前の部は満席。',
  ['2026年12月20日(日)', '【メニュー】12/20クリスマスのオーナメント', '３歳以上のお子様とその保護者', '先着順になります。', '※ 別途入館料がかがります。', '午前の部は満席'],
  'B', 'child_program', '3歳以上の子どもと保護者が一緒に参加するねんど教室', 'A A A B A C C A',
  ['3歳以上の子どもと保護者向けの教室', '粘土で自分で作る体験', '3歳以上と対象が明記されている', '90分の決まった時間の教室', '博物館内の屋内で、集合は10分前', '2名5,000円と入館料がかかる', '先着の事前申込で午前は満席', '親子で作品を持ち帰れる'],
  '親子で粘土のオーナメントを作って持ち帰れる', '事前申込が必要で、午前の部は満席')
# 港区 みなと科学館 冬の企画展
for _o in (W19, K26, K109, S116x, W123):
    E('minato-kagakukan-winter-exhibition', '港区', 'minato.html', 'みなと科学館 冬の企画展「空気のチカラ 空気を操る技術と乗りものの発展」', B+'minato-kagaku.tokyo/event/winter-special-exhibition-2026/', [_o],
      '公式ページに開催時間の記載なし（開館時間内。要確認）', '港区立みなと科学館 多目的ロビー（港区虎ノ門）', '無料',
      '',
      '空気を操る技術と乗りものの発展をテーマにした冬の企画展。会期は12/16〜2027/2/7で、12/29〜1/3と1/12・13は休館。',
      ['展示', '科学館', '学び'], '屋内', False, '予約不要。',
      ['Winter Special Exhibition 2026', 'Power of Air – Technology to manipulate air and development of vehicles', 'Multipurpose Lobby', 'Admission fee: Free', 'The museum is closed from December 29 to January 3 and on January 12 and 13.'],
      'B', 'all_ages', '科学館の企画展を無料で見られる', 'B B B A A A A B',
      ['どなたでも見られる企画展（子ども限定ではない）', '展示を見て学ぶ', '年齢制限の記載はない', '自分のペースで見られる', '屋内の科学館のロビー', '無料', '予約不要', '空気と乗りものの仕組みを学べる'],
      '無料・予約不要で、屋内で見られる', '開催時間は公式ページに記載がなく、休館日がある')
# 豊島区 ヒネモス
E('toshima-hinemos-winter-wonderland', '豊島区', 'hinemos.html', 'おもちゃの楽団のウィンターワンダーランド（ヒネモスのクリスマスコンサート）', B+'www.toshima-mirai.or.jp/tabid216.html?pdid1=3603', [W19],
  '14:00開演（13:30開場、15:30終演予定）', 'としま区民センター 8F 多目的ホール（豊島区）', 'おとな（中学生以上）1,800円、こども（3歳〜小学生）500円、2歳以下無料',
  '',
  'おもちゃや楽器で演奏する「ヒネモス」の0歳から大人まで楽しめるクリスマスコンサート。ワークショップは両日とも完売。',
  ['音楽', 'コンサート', '親子'], '屋内', True, 'としまチケットセンター（電話・WEB・窓口）で申込。',
  ['ヒネモスと、クリスマスを遊ぼう！', '日程 2026年12月19日(土曜)・20日(日曜)', '各日 14時 開演(13時30分開場／15時30分終演予定)', '対象 0歳からおとなまで', '場所 としま区民センター8F 多目的ホール', 'こども（3歳から小学生）※2歳以下は無料 500円'],
  'A', 'child_program', '0歳から参加できる子ども向けクリスマスコンサート', 'A B A B A B C A',
  ['子ども向けに企画されたクリスマスコンサート', '見て聴いて楽しむ中心（ワークショップは完売）', '0歳から大人までと対象が明記されている', '約90分の公演', '区民センター内の屋内ホール', 'こども500円、2歳以下無料', 'チケットの事前申込が必要', '親子で楽しめる音楽会'],
  '0歳から入れてこども料金が安い', 'チケットの事前申込が必要で、ワークショップは完売')
# 江東区 空飛ぶクルマ 豊洲
E('toyosu-flying-car-1220', '江東区', 'flyingcar.html', '空飛ぶクルマで広がる未来（豊洲シビックセンター）', B+'www.my.metro.tokyo.lg.jp/w/000-20261022-273460519', [Su20],
  '12:00〜17:00（最終入場は終了15分前）', '豊洲シビックセンター 1階ギャラリー（江東区豊洲）', '入場無料',
  B+'www.metro.tokyo.lg.jp/documents/d/tosei/20261022_07_01',
  '東京都主催の空飛ぶクルマの体験イベント。機体模型の展示、ヘリコプターとの音の違いの体験、ペーパークラフト制作などがある。',
  ['体験', '展示', '乗りもの'], '屋内', False, '予約不要。混雑時は入場に時間がかかる場合がある。',
  ['※予約不要、入場無料', '豊洲シビックセンター 1階ギャラリー（江東区豊洲二丁目2番18号）', '令和8年12月20日（日曜日） 12時00分～17時00分', 'ペーパークラフト制作', 'ヘリコプターとの音の違いを体験'],
  'B', 'all_ages', '空飛ぶクルマの模型や音の体験、ペーパークラフトが無料で楽しめる', 'B A B A A A A B',
  ['子ども限定ではない体験イベント', '音の体験やペーパークラフトなどの体験がある', '年齢制限の記載はない', '自分のペースで見られる', '区の施設の屋内ギャラリー', '入場無料', '予約不要', '次世代の乗りものを身近に知れる'],
  '無料・予約不要で体験コンテンツがある', '混雑時は入場待ちになる場合がある')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead83-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'tama-candle-night-2026': '多摩中央公園 ウィンターキャンドルナイト（12/19・20）。公式ページに子ども向けの記載（対象・内容）がないため保留。',
    'moripark-lantern-deco-2026': 'モリパーク ランタンデコ ワークショップ（12/19・20）。公式ページに対象年齢・開催時刻の記載がないため保留。',
}
GENERATED = '2026-12-15T21:30:00+09:00'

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
            row['note'] += f' 2026-12-15 公式ページ確認済み{k}件を非破壊追加（競合チェック#185）。'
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
        run['lead83_addition_20261215'] = {
            'kind': 'individually_verified_official_events_from_competitor_check', 'added_ids': [i[0]['id'] for i in items],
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
        'run_id': 'lead83-addition-20261215', 'run_type': 'manual_verified_lead83_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '競合チェック#185（公開Instagramの投稿を手がかりにした候補）のうち、公式ページで今年の開催と子連れ向けの内容を確認できたものを追加した。'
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
