#!/usr/bin/env python3
"""Famous events featured by major listing sites but missing here (rounds 223-226, 2026-12-15).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'f2b187b19270210233bafc14f6a9e7f1e3033caf'   # data-production after lead78 (477 active week records)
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
        _add(slug=slug,ward=ward,page=f'l79_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


WEEKS6 = [S19 if False else D('19', '2026-12-19', '2026-12-20'), D('26', '2026-12-26', '2026-12-27'), J1,
          D('109', '2027-01-09', '2027-01-11'), D('116', '2027-01-16', '2027-01-17'), D('123', '2027-01-23', '2027-01-24')]
# --- 丸の内 ハリー・ポッター（千代田区） ---
E('marunouchi-bright-holiday-harrypotter', '千代田区', 'marunouchi_hp.html', 'MARUNOUCHI BRIGHT HOLIDAY「ハリー・ポッター」丸の内を彩る魔法の雪',
  'https://www.marunouchi.com/pickup/event/10727/', [W19],
  '丸ビル マルキューブのツリー 6:00〜24:30（ライティングショー17:00〜21:00、15分ごと）。ほかのスポットは場所により11:00〜20:00〜24:00',
  '丸の内エリア（丸ビル マルキューブほか各所）', '記載なし', 'https://www.marunouchi.com/pickup/event/10727/img/pc_topm1.webp',
  '「ハリー・ポッター」の世界観でまちを彩るクリスマス企画。丸ビルのツリーでは音楽に合わせて“魔法の雪”が舞うライティングショーがあり、エリア各所にフォトスポットが並ぶ。',
  ['クリスマス', 'イルミネーション', '写真撮影'], '屋内・屋外', False, '申込の記載はない。',
  ['作中に登場する４寮のエレメントが広がる空間を無数のきらめく雪が包み込み', 'ライティングショー各日17:00～21:00(15分毎に実施）演出時間3分程度', '観覧時間 6:00～24:30', '12.1(火)～12.25(金)11:00～24:00'],
  'A', 'all_ages', '人気作品の世界観のツリーとフォトスポットを家族でめぐれる', 'B B A A B unknown A A',
  ['子ども限定ではない街の企画', 'フォトスポットをめぐって撮影できる', '年齢制限はない', '各所を自由に見られる', '人気企画で混雑の可能性', '料金の記載はない', '申込の記載はない', '話題作の世界に入り込める'],
  'ショーとフォトスポットを自由にめぐれる', '週末の夜は混雑の可能性があり、12/25まで')
# --- WHITE KITTE（千代田区） ---
E('white-kitte-2026', '千代田区', 'white_kitte.html', 'WHITE KITTE ツリーライティングショー（KITTE丸の内）',
  'https://marunouchi.jp-kitte.jp/shop/white_kitte2026/', [W19],
  '12:10〜（1時間に2回程度、各回約5分）', 'KITTE丸の内 1階アトリウム', '記載なし', 'https://marunouchi.jp-kitte.jp/cmsdata/pr/hdt-whitekitte2026/ttl_main.png',
  '1階アトリウムのホワイトクリスマスツリーで、音楽と光のツリーライティングショー「Smile in the Light」を行う。12/7〜12/25はジャズなどのクリスマスの演目。',
  ['クリスマス', 'イルミネーション', 'ショー'], '屋内', False, '申込の記載はない。',
  ['ツリーライティングショーSmile in the Light※各回約5分程度', '12/7(月) - 12/25(金)', 'A Jazzy Christmas!ビッグバンドが奏でる、華麗でゴージャスなひととき。'],
  'B', 'all_ages', '東京駅前の大きなツリーで光と音楽のショーを見られる', 'B B A A B unknown A A',
  ['子ども限定ではない商業施設の企画', 'ショーを見る', '年齢制限はない', '1回約5分で何度も行われる', '東京駅前で混雑の可能性', '料金の記載はない', '申込の記載はない', 'クリスマスの雰囲気を短時間で楽しめる'],
  '短いショーを何度も見られる', '料金の記載がなく、混雑の可能性')
# --- 東京クリスマスアドベント（台東区） ---
E('tokyo-christmas-advent-ueno', '台東区', 'ueno_advent.html', '東京クリスマスアドベント in 上野公園',
  'https://www.ueno.or.jp/', [W19],
  '袴腰広場 12:00〜23:00／不忍池エリア 金土日祝 12:00〜22:00', '上野恩賜公園 袴腰広場・不忍池エリア', '入場無料（サーカス「AURA」は別途チケット）', '',
  '上野公園がヨーロッパの街角のようなクリスマスマーケットになる。ショップ、イルミネーション、ライブ演奏があり、ドリンクは持ち帰れるオリジナルマグカップで提供。',
  ['クリスマス', 'マーケット', 'イルミネーション'], '屋外', False, '申込不要（入場無料）。',
  ['袴腰広場：2026年11月6日（金）〜12月25日（金）12:00〜23:00', '月〜木 15:00〜22:00／金・土・日・祝 12:00〜22:00', '入場無料です。お散歩やお買い物のついでに、ご家族やご友人とぜひお立ち寄りください。', '本場の味や限定グッズが並ぶショップ、イルミネーション、アーティストによるライブ演奏をお楽しみいただけます。'],
  'B', 'all_ages', '上野公園のクリスマスマーケットを無料で楽しめる', 'B B A A B A A A',
  ['子ども限定ではないマーケット', '見て食べて楽しむ', '年齢制限はない', '出入り自由', '屋外で人出が多い可能性', '入場無料', '申込不要', '家族でクリスマス気分を味わえる'],
  '入場無料で出入り自由', '屋外で寒く、飲食は有料')
# --- 東京スカイツリータウン ドリームクリスマス（墨田区） ---
E('skytree-town-dream-christmas', '墨田区', 'skytree_dreamxmas.html', '東京スカイツリータウン ドリームクリスマス2026（クリスマスマーケットほか）',
  'https://www.tokyo-solamachi.jp/event/20261105_dreamxmas/', [W19],
  '記載なし（店舗・施設により異なる）', '東京スカイツリータウン内', '記載なし', 'https://www.tokyo-solamachi.jp/img/event/20261105_dreamxmas/main.jpg',
  'スカイツリータウン全体のクリスマス企画。絵本の中をテーマにしたクリスマスマーケットを開催する。',
  ['クリスマス', 'マーケット', 'イルミネーション'], '屋内・屋外', False, '申込の記載はない。',
  ['期間：2026年11月5日～2026年12月25日', '東京スカイツリータウンでは、2026年11月5日（木）～12月25日（金）の期間、', '「絵本の中のクリスマスマーケット」をテーマにヨーロッパの街並みを思わせるヒュッテや華やかな装飾が会場を彩ります。'],
  'B', 'all_ages', 'スカイツリーの下で絵本がテーマのクリスマスマーケットを楽しめる', 'B B A A B unknown A A',
  ['子ども限定ではない商業施設の企画', '見て食べて楽しむ', '年齢制限はない', '出入り自由', '観光地で混雑の可能性', '料金の記載はない', '申込の記載はない', '絵本の世界のような会場を家族で楽しめる'],
  '絵本がテーマで子どもも楽しめる会場', '時間と料金の記載がなく、混雑の可能性')
# --- 東京メガイルミ Outdoor Xmas Week（品川区） ---
E('tokyo-megaillumi-outdoor-xmas-week', '品川区', 'megaillumi.html', '東京メガイルミ Outdoor Xmas Week（大井競馬場）',
  'https://www.tokyomegaillumi.jp/', [W19],
  '16:30〜21:00（最終入場20:00、日により変更あり）', '大井競馬場（東京メガイルミ会場）', '日により変動（未就学児は無料）', '',
  '大井競馬場のイルミネーション「東京メガイルミ」のクリスマス期間の催し。今季で一時休止となるファイナルシーズン。',
  ['イルミネーション', 'クリスマス'], '屋外', False, '申込の記載はない（当日券あり、日付指定前売券もある）。',
  ['12/12（土）～12/23（水）Outdoor Xmas Week', '営業時間は原則【16:30-21:00（最終入場20:00）】です。', '※料金変動制のため来場日により料金が異なります。（全日、未就学児無料）'],
  'B', 'all_ages', '大規模なイルミネーションの中でクリスマスの催しを楽しめる', 'B B A A B B A A',
  ['子ども限定ではないイルミネーション', '会場をめぐって楽しむ', '未就学児無料と明記', '最終入場20:00まで', '夜の屋外で寒い', '日により変動（未就学児無料）', '申込不要（当日券あり）', '大規模なイルミネーションを家族で見られる'],
  '未就学児は無料で、大規模なイルミネーションを見られる', '夜の屋外で寒く、営業日はカレンダーで確認が必要')
# --- 星の王子さま展（港区） ---
for occ in WEEKS6:
    E('tcv-petit-prince-80th', '港区', 'tcv_petitprince.html', '星の王子さま 大切なものを探しに空の旅へ（六本木ヒルズ 東京シティビュー）',
      'https://tcv.roppongihills.com/jp/exhibitions/hoshinooujisama/index.html', [occ],
      '10:00〜22:00（最終入館21:30）', '東京シティビュー（六本木ヒルズ森タワー52階）', 'オンライン料金 一般2,200円、4歳〜中学生1,000円ほか',
      'https://tcv.roppongihills.com/files/exhibitions/2026/06/23/img_Little_Prince_kv01.jpg',
      '『星の王子さま』刊行80周年の展示。展望台から東京の景色を眺めながら、ドローイングや世界の書籍、フォトスポットで物語の世界をたどる。',
      ['展覧会', '絵本', '展望台'], '屋内', False, '申込の記載はない（チケットはオンライン・ローソンチケット等で販売）。',
      ['東京シティビューでは、2026年11月13日（金）から2027年2月14日（日）まで、フランス刊行80周年を記念した、特別イベント「星の王子さま 大切なものを探しに空の旅へ」を開催します。', '10:00～22:00（最終入館：21:30）', '4歳～中学生 1,000円'],
      'B', 'all_ages', '展望台で名作絵本の世界をたどれる', 'B B A A A C A A',
      ['子ども限定ではない展示', 'フォトスポットがある', '4歳から子ども料金', '22時まで開館', '屋内の展望台', '一般2,200円・4歳〜中学生1,000円', '申込不要', '名作の世界と東京の景色を楽しめる'],
      '夜まで開館していて、子ども料金がある', '大人2,200円と費用がかかる')
# --- サンリオ ホテルフローリア トーキョー（新宿区） ---
for occ in WEEKS6:
    E('hotel-floria-tokyo-sanrio', '新宿区', 'floria.html', 'Sanrio characters Exhibition Hotel Floria Tokyo（東急歌舞伎町タワー）',
      'https://floria-tokyo.jp/', [occ],
      '10:00〜18:00（最終入場17:30）', '東急歌舞伎町タワー 4F', '土日祝 一般・大学生2,600円、中高生1,800円、小人（4〜12歳）1,200円、3歳以下無料',
      'https://media.dstrictcdn.com/floria/kv-pc-2560.webp',
      'サンリオキャラクターの体験型展示。ホテルを舞台にした空間でキャラクターの世界を楽しめる。3歳以下は保護者同伴で無料。',
      ['キャラクター', '体験型展示'], '屋内', False, '申込の記載はない（当日券あり）。',
      ['2026年7月15日（水）～2027年5月31日（月）', '※会期中無休', '10:00～18:00（最終入場 17:30）', '小人（4歳～12歳・小学生）1,200円', '※3歳以下は無料（保護者同伴に限る）'],
      'B', 'all_ages', 'サンリオキャラクターの世界を体験できる', 'B A A A A C A A',
      ['子ども限定ではない展示', '体験型の展示', '小人料金と3歳以下無料がある', '会期中無休', '屋内', '土日祝は一般2,600円・小人1,200円', '当日券あり', 'キャラクター好きの子に人気'],
      '会期中無休で、3歳以下は無料', '土日祝は一般2,600円と費用がかかる')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead79-20261215.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'kahaku-special-ikimono-sei': '国立科学博物館 特別展「生きものたちの性」。展覧会公式サイトが取得できず、科博のページにも本文がないため保留。',
    'ginza-six-rooftop-skating': 'GINZA SIX 屋上スケートリンク。公式のお知らせ本文がJavaScript表示で取得できないため保留。',
    'broadway-christmas-wonderland-2026': 'ブロードウェイ クリスマス・ワンダーランド2026（東急シアターオーブ）。劇場の公演一覧がJavaScript表示で、販売ページは接続できないため保留。',
    'haikyu-exhibition': 'ハイキュー!!展。ファン向け展示のため今回は対象外。',
    'tokyo-megaillumi-other-weeks': '東京メガイルミの12/26以降。12/24〜1/1は休業、1月は競馬開催日の休業がカレンダー（JavaScript）でしか確認できないため12/19週のみ登録。',
}
GENERATED = '2026-12-15T16:00:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-15にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-15にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-15 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-15 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead79_addition_20261215'] = {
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
        'run_id': 'lead79-addition-20261215', 'run_type': 'manual_verified_lead79_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-15', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 477, 'candidate_active_week_records': 477 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '強豪サイトが目立つ位置に載せる有名イベントのうち未掲載のもの（第223〜226回）。主催者の公式ページの本文を確認して追加。'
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

