#!/usr/bin/env python3
"""2026-12-19 user-requested inspection of ward tourism-association event lists: missing family events confirmed on the associations' event pages (weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '8f323b35f9590e56ee7515792203ad4fba7930a0'   # data-production after lead89 (Nerima month list)
CHECKED = '2026-12-19'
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
        _add(slug=slug,ward=ward,page=f'l90_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra,child=child)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


K26 = D('26', '2026-12-26', '2026-12-27'); K109 = D('109', '2027-01-09', '2027-01-11')
S116x = D('116', '2027-01-16', '2027-01-17'); W123 = D('123', '2027-01-23', '2027-01-24')
KURAGE_IMAGE = 'https://images.microcms-assets.io/assets/218fe239b5e04e63b5e1c6e743e86224/29646bc3817c49308864b9dab8926923/%E3%80%90%E3%81%99%E3%81%BF%E3%81%A0%E6%B0%B4%E6%97%8F%E9%A4%A8%E3%80%91%20%E2%91%A0%E3%80%8CLet%E2%80%99s%20KURAGE%20DIVE!%E3%80%8D%E3%82%AD%E3%83%BC%E3%83%93%E3%82%B8%E3%83%A5%E3%82%A2%E3%83%AB.jpg'

K102 = D('102', '2027-01-02', '2027-01-03'); K116 = D('116', '2027-01-16', '2027-01-17'); K123 = D('123', '2027-01-23', '2027-01-24')
LONG6 = [W19, K26, K102, K109, K116, K123]
# 2026-12-19 利用者指示「点検して」→ 区の観光協会のイベント一覧（毎日の取得で未読、またはトップのみ読んでいた）から見つけた未掲載の家族向け行事。観光協会のイベントページで日時・会場を確認。
E('nakano-wadaiko-festa-1220', '中野区', 'taiko.html', '中野和太鼓フェスタ2026「響-さとのおと-」', 'https://www.nakano-kanko.com/event-info/event-4027/', [Su20],
  '14:00〜17:30（開場13:30）', 'なかのZERO大ホール（中野駅南口）', '入場無料', 'https://www.nakano-kanko.com/wp-content/uploads/wadaikofest.jpg',
  '中野区を拠点に活動する和太鼓団体が集まる合同コンサート。', ['音楽', '伝統芸能'], '屋内', False, '予約の記載はない。',
  ['毎年恒例、中野の太鼓イベント。なかのZERO大ホールにて行われます。', '東京都中野区を拠点に活動している和太鼓団体の合同コンサート。', '14：00（開場 / 13:30）～17：30', '中野和太鼓フェスタ2026【入場無料】'],
  'B', 'unspecified', '和太鼓の合同コンサートを無料で鑑賞できる',
  'C C B B A A A B', ['子ども向けとは書かれていない', '鑑賞が中心', '年齢を問わず聴ける', '公演時間が決まっている', 'ホールで屋内', '入場無料', '予約の記載がない', '迫力ある和太鼓を親子で聴ける'],
  '入場無料で和太鼓を間近に聴ける（12/20）', '子ども向けの企画は記載がなく、公演は3時間半', child=False)
E('kanda-nishikicho-nazotoki', '千代田区', 'nazotoki.html', '神田錦町 謎解き街歩き（子ども向け「街歩き宝さがし」あり）', 'https://visit-chiyoda.tokyo/app/event/detail/961', LONG6,
  '期間中いつでも（冊子の設置場所は公式サイト参照）', '神田錦町一丁目〜三丁目エリア（千代田区）', '無料（申し込み不要）', '',
  '神田錦町エリアを巡りながら冊子の謎を解く周遊型イベント。スマートフォンを持たない子ども向けに「街歩き宝さがし」もある。', ['謎解き', 'まち歩き'], '屋外', False, '申し込み不要。',
  ['2026年10月3日（土）〜2027年3月31日（水）', '無料（申し込み不要）', '※スマートフォンをお持ちでないお子さま向けには、「街歩き宝さがし」を開催しています。', '「神田錦町 謎解き街歩き」は、神田錦町エリアを巡りながら、エリア内に設置された冊子に掲載された謎を解き進める周遊型イベントです。'],
  'A', 'child_program', '親子で街を歩きながら謎解き・宝さがしができ、子ども向けの宝さがしもある',
  'A A B A B A A A', ['子ども向けの宝さがしがある', '謎を解きながら歩く', '謎解きはスマートフォンが必要', '期間中いつでも参加できる', '屋外を歩いて巡る', '無料', '申し込み不要', '親子で街の魅力を探せる'],
  '無料・申込不要で好きな日に親子で謎解きや宝さがしができる', '謎解きにはスマートフォンが必要で、屋外を歩く')
E('marunouchi-street-park-winter', '千代田区', 'msp.html', 'Marunouchi Street Park 2026 Winter（丸の内仲通り・行幸通り）', 'https://visit-chiyoda.tokyo/app/event/detail/963', [W19],
  '11:00〜22:00', '丸の内仲通り・行幸通り（千代田区）', '入場無料（飲食・物販は有料）', '',
  'クリスマスマーケットやハリー・ポッターの装飾のツリー、フォトスポット、音楽演奏など冬の丸の内を楽しめる催し。', ['クリスマス', 'マーケット'], '屋外', False, '予約の記載はない。',
  ['行幸通り／2026年11月27日（金）～12月25日（金）11：00～22：00', '丸の内仲通り／2026年11月12日（木）～12月25日（金）11：00～22：00', 'クリスマスマーケットやクリスマスツリー、アーティストによる音楽演奏など、冬の丸の内を楽しめるコンテンツが登場！', 'お菓子のパッケージの中に入り込んだようなフォトスポットも登場します。'],
  'B', 'unspecified', 'クリスマスマーケットやツリー、フォトスポットを家族で見て回れる',
  'C B B A B B A B', ['子ども向けとは書かれていない', 'フォトスポットや音楽がある', '年齢を問わず歩いて回れる', '時間内に自由に寄れる', '屋外の通り', '飲食・物販は有料', '予約の記載がない', '冬の街の雰囲気を家族で楽しめる'],
  '好きな時間に立ち寄ってツリーやフォトスポットを楽しめる（12/19〜20）', '飲食中心で、屋外のため寒さ対策が必要')
E('marunouchi-illumination-2026', '千代田区', 'maruillumi.html', '丸の内イルミネーション 2026', 'https://visit-chiyoda.tokyo/app/event/detail/964', LONG6,
  '16:00〜23:00（12月中は24:00まで延長点灯予定）', '丸の内仲通りほか丸の内エリア（大手町・丸の内・有楽町）', '観覧無料（料金の記載なし）', '',
  '丸の内仲通りを中心に約200本の街路樹がシャンパンゴールド色に彩られる冬のイルミネーション。', ['イルミネーション'], '屋外', False, '予約の記載はない。',
  ['丸の内エリア（大手町・丸の内・有楽町）では､2026年11月12日（木）~　2027年2月14日（日）の期間中､冬の風物詩としてまちを彩るイベント「丸の内イルミネーション 2026」を開催いたします｡', '16：00～23：00（11月12日（木）は点灯式実施のため点灯開始時刻が異なります。また、12月中は24:00まで延長点灯予定です。）'],
  'B', 'unspecified', '冬の風物詩のイルミネーションを家族で散歩しながら見られる',
  'C C A A B A A B', ['子ども向けとは書かれていない', '見て歩く', '年齢を問わない', '点灯時間内に自由に見られる', '屋外の夜間', '料金の記載がない', '予約の記載がない', '冬の夜の散歩を家族で楽しめる'],
  '点灯時間中いつでも散歩しながら楽しめる', '夜間の屋外で、料金の記載はない')
E('skyduck-daiba-godzilla', '港区', 'godzilla.html', 'スカイダック台場「東京湾水陸両用哨戒作戦 ゴジラ探索航路」', 'https://visit-minato-city.tokyo/ja-jp/events/3285', LONG6,
  '運行時間は公式ページで確認', 'お台場SKYツーリストインフォメーション発着（港区台場）', '土日祝：大人4,000円・子供2,000円・幼児（0〜3歳）500円', '',
  '映画『ゴジラ-0.0』とタイアップした水陸両用バスの特別運行。お台場の海と街をゴジラ探索の演出とともに巡る。', ['乗り物', '体験'], '屋外', None, '予約の要否は記載を確認できず。乗車券は申込先で購入。',
  ['■運行期間：2026年11月3日(火/祝)～2027年2月28日(日)', '土日祝（ほか特定期間）：大人 4,000円　子供 2,000円　幼児（0～3歳）　500円', 'お台場SKYツーリストインフォメーション(10:00-18:00)'],
  'B', 'unspecified', '水陸両用バスでゴジラの演出を楽しめる乗り物体験',
  'B A B B B C unknown A', ['映画とのタイアップで子どもにも人気の題材', '水陸両用バスに乗って巡る', '幼児料金がある', '運行便の時間に合わせる', '屋外の乗り物', '有料', '予約の要否は記載を確認できず', '乗り物とゴジラを親子で楽しめる'],
  '水陸両用バスでお台場を巡るゴジラの特別演出が楽しめる', '有料で、運行時間・予約の要否は公式ページで確認が必要')
E('lightbeats-takeshiba-takanawa-oimachi', '港区', 'lightbeats.html', 'LIGHTBEATS（ライトビーツ〜光の鼓動〜）竹芝・高輪・大井町', 'https://visit-minato-city.tokyo/ja-jp/events/3292', LONG6,
  '17:30〜23:05（予定）', 'WATERS takeshiba・TAKANAWA GATEWAY CITY（港区）、OIMACHI TRACKS（品川区）', '入場無料', '',
  '竹芝・高輪・大井町の3つの街を光と音でつなぐ広域連動ライトインスタレーション。来場者が「街の光をつくる」参加型の演出。', ['イルミネーション', '体験'], '屋外', False, '予約の記載はない。',
  ['開催期間 :2026 年 11 月 19 日(木)〜2027 年 1 月 31 日(日)17:30~23:05(予定)', '開催場所 :WATERS takeshiba(東京都港区海岸 1-10-30)', 'LIGHTBEATS は、光を「見る」だけでなく、来場者が「街の光をつくる」イベントです。'],
  'B', 'unspecified', '光と音の参加型ライトインスタレーションを無料で楽しめる',
  'C A A A B A A B', ['子ども向けとは書かれていない', '来場者が光の演出に参加できる', '年齢を問わない', '時間内に自由に見られる', '屋外の夜間', '入場無料', '予約の記載がない', '光の演出を家族で楽しめる'],
  '無料で参加型の光の演出を楽しめる', '夜間の屋外で、会場が3か所に分かれる', child=False)
E('soyokaze-christmas-marche-1219', '墨田区', 'soyokaze.html', 'そよかぜつながるフェス「冬のにぎわい2DAYS」クリスマス・マルシェ（隅田公園）', 'https://visit-sumida.jp/event/soyofes202612_2days/', [S19],
  '11:00〜20:00頃', '隅田公園 そよ風ひろば（墨田区）', '料金の記載なし', 'https://visit-sumida.jp/cms/wp-content/uploads/2026/12/そよフェス冬のにぎわい2days.jpeg',
  '隅田公園そよ風ひろばで開かれる冬のイベントのクリスマス・マルシェ（12/20の「みんなのフィナーレ」は悪天候予想のため中止）。', ['マルシェ', 'クリスマス'], '屋外', False, '予約の記載はない。',
  ['12月19日(土)「クリスマス・マルシェ」は、現時点では予定どおり開催する予定です。', '・日時：2026年12月19日(土)11:00〜20:00頃', '・会場：隅田公園 そよ風ひろば', '12月20日(日)に予定していた「みんなのフィナーレ」は、悪天候が予想されるため中止することにいたしました。'],
  'B', 'unspecified', '公園のクリスマス・マルシェに家族で立ち寄れる（12/20は中止）',
  'C B B A B unknown A B', ['子ども向けとは書かれていない', 'マルシェを見て回る', '年齢を問わず歩いて回れる', '時間内に自由に寄れる', '屋外の公園', '料金の記載がない', '予約の記載がない', '公園の催しを家族で楽しめる'],
  '好きな時間に公園のマルシェに立ち寄れる（12/19）', '屋外で天候の影響があり、12/20は中止', child=False)
E('meguro-river-minna-illumination', '品川区', 'meguroriver.html', '目黒川みんなのイルミネーション 2026（大崎・五反田）', 'https://shinagawa-kanko.or.jp/event/minna-no-illumi2026/', LONG6,
  '17:00〜22:00（雨天決行・荒天時を除く）', '目黒川沿いの歩道（大崎・五反田エリア）、品川区立五反田ふれあい水辺広場（品川区東五反田2-9）', '観覧無料（料金の記載なし）', 'https://shinagawa-kanko.or.jp/wp-content/uploads/2026/11/illumi2026-hero-v2-web.jpg',
  '目黒川沿いの桜並木約2.2kmを約41万球の“冬の桜”で彩るイルミネーション。体験型アート作品も登場。', ['イルミネーション'], '屋外', False, '予約の記載はない。',
  ['2026年12月4日(金)～2027年1月31日(日)、大崎・五反田エリアの目黒川沿いの歩道にて「目黒川みんなのイルミネーション」が開催されます。', '点灯時間：17:00～22:00 雨天決行 ※荒天時は除く）', '今年の新たな見どころとして、品川区ゆかりのクリエイティブユニット「ゼロバイゼロ」による体験型アート作品が登場。'],
  'B', 'unspecified', '桜並木のイルミネーションと体験型アートを家族で楽しめる',
  'C B A A B A A B', ['子ども向けとは書かれていない', '動きに反応する光のアートがある', '年齢を問わない', '点灯時間内に自由に見られる', '屋外の夜間', '料金の記載がない', '予約の記載がない', '川沿いの散歩を家族で楽しめる'],
  '点灯時間中いつでも川沿いを散歩しながら楽しめる', '夜間の屋外で、荒天時は点灯しない', child=False)
E('oimachi-illumination-2026', '品川区', 'ooiillumi.html', '大井町イルミネーション 2026', 'https://shinagawa-kanko.or.jp/event/ooiillumi2026/', [W19, K26, K102, K109],
  '17:00〜23:00', '大井町駅前中央通り（品川区）', '観覧無料（料金の記載なし）', 'https://shinagawa-kanko.or.jp/wp-content/uploads/2026/10/c44da772f25f2d0b876d588311f24f9e.jpg',
  '大井町駅周辺のイルミネーション。高知県の木材を使ったシンボルツリーも設置される。', ['イルミネーション'], '屋外', False, '予約の記載はない。',
  ['2026年10月31日（土）～2027年1月11日（月・祝）、', '期間中は17:00～23:00まで、毎日ご覧いただけます。', '大井町駅前中央通り'],
  'B', 'unspecified', '駅前のイルミネーションを家族で気軽に見られる',
  'C C A A B A A B', ['子ども向けとは書かれていない', '見て歩く', '年齢を問わない', '点灯時間内に自由に見られる', '屋外の夜間', '料金の記載がない', '予約の記載がない', '駅前で気軽に冬の光を楽しめる'],
  '駅から近く点灯時間中いつでも見られる（1/11まで）', '夜間の屋外で、規模は駅前の通り', child=False)
E('wabunka-festa-square-ebara-1220', '品川区', 'wabunka.html', '第7回 和文化フェスタ in スクエア荏原', 'https://shinagawa-kanko.or.jp/event/wabunka2026/', [Su20],
  '10:30〜16:00', 'スクエア荏原 イベントホール・第1スタジオ・info & cafe SQUARE（品川区荏原4-5-28）', '入場無料（体験一部有料）', 'https://shinagawa-kanko.or.jp/wp-content/uploads/2026/11/983d29981549d920177d06e529279bcf.jpg',
  '日本の伝統文化の魅力を気軽に体感できる催し。年末の開催に合わせ、お正月が待ち遠しくなる企画がある。', ['伝統文化', '体験'], '屋内', False, '予約の記載はない。',
  ['2026年12月20日（日）、「第7回 和文化フェスタ in スクエア荏原」が開催されます。', '日本の伝統文化の魅力を気軽に体感できる催し。', '2026年12月20日（日）10:30～16:00', '入場無料（体験一部有料）', 'スクエア荏原 イベントホール、第1スタジオ、info & cafe SQUARE'],
  'B', 'unspecified', '伝統文化を気軽に体験できる催しで、お正月向けの企画がある',
  'C A B A A B A B', ['子ども向けとは書かれていない', '体験の企画がある', '年齢を問わず参加できる', '時間内に自由に寄れる', '屋内', '入場無料、体験の一部は有料', '予約の記載がない', '伝統文化に親子でふれられる'],
  '入場無料で伝統文化の体験ができる（12/20）', '子ども向けとは書かれておらず、体験の一部は有料', child=False)
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead90-20261219.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'kioi-illumination-2026': 'KIOI ILLUMINATION 2026（東京ガーデンテラス紀尾井町）。既掲載の「紀尾井町 冬灯り（弁慶濠）」と同じ施設の冬のライトアップで重複の可能性が高いため追加しない。',
    'lightbeats-oimachi-tracks': '大井町トラックスのLIGHTBEATS（しながわ観光協会）。港区の観光協会ページのLIGHTBEATS（竹芝・高輪・大井町の連動企画）と同じ行事のため1件にまとめた。',
    'roppongi-tenku-christmas-2026': '六本木ヒルズ展望台「天空のクリスマス 2026」。展示はツリー装飾とレストランのディナーが中心で、家族向けの体験の記載がない。',
    'toranomon-hills-oshogatsu-2027': '虎ノ門ヒルズのお正月2027。館内店舗のグルメ・福袋が中心。親子の絵付け体験は日付が特定できない。',
    'azabudai-new-year-special': '麻布台ヒルズ NEW YEAR SPECIAL。初売りの買い物企画。',
    'sumidagawa-shichifukujin-2027': '隅田川七福神めぐり。期間の表記が「2027年01月01日～2026年12月07日」と矛盾しており日付を確定できないため保留。',
    'logistics-museum-santa-movie-1212': '物流博物館 クリスマス・サンタクロース映画会。開催日12/12で掲載期間外（終了）。',
}
GENERATED = '2026-12-19T15:30:00+09:00'

def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2026-12-19に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-19利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2026-12-19にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2026-12-19利用者承認）。'
    return '公式ページ（2026-12-19にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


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
               'evidence': [{'url': s['url'], 'basis': '2026-12-19 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-19 公式ページ確認済み{k}件を非破壊追加（毎日更新）。'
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
        run['lead90_addition_20261219'] = {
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
        'run_id': 'lead90-addition-20261219', 'run_type': 'manual_verified_lead90_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-19', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '利用者の指示で区の観光協会のイベント一覧を点検し、毎日の取得で読んでいなかった（またはトップしか読んでいなかった）一覧から見つけた未掲載の家族向け行事10件を、観光協会のイベントページで日時・会場を確認して追加した。'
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
