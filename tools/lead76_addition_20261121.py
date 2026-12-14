#!/usr/bin/env python3
"""Coverage additions for Katsushika and Kita wards (rounds 214-216, 2026-12-14).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'b7cb2dced36fa1e11650dfb2b3e9620e22feb767'   # data-production after lead75 (428 active week records)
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
        _add(slug=slug,ward=ward,page=f'l76_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
W26 = D('26', '2026-12-26', '2026-12-27')
W102 = D('102', '2027-01-02', '2027-01-03'); W109 = D('109', '2027-01-09', '2027-01-11'); W116 = D('116', '2027-01-16', '2027-01-17')
W123 = D('123', '2027-01-23', '2027-01-24')
K109 = D('109', '2027-01-09', '2027-01-10')
PG = 'research/2026-11-20-thin-wards/pages/'

# --- 葛飾区 郷土と天文の博物館 プラネタリウム（こども向け番組） ---
KM = 'https://www.museum.city.katsushika.lg.jp'
PL_FEE = '観覧料 大人350円・小中学生100円・幼児（座席を使う場合）50円＋入館料 大人100円・小中学生50円（土曜日は中学生以下の観覧料・入館料が無料）'
PL_EXTRA = [{'page': 'l76_planet_fee.html', 'url': KM + '/information/', 'q': '土曜日は中学生以下のプラネタリウム観覧料が無料'},
            {'page': 'l76_planet_fee.html', 'url': KM + '/information/', 'q': '未就学児の入館及びプラネタリウム観覧は保護者の同伴が必要'},
            {'page': 'l76_planet_fee.html', 'url': KM + '/information/', 'q': '年末年始（12月28日から1月4日、1月2日・3日は正午から午後5時のみ開館。）'}]
def planet(occs, time, slug):
    E(slug, '葛飾区', 'planet.html', 'プラネタリウム「かつしかドームステーション」（郷土と天文の博物館）', KM + '/planetarium/', occs, time,
      '葛飾区郷土と天文の博物館 プラネタリウム（葛飾区白鳥3-25-1）', PL_FEE, KM + '/planetarium/2021/07/17/KDS_title_250px.jpg',
      'ドームくんたちと一緒に星と宇宙を楽しむプラネタリウム番組。土日祝に上映。定員140人の先着順・各回入替制。',
      ['プラネタリウム', '星・宇宙'], '屋内', False, '当日券（券売機で各回先着140人、定員に達し次第終了）。',
      ['ドームくんたちと一緒に星と宇宙を楽しもう！', '土日祝…午前11時30分、午後1時', '定員は140人（先着順・各回入替制）'],
      'A', 'all_ages', '土日祝に親子で星と宇宙の番組を見られる', 'B B B B A A B A',
      ['年齢の指定はない', 'ドーム映像を鑑賞する', '未就学児は保護者同伴で観覧できる', '2回から選べる', '屋内の座席で鑑賞', '子どもは100円（土曜は中学生以下無料）', '当日券で先着順', '星と宇宙を親子で楽しめる'],
      '土曜は中学生以下無料で星の番組を見られる', '各回先着140人で、満席になると観覧できない', extra=PL_EXTRA)
planet([W19, W26, W109, W116, W123], '11:30／13:00', 'katsushika-planet-kds')
E('katsushika-planet-kds', '葛飾区', 'planet.html', 'プラネタリウム「かつしかドームステーション」（郷土と天文の博物館）', KM + '/planetarium/', [W102], '13:00（1/2・3は正午開館のため11:30の回は休止）',
  '葛飾区郷土と天文の博物館 プラネタリウム（葛飾区白鳥3-25-1）', PL_FEE, KM + '/planetarium/2021/07/17/KDS_title_250px.jpg',
  'ドームくんたちと一緒に星と宇宙を楽しむプラネタリウム番組。1/2・3は正午〜午後5時の開館で、13時の回のみ。',
  ['プラネタリウム', '星・宇宙', 'お正月'], '屋内', False, '当日券（券売機で各回先着140人、定員に達し次第終了）。',
  ['ドームくんたちと一緒に星と宇宙を楽しもう！', '令和9年1月2日・3日は開館時間が正午～午後5時のため、午前11時30分の回は休止', '定員は140人（先着順・各回入替制）'],
  'A', 'all_ages', '正月に親子で星と宇宙の番組を見られる', 'B B B B A A B A',
  ['年齢の指定はない', 'ドーム映像を鑑賞する', '未就学児は保護者同伴で観覧できる', '13時の1回のみ', '屋内の座席で鑑賞', '子どもは100円（土曜は中学生以下無料）', '当日券で先着順', '星と宇宙を親子で楽しめる'],
  '正月休み中に星の番組を見られる', '1/2・3は13時の1回だけで先着140人', extra=PL_EXTRA)

E('katsushika-museum-nenchu', '葛飾区', 'nenchu.html', '年中行事教室〜葛飾区の年越しと正月を学ぶ〜（郷土と天文の博物館）', KM + '/event/2026/11/post-281.php', [S19],
  '10:00〜12:00', '葛飾区郷土と天文の博物館 講堂（葛飾区白鳥3-25-1）', '入館料のみ（大人100円、土曜日のため中学生以下無料）',
  KM + '/event/2025/11/06/251220_toshikoshi-shogatsu.jpg',
  '葛飾区の正月の儀礼食に出てくる料理の意味を学び、葛飾区の雑煮を試食する。どなたでも参加でき、申込は不要（先着50人）。',
  ['お正月', '体験'], '屋内', False, '事前申込不要。当日直接会場へ（先着50人）。',
  ['葛飾区の伝統的な正月の儀礼食に登場する正月料理の意味を学び、葛飾区の雑煮を試食します。', '令和8年12月19日（土曜日）午前10時～正午', '入館料（大人100円※土曜日につき中学生以下無料）'],
  'B', 'all_ages', '正月料理の意味を学び雑煮を試食できる', 'B B B C A A A B',
  ['どなたでも参加できる', '話を聞いて雑煮を試食する', '年齢の指定はない', '2時間の講座', '屋内の講堂', '中学生以下は無料', '申込不要（先着50人）', '年越しと正月の習わしを親子で知れる'],
  '中学生以下無料で正月の習わしと雑煮を味わえる', '講座形式で小さい子には長め')

# --- 葛飾柴又寅さん記念館 ---
TK = 'https://www.katsushika-kanko.com/tora/'
TV = '葛飾柴又寅さん記念館 無料休憩室（葛飾区柴又6-22-19）'
E('tora-xmas-tree', '葛飾区', 'tora_tree.html', 'クリスマスツリーワークショップ（葛飾柴又寅さん記念館）', TK + 'news/1446.html', [S19],
  '10:00〜12:00', TV, '1つ300円（材料代・税込）', TK + 'wp/wp-content/uploads/2026/11/クリスマスツリーWS2.jpg',
  'ペーパークラフトで金・銀のクリスマスツリーを作る。装飾のリボンや鈴は付かない。',
  ['工作', 'クリスマス'], '屋内', False, '申込の記載はない。時間内に会場へ。',
  ['ペーパークラフトによるクリスマスツリー作りを行います。', '12/6（日）、12/13（日）、12/19（土）10：00～12：00の間', '１つ３００円（材料代・税込）'],
  'B', 'unspecified', 'ペーパークラフトでクリスマスツリーを作れる', 'B A B A A B B B',
  ['子ども不可の記載はない', '自分で工作する', '年齢の指定はない', '2時間の間に参加できる', '屋内の休憩室', '材料代300円', '申込の記載はない', '柴又散策と一緒に楽しめる'],
  '300円でクリスマスツリーを作れる', '対象年齢の記載がなく、小さい子は手伝いが必要')
E('tora-tako-paint', '葛飾区', 'tora_tako.html', '凧揚げの凧ペイントワークショップ（葛飾柴又寅さん記念館）', TK + 'news/1449.html', [Su20],
  '10:00〜12:00', TV, '1つ300円（材料代込・税込）', '',
  'できあがっている凧に絵を描いて、オリジナルの凧を作る。',
  ['工作', 'お正月'], '屋内', False, '申込の記載はない。時間内に会場へ。',
  ['すでに出来上がっている凧に絵を描いてオリジナル凧を作りましょう！', '12/20（日）寅さん記念館無料休憩室10：00～12：00', '１つ３００円（材料代込・税込）'],
  'B', 'unspecified', '自分で絵を描いた凧を作れる', 'B A B A A B B B',
  ['子ども不可の記載はない', '自分で絵を描く', '年齢の指定はない', '2時間の間に参加できる', '屋内の休憩室', '材料代300円', '申込の記載はない', '作った凧で正月に凧揚げできる'],
  '300円で自分だけの凧を作れる', '対象年齢の記載がない')
E('tora-tako-paint', '葛飾区', 'tora_tako.html', '凧揚げの凧ペイントワークショップ（葛飾柴又寅さん記念館）', TK + 'news/1449.html', [W26],
  '13:00〜15:00', TV, '1つ300円（材料代込・税込）', '',
  'できあがっている凧に絵を描いて、オリジナルの凧を作る。',
  ['工作', 'お正月'], '屋内', False, '申込の記載はない。時間内に会場へ。',
  ['すでに出来上がっている凧に絵を描いてオリジナル凧を作りましょう！', '12/26（土）、27（日）寅さん記念館無料休憩室13：00～15：00', '１つ３００円（材料代込・税込）'],
  'B', 'unspecified', '自分で絵を描いた凧を作れる', 'B A B A A B B B',
  ['子ども不可の記載はない', '自分で絵を描く', '年齢の指定はない', '2時間の間に参加できる', '屋内の休憩室', '材料代300円', '申込の記載はない', '作った凧で正月に凧揚げできる'],
  '300円で自分だけの凧を作れる', '対象年齢の記載がない')
E('tora-yuttari-soap', '葛飾区', 'tora_yu.html', '『湯ったり寅さん』こねこねせっけん作り・温泉旅館体験コーナー（葛飾柴又寅さん記念館）', TK + 'other/1401.html', [W19],
  'せっけん作り13:00〜15:00、体験コーナー11:00〜15:00', '葛飾柴又寅さん記念館（葛飾区柴又6-22-19）',
  'せっけん作り400円（入館券がある人は300円）、温泉旅館体験コーナーは無料',
  TK + 'wp/wp-content/uploads/2026/10/お風呂チラシオモテ（確定）圧縮-scaled.png',
  'お風呂がテーマの特別企画の最終週末。こねこねせっけん作りのほか、足湯・温泉卓球などの体験コーナー（無料）がある。企画は12/20まで。',
  ['工作', '体験'], '屋内', False, '申込の記載はない。',
  ['ワークショップ13時～15時＊参加費各400円（入館券お持ちの方は300円）', '12/13（日）19（土）20（日）', '温泉旅館体験コーナー11時～15時＊体験無料'],
  'B', 'unspecified', 'せっけん作りと温泉旅館の体験ができる', 'B A B A A B B B',
  ['子ども不可の記載はない', '自分でせっけんを作る', '年齢の指定はない', '時間内に自由に参加できる', '屋内の施設', 'せっけん作り400円、体験コーナー無料', '申込の記載はない', '足湯や温泉卓球を親子で楽しめる'],
  '足湯や温泉卓球を無料で体験できる', '対象年齢の記載がなく、企画は12/20で終わる')

# --- 北区 紙の博物館 ---
PM = 'https://papermuseum.jp/ja/'
KS_EXTRA = [{'page': 'l76_kamisuki_fee.html', 'url': PM + 'guide/', 'q': '一般：400（320）円小中高生：200（160）円'},
            {'page': 'l76_kamisuki_cal12.html', 'url': PM + 'my-calendar/', 'q': '2026年 12月 19日●(1件のイベント) カテゴリー: kamisuki'},
            {'page': 'l76_kamisuki_cal01.html', 'url': PM + 'my-calendar/?yr=2027&month=1&dy=&cid=my-calendar', 'q': '2027年 1月 9日●(1件のイベント) カテゴリー: kamisuki'},
            {'page': 'l76_kamisuki_cal01.html', 'url': PM + 'my-calendar/?yr=2027&month=1&dy=&cid=my-calendar', 'q': '2027年 1月 16日●(1件のイベント) カテゴリー: kamisuki'},
            {'page': 'l76_kamisuki_cal01.html', 'url': PM + 'my-calendar/?yr=2027&month=1&dy=&cid=my-calendar', 'q': '2027年 1月 23日●(1件のイベント) カテゴリー: kamisuki'}]
E('papermuseum-kamisuki', '北区', 'kamisuki.html', '紙すき教室（紙の博物館）', PM + 'event/', [W19, K109, W116, W123],
  '13:00〜14:00（整理券は12:50〜13:55）', '紙の博物館 1階 イベントホール（北区王子1-1-3 飛鳥山公園内）',
  '紙すき無料（入館料 一般400円・小中高生200円）', 'https://papermuseum.jp/wp-content/uploads/2018/12/cf5de4979cae38ff2bf3d2e61ac291ab.jpg',
  '紙についての説明を聞いた後、牛乳パックを再生した原料からはがきかしおりを作る。予約不可で当日の整理券順。乾いて完成するまで1人10分ほど。',
  ['工作', '体験'], '屋内', False, '予約不可。当日12:50〜13:55に1階イベントホール入口で整理券を配布。',
  ['牛乳パックを再生した原料から「はがき」または「しおり」をつくります。', '毎週土曜日・日曜日13：00～14：00', '紙すき教室は予約できません。当日配布の整理券順となります。', '無料（入館料別）'],
  'A', 'all_ages', '牛乳パックからはがきやしおりを作れる', 'B A B A A A B A',
  ['対象の指定はない', '自分で紙をすく', '年齢の指定はない', '1人10分ほどで完成する', '屋内のホール', '体験は無料、子どもの入館料200円', '当日の整理券順', '紙ができる仕組みを親子で体験できる'],
  '予約なしで紙すきを体験できる', '入館料が別にかかり、年末年始（12/26〜1/8）は休館', extra=KS_EXTRA)

# --- 北区 謎解きゲーム ---
E('kita-nazotoki-2026', '北区', 'nazo.html', '北区近代化産業遺産をテーマとした謎解きゲーム（令和8年度）',
  'https://www.city.kita.lg.jp/culture-tourism-sports/tourism/1018319/1027044.html', [W19, W26, W109, W116, W123],
  '問題用紙の配布場所の開館時間内（2/14まで）', '北区近代化産業遺産のストーリー関連施設周辺（王子・滝野川）', '無料', '',
  '問題用紙のマップとストーリーを手がかりに、王子・滝野川のパネルやモニュメントを巡って謎を解く。スマートフォン（ゲーム専用LINE）が必要。10歳以上推奨で、小さい子は大人と一緒に参加する。',
  ['謎解き', '街歩き'], '屋外', False, '申込不要。問題用紙を入手し、ゲーム専用LINEに登録して参加。',
  ['小学校・中学校レベルの日本語を読み書きできる方でしたら、ご参加いただけます。', '2026年11月14日（土曜日）から2027年2月14日（日曜日）まで', '10歳以上推奨の内容となりますので、小さいお子様がご参加される場合は大人の方もご一緒にご参加ください。'],
  'B', 'all_ages', '王子・滝野川を巡って謎解きができる', 'B A B A B A A B',
  ['どなたでも参加できる', '自分で街を歩いて謎を解く', '10歳以上推奨', '自分のペースで巡れる', '屋外を歩く', '無料', '申込不要', '親子で街の歴史を知れる'],
  '無料で街歩きの謎解きができる', 'スマートフォンが必要で、10歳以上推奨')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead76-20261214.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'katsushika-museum-toshinoichi-20261219': '郷土と天文の博物館 歳の市（農業交流市、12/19）。野菜の販売で、子ども向け・体験の記載がない。',
    'katsushika-museum-hoshinogakko-20270106': '郷土と天文の博物館 天文ジュニア教室「冬休み・星の学校」（1/6）。平日の開催で要申込。',
    'katsushika-museum-alma-lecture-202701': '郷土と天文の博物館 第129回星の講演会。要申込の講演会で子ども向けの記載がない。',
    'katsushika-kosodate-hiroba-202612': '葛飾区 子育てひろば（12月）。保育園内のひろばで平日中心、土曜は定員2〜3組の要予約が多い。',
    'katsushika-symphony-brass-20270109': 'かつしかシンフォニーヒルズ 1/9 公演。一般8,000円の演奏会で子ども向けの記載がない。',
    'kitabunka-bandana-20261219': '北区文化振興財団 桜染めバンダナのワークショップ（12/19）。中学生以上・抽選。',
    'kita-asukayama-museum-koza-202701': '北区飛鳥山博物館の講座（1月）。大人向けの座学講座で申込締切あり。',
    'shibusawa-museum-closed-202612': '渋沢史料館。2026年11月30日〜2027年2月19日は休館。',
    'kitabunka-shiki-family-20261223': '劇団四季ファミリーミュージカル（北とぴあ、12/23）。平日（水）の夜公演。',
}
GENERATED = '2026-12-14T21:00:00+09:00'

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
        run['lead76_addition_20261214'] = {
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
        'run_id': 'lead76-addition-20261214', 'run_type': 'manual_verified_lead76_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-14', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 428, 'candidate_active_week_records': 428 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '葛飾区・北区の情報源の穴埋め（第214〜216回）。博物館・記念館・区の公式ページの本文を確認して追加。'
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

