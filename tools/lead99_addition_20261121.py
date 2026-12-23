#!/usr/bin/env python3
"""2026-12-23 user-reported missing events (official pages; weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'e4af9a910ffe2f9f4aa7dbd9aa5db78a0f5456fc'   # data-production after lead98
CHECKED = '2026-12-23'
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
        _add(slug=slug,ward=ward,page=f'l99_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
# 2026-12-23 利用者報告の未掲載（運営者の利用者から「今回抽出できてなかったイベント」）を公式ページで確認して追加。
K26d = D('26', '2026-12-26'); K27d = D('26', '2026-12-27'); K26 = D('26', '2026-12-26', '2026-12-27')
J110 = D('109', '2027-01-10', '2027-01-11'); S116d = D('116', '2027-01-16'); Su124 = D('123', '2027-01-24')
IT = 'https://www.iterrace.jp/event/event_data.php?no='
IT_VENUE = 'アイテラス落合南長崎 2F Les Magasins（豊島区南長崎4-5-20、大江戸線落合南長崎駅直結）'
E('iterrace-shimekazari-1226', '豊島区', 'iterrace_shime.html', 'お洒落な しめ飾りづくり（アイテラス落合南長崎）', IT + '714', [K26d],
  '12:00〜（定員に達し次第終了）', IT_VENUE, '無料（当日のお買い上げレシート1,000円以上（合算可）で1家族1つ・先着100名）', 'https://www.iterrace.jp/images/event/e261226si_1.jpg?20261120152750',
  '年越しに向けて、お洒落なしめ飾りを手作りできる。講師は八の花さん。当日のお買い上げレシート1,000円以上で1家族1つ、先着100名。', ['工作', 'お正月'], '屋内', False,
  '予約不要の先着制（先着100名、定員に達し次第終了）。当日のお買い上げレシート1,000円以上（合算可）が必要。',
  ['12/26(土)お洒落な しめ飾り♪', 'お洒落な しめ飾りを手作りしませんか？', '★当日お買い上げレシート￥１,０００以上（合算可）につき、１家族１つ限定', '■会場：2F Les Magasins', '■時間：12:00～　※定員に達し次第終了'],
  'B', 'unspecified', '年越しのしめ飾りを家族で手作りできる',
  'C A A B A B B B', ['子ども向けとは書かれていない', 'しめ飾りを手作りする', '家族で参加できる（1家族1つ）', '12:00から定員に達するまで', '駅直結の商業施設の屋内', '当日1,000円以上の買い物のレシートが必要', '予約不要の先着100名', 'お正月の準備を家族でできる'],
  '駅直結の商業施設で、お正月のしめ飾りを家族で作れる', '当日1,000円以上の買い物が条件で、先着100名')
E('iterrace-yomo-felt-hitsuji-1227', '豊島区', 'iterrace_hitsuji.html', '羊毛フェルトでヒツジの壁掛けづくり（アイテラス落合南長崎）', IT + '750', [K27d],
  '12:00〜（定員に達し次第終了）', IT_VENUE, '無料（当日のお買い上げレシート1,000円以上（合算可）で1名・先着100名）', 'https://www.iterrace.jp/images/event/e261227fe_1.jpg?20261120152749',
  '来年の干支のひつじにちなみ、羊毛フェルトでヒツジの壁掛けを作る。講師は羊毛フェルト作家の渡辺泰子さん。当日のお買い上げレシート1,000円以上で1名、先着100名。', ['工作', 'お正月'], '屋内', False,
  '予約不要の先着制（先着100名、定員に達し次第終了）。当日のお買い上げレシート1,000円以上（合算可）が必要。',
  ['12/27(日)羊毛フェルトでヒツジの壁掛け', 'ヒツジの毛でヒツジを作ります', '羊毛フェルト作家の渡辺泰子さんをお招きします。', '★当日お買い上げレシート￥１,０００以上（合算可）で１名様', '■会場：2F Les Magasins', '■時間：12:00～　※定員に達し次第終了'],
  'B', 'unspecified', '来年の干支のヒツジを羊毛フェルトで作れる',
  'C A B B A B B B', ['子ども向けとは書かれていない', '羊毛フェルトで壁掛けを作る', '細かい作業で年齢により難しさが違う', '12:00から定員に達するまで', '駅直結の商業施設の屋内', '当日1,000円以上の買い物のレシートが必要', '予約不要の先着100名', '新年の飾りを親子で作れる'],
  '駅直結の商業施設で、干支の飾りを作れる', '当日1,000円以上の買い物が条件で、先着100名')
E('iterrace-fuwafuwa-0110', '豊島区', 'iterrace_fuwa.html', 'iTerraceふわふわ（アイテラス落合南長崎）', IT + '752', [J110],
  '11:00〜16:00', 'アイテラス落合南長崎 B2F Metro Walk（屋内、豊島区南長崎4-5-20）', '無料（当日のお買い上げレシート500円以上（合算可）で1名1回）', 'https://www.iterrace.jp/images/event/e270110fu_1.jpg?20261221170820',
  'アイテラスのキャラクター「アイちゃんとテラくん」のふわふわ遊具が屋内に登場する。対象は3歳から小学4年生まで。当日のお買い上げレシート500円以上で1名1回。', ['遊具', 'ふわふわ'], '屋内', False,
  '予約不要。当日のお買い上げレシート500円以上（合算可）で1名1回。',
  ['1/10(日)・11(月祝)iTerraceふわふわ登場！', '屋内開催！（ B2F Metro Walk ）', 'アイちゃんとテラくんの「ふわふわ」が登場！', '★当日お買い上げレシート￥５００以上（合算可）で１名様１回', '★対象３歳から小学４年生まで', '■会場：B2F Metro Walk', '■時間：11:00～16:00'],
  'B', 'child_program', '3歳から小学4年生向けのふわふわ遊具で遊べる',
  'A A A A A B A B', ['対象が3歳から小学4年生まで', 'ふわふわ遊具で体を動かして遊べる', '3歳から小学4年生までが対象', '11:00〜16:00の間に好きな時間に遊べる', '駅直結の商業施設の屋内', '当日500円以上の買い物のレシートで1回', '予約の記載がない', '幼児から小学生が遊べる'],
  '3歳から小学4年生向けで、屋内で好きな時間に遊べる', '当日500円以上の買い物のレシートが必要で、1回ごと')
E('iterrace-jumbo-dice-0116', '豊島区', 'iterrace_dice.html', 'ジャンボサイコロに挑戦！（アイテラス落合南長崎）', IT + '729', [S116d],
  '12:00〜17:00（景品がなくなり次第終了）', IT_VENUE, '無料（当日のお買い上げレシート1,000円以上（合算可）で1名1回）', 'https://www.iterrace.jp/images/event/e270116sa_1.jpg?20261221170819',
  '大きなサイコロを3回振り、出た目に応じてお菓子がもらえる。当日のお買い上げレシート1,000円以上で1名1回。', ['ゲーム'], '屋内', False,
  '予約不要。当日のお買い上げレシート1,000円以上（合算可）で1名1回。景品がなくなり次第終了。',
  ['1/16(土)ジャンボサイコロに挑戦！', '大きなサイコロを３回振って、出目に応じてお菓子をプレゼント！', '★当日お買い上げレシート￥１,０００以上（合算可）につき１名様１回', '■会場：2F Les Magasins', '■時間：12:00～17:00　※景品が無くなり次第終了'],
  'B', 'unspecified', '大きなサイコロを振ってお菓子がもらえるゲーム',
  'C A A A A B A B', ['子ども向けとは書かれていない', 'サイコロを振るゲーム', '年齢を問わない', '12:00〜17:00の間に参加できる', '駅直結の商業施設の屋内', '当日1,000円以上の買い物のレシートで1回', '予約の記載がない', '子どもが楽しめるゲーム'],
  '駅直結の商業施設で、短い時間で参加できる', '当日1,000円以上の買い物が条件で、景品がなくなり次第終了')
E('iterrace-shateki-0124', '豊島区', 'iterrace_shateki.html', '射的に挑戦！（アイテラス落合南長崎）', IT + '735', [Su124],
  '12:00〜17:00（景品がなくなり次第終了）', IT_VENUE, '無料（当日のお買い上げレシート1,000円以上（合算可）で1名1回）', 'https://www.iterrace.jp/images/event/e270124sy_1.jpg?20261221170819',
  '射的で倒したターゲットに応じてお菓子がもらえる。当日のお買い上げレシート1,000円以上で1名1回。', ['ゲーム', '縁日'], '屋内', False,
  '予約不要。当日のお買い上げレシート1,000円以上（合算可）で1名1回。景品がなくなり次第終了。',
  ['1/24(日)射的に挑戦！', '倒したターゲットに応じてお菓子をプレゼント！', '★当日お買い上げレシート￥１,０００以上（合算可）につき１名様１回', '■会場：2F Les Magasins', '■時間：12:00～17:00　※景品が無くなり次第終了'],
  'B', 'unspecified', '射的でお菓子がもらえるゲーム',
  'C A A A A B A B', ['子ども向けとは書かれていない', '射的のゲーム', '年齢を問わない', '12:00〜17:00の間に参加できる', '駅直結の商業施設の屋内', '当日1,000円以上の買い物のレシートで1回', '予約の記載がない', '子どもが楽しめる縁日のゲーム'],
  '駅直結の商業施設で、短い時間で参加できる', '当日1,000円以上の買い物が条件で、景品がなくなり次第終了')
E('miyashita-park-adidas-ekiden-0ku', '渋谷区', 'ekiden.html', 'adidas EKIDEN 0区（MIYASHITA PARK）', 'https://www.miyashita-park.tokyo/schedule/?p=3077', [K26],
  '11:00〜21:00（12/31のみ18:00まで）', 'MIYASHITA PARK South 2F 吹き抜け広場・ウェルカムテラス、North 2F 中央スペース・テラススペースほか（渋谷区神宮前6-20-10）', '料金の記載なし', 'https://www.miyashita-park.tokyo/media/2026/12/名称未設定のデザイン-2.png',
  '駅伝に挑む選手たちの軌跡を、約1,000枚の写真や選手・監督の言葉、シューズやウェア、タスキなどの展示で体感できる期間限定イベント。12/26〜31開催。', ['展示', 'スポーツ'], '屋内', None,
  '予約の記載はない。',
  ['2026年12月26日(土) ～ 2026年12月31日(木)', '※12月31日(木)のみ11:00～18:00となります。', '会場South 2F 吹き抜け広場、ウェルカムテラス', '駅伝に挑む選手たちがスタートラインに立つまでに積み重ねてきた時間を空間全体で知り、体感することができる期間限定イベントです。', '約 1,000 枚もの写真や、選手・監督自身の言葉、彼らの日々の練習やレースを支えてきたシューズやウェア、タスキなど'],
  'B', 'unspecified', '正月の駅伝を前に、選手の写真や道具の展示を家族で見られる',
  'C C A A B unknown A B', ['子ども向けとは書かれていない', '展示を見る', '年齢を問わない', '11:00〜21:00の間に自由に見られる', '商業施設の吹き抜け広場やテラスでの展示で、混雑の程度は書かれていない', '料金の記載がない', '予約の記載がない', '駅伝の舞台裏を家族で見られる'],
  '11:00〜21:00の好きな時間に駅伝の展示を見られる', '子ども向けとは書かれておらず、料金の記載がない', child=False)
E('nakano-oyako-owarai-live-1227', '中野区', 'nakalab.html', '親子で一緒にお笑いライブを観に行こう！（なかのZERO 小ホール）', 'https://www.naka-lab.jp/events/ee28528b-4550-4462-96f6-56f16b0cf5bf', [K27d],
  '開場18:30・開演19:00', 'なかのZERO 小ホール（中野区）', '子ども（未就学児〜小・中学生）500円、高校生以上・大人1,000円',
  'https://static.wixstatic.com/media/565307_d2da460ce8264183be2dfee81a3872fc~mv2.jpg/v1/fill/w_1241,h_1755,al_c,q_90/%E4%B8%AD%E9%87%8E%E5%8C%BA%20%E8%A6%AA%E5%AD%90%E3%81%A7%E4%B8%80%E7%B7%92%E3%81%AB%E3%81%8A%E7%AC%91%E3%81%84%E3%83%A9%E3%82%A4%E3%83%96%E3%82%92%E8%A6%B3%E3%81%AB%E8%A1%8C%E3%81%93%E3%81%86%EF%BC%81.jpg',
  '劇場で漫才やコントを親子で楽しめるお笑いライブ。舞台に上がって芸人さんと一緒に声を出す体験コーナーもある。対象は小学生・中学生とその保護者。', ['お笑い', '公演'], '屋内', True,
  'チケットサイトで事前申込（11/27 18:00受付開始）。売り切れかどうかは確認していない。',
  ['開催日時： 2026年12月27日（日）開場18:30　開演19:00', '会場： なかのZERO 小ホール', '対象： 小学生・中学生とその保護者', '・子ども（未就学児〜小・中学生）500円', '・高校生以上・大人：1,000円', '舞台に上がって芸人さんと一緒に声を出してみよう！', '※11/27(金)18:00よりご予約受付開始。'],
  'A', 'child_program', '小学生・中学生と保護者向けのお笑いライブ（子ども500円）',
  'A B A C B A B A', ['対象が小学生・中学生とその保護者', '観覧が中心で、舞台に上がる体験コーナーがある', '小学生・中学生が対象', '開演時刻が決まっている', '夜19時開演', '子ども500円、大人1,000円', 'チケットの事前申込が必要', '親子で生のお笑いを楽しめる'],
  '小学生・中学生向けで、子ども500円で劇場のお笑いを親子で見られる', '夜19時開演で、チケットの事前申込が必要')
E('suginami-imaginus-fuwafuwa-gym-winter', '杉並区', 'fuwa.html', 'IMAGINUS ふわふわジム「ウインター」', 'https://www.city.suginami.tokyo.jp/s113/event/29066.html', [K26],
  '9:30〜17:00（最終入場16:00）', '未来をつくる杉並サイエンスラボ IMAGINUS（杉並区高円寺北2丁目14番13号）', '小学生以下1,800円、中学生以上1,000円、3歳以下無料', 'https://www.city.suginami.tokyo.jp/images/29066/fuwafuwairuka.jpg',
  'IMAGINUSの体育館に大小さまざまなふわふわ遊具が集まる。どなたでも参加でき、小学2年生以下は保護者同伴。', ['遊び場', '体を動かす'], '屋内', False,
  '申込の記載はない。12月29日〜1月2日は休館。',
  ['2026年12月19日（土曜日）から2027年1月11日（月曜日）', '12月22日、12月29日～1月2日は休館', '小学2年生以下は保護者同伴', '1,800円（小学生以下）、1000円（中学生以上）、3歳以下無料'],
  'B', 'age_eligible', 'ふわふわ遊具で屋内で体を動かして遊べる',
  'B A A A A C A B', ['どなたでも参加でき、小学2年生以下は保護者同伴', 'ふわふわ遊具で遊べる', '年齢を問わない', '開館時間内に遊べる', '屋内の体育館', '小学生以下1,800円', '申込の記載がない', '冬に屋内で体を動かせる'],
  '屋内でふわふわ遊具を使って体を動かせる', '小学生以下1,800円と料金がかかる')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead99-20261223.json' for w in ('2026-12-26', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'tobu-ikebukuro-tomica-plarail-9440': '東武百貨店 池袋店 トミカ・プラレールのイベント（利用者報告#1）。公式ページがこの環境・GitHub Actions・別の読み取り方法のいずれからも接続できず（接続切断・時間切れ・503）、主催者名義のプレスリリースも見つからない。日付・会場・料金を公式で確認できない。',
    'tobu-ikebukuro-fuyuyasumi-ennichi-9463': '東武百貨店 池袋店 冬休み縁日（利用者報告#2）。同上、公式ページに接続できず、主催者名義のプレスリリースも見つからない。',
    'chikahaku-winter-event-2026': '地下鉄博物館 冬のイベント（利用者報告#18）。公式ページがこの環境・GitHub Actions・別の読み取り方法のいずれからも接続できず（接続切断・時間切れ・503）、主催者名義の発表も見つからない。',
    'iterrace-towel-present-0103': 'アイテラス落合南長崎 特製タオルの先着プレゼント（1/3・17）。3,000円以上の買い物の特典で、子ども向けの催しではない。',
    'iterrace-cap-de-eco-0131': 'アイテラス落合南長崎 キャップdeECO＆キャップde Billiards（1/31）。掲載の6週（1/23の週まで）の外。窓送りで1/30の週が入ったときに登録する。',
}
GENERATED = '2026-12-23T20:00:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-23に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-23利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-23にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-23利用者承認）。'
    return '公式ページ（2026-12-23にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-23 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-23 公式ページ確認済み{k}件を非破壊追加（毎日更新）。'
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
        run['lead99_addition_20261223'] = {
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
        'run_id': 'lead99-addition-20261223', 'run_type': 'manual_verified_lead99_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-23', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '利用者から報告された未掲載のイベントのうち、公式ページで確認できた8行事（アイテラス落合南長崎5件、adidas EKIDEN 0区、親子お笑いライブ、IMAGINUSふわふわジムの12/26・27）を追加した。東武百貨店池袋店2件と地下鉄博物館は公式ページに接続できず保留。',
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
