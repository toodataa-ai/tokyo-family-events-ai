#!/usr/bin/env python3
"""Daily-update additions (round 190-191, 2026-12-11).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'c8237ac20c2077313d4760e76783f20685415fa4'   # data-production after lead68 (1250 active week records)
CHECKED = '2026-12-11'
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
        _add(slug=slug,ward=ward,page=f'l69_{page}.html',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
WE12=W12('2026-12-12','2026-12-13'); WE19=W19('2026-12-19','2026-12-20'); WE26=W26('2026-12-26','2026-12-27')


E('adachi-sano-library-tejina','足立区','sano','佐野図書館「手品で遊ぼう！～親子でチャレンジ講座～」','https://www.city.adachi.tokyo.jp/toshokan/chiikibunka/toshokan/1213sano.html',
  [W12('2026-12-13')],'13:00〜14:00','佐野センター2階 学習室（佐野地域学習センター）','無料','https://www.city.adachi.tokyo.jp/images/78301/1213.png',
  '図書館職員が身近なものや図書館の本を使った手品を教える小学生向けの講座。小学生と保護者が対象（先着5組、事前申込制）。',['工作','図書館'],'屋内',True,'事前申込制（先着5組）。11月26日から佐野図書館カウンターまたは電話（03-3628-3275）で受付。',
  ['図書館職員による身近にあるものをつかった小学生向け手品講座です。','佐野図書館にある本をつかって、みんなで手品をおぼえよう！','2026年12月13日（日曜日） 午後1時から午後2時まで','対象 小学生と保護者 募集人数 5組(先着順) 費用 無料','11月26日より佐野図書館カウンターまたはお電話（03-3628-3275）にて受付。'],
  'A','child_program','小学生が親子で手品を覚えられる講座',
  'A A B A A A B A',['小学生向けの講座','自分で手品をやってみる','小学生と保護者が対象','1時間の講座','屋内','無料','事前申込制・先着5組','親子で手品を覚えられる'],
  '無料で親子で手品を覚えられる','先着5組の事前申込制')

E('adachi-shinden-bilingual-storytime','足立区','shinden','新田コミュニティ図書館「英語おはなし会 バイリンガル・ストーリータイム」','https://www.city.adachi.tokyo.jp/toshokan/chiikibunka/toshokan/1213sinden.html',
  [W12('2026-12-13')],'14:00〜14:30','新田地域学習センター レクホール','無料','https://www.city.adachi.tokyo.jp/images/78300/20261213.png',
  '英語と日本語で絵本を読み聞かせ、歌や手遊びも楽しむ初心者向けのおはなし会。5歳から小学生が対象で当日受付（20名）。',['読み聞かせ','図書館'],'屋内',False,'当日受付（20名）。',
  ['日本語でも読み聞かせるので、英語がわからなくても大丈夫です！','絵本の他、歌や手遊びなどを楽しむ初心者向けのイベントです。','2026年12月13日（日曜日） 午後2時から午後2時30分まで','対象 5歳から小学生 募集人数 20名 費用 無料 申込方法 当日受付'],
  'A','child_program','5歳から小学生向けの英語おはなし会',
  'A A B A A A A B',['5歳から小学生が対象','歌や手遊びに参加する','5歳以上が対象','30分の会','屋内','無料','当日受付','英語の絵本に親しめる'],
  '無料・当日受付で英語の絵本を楽しめる','対象は5歳から小学生')

E('arakawa-sports-center-marutto-kanshasai','荒川区','marutto','荒川総合スポーツセンター「まるっと感謝祭」','https://www.city.arakawa.tokyo.jp/a017/sport/sports/maruttokanshasai.html',
  [W26('2026-12-27')],'11:00〜16:30（チケット販売は当日8:00から）','荒川総合スポーツセンター','未就学児〜中学生200円、高校生以上400円','https://www.city.arakawa.tokyo.jp/images/47308/marutto.jpg',
  'スポーツ・文化・防災・健康などの体験ブースに、キッチンカーグルメやクイズラリーもある感謝祭。子どもから大人まで参加でき、未就学児は保護者（高校生以上）の付き添いが必要。',['スポーツ','体験'],'屋内',False,'当日チケット販売（午前8時から）。',
  ['令和8年12月27日（日曜）に荒川総合スポーツセンターで1年間の感謝を込めてイベントを開催します。','スポーツだけでなく文化や防災、健康などさまざまな体験ブースをご用意しております。','キッチンカーグルメやクイズラリーなど、楽しみ方も盛りだくさんです。','時間 午前11時から午後4時30分まで','未就学児から中学生：200円 高校生以上：400円','※未就学児の参加には保護者（高校生以上）の付き添いが必要です。'],
  'B','age_eligible','子どもから大人まで体験ブースを回れる',
  'B A A A A B A B',['どなたでも対象','体験ブースで体を動かす','未就学児から参加できる（付き添い要）','時間内に自由に回れる','屋内','子ども200円','当日チケット販売','家族で色々な体験ができる'],
  '子ども200円で色々な体験ブースを回れる','未就学児は保護者の付き添いが必要')

E('mitaka-ehonnoie-hoshi-no-ohanashi-december','三鷹市','hoshi','星と森と絵本の家「星のおはなし」（12月）','https://www.city.mitaka.lg.jp/c_event/122/122291.html',
  [W26('2026-12-26')],'14:00から','星と森と絵本の家（国立天文台内）','無料','https://www.city.mitaka.lg.jp/c_event/122/images/img_122291_1_1_thumb.jpg',
  '星と森と絵本の家で毎月開く「季節の星のおはなし会」。12月は天文学普及プロジェクトのかたが話す。申込不要・無料。',['おはなし会','天文'],'屋内',False,'申込不要。',
  ['星と森と絵本の家では、毎月「季節の星のおはなし会」を行っています。','今月は「天文学普及プロジェクト」のかたによるおはなし会です','令和8年12月26日(土曜日) 午後2時から','申し込み 不要 費用 無料'],
  'B','unspecified','絵本の家で星のおはなしが聞ける',
  'B B B A A A A B',['絵本の家のおはなし会','話を聞く','年齢の指定はない','申込不要で参加できる','屋内','無料','申込不要','星について親子で学べる'],
  '申込不要・無料で星の話が聞ける','対象年齢の記載がない')

E('musashi-kokubunji-park-sunday-park-cafe','国分寺市','parkcafe','Sunday Park Cafe 2026秋「焚き火DAY」（都立武蔵国分寺公園）','https://musashinoparks.com/event/event-7424/',
  [W12('2026-12-13')],'11:00〜15:00（雨天中止）','都立武蔵国分寺公園 円形広場','キッズコーナーは無料（飲食は各店で販売）','',
  '焚き火を囲む冬の特別な日。キッチンカーやパン・珈琲の販売のほか、絵本やおもちゃを親子で楽しめる無料のキッズコーナーがある。',['グルメ','外遊び'],'屋外',False,'申込の記載はない。',
  ['公園でカフェ気分を楽しみながら、地域のみなさんが交流できる場を作りました。','今回は冬の特別な一日『焚き火DAY』！！','いつものキッチンカーと絵本やおもちゃを楽しめるキッズコーナーもあります！','2026年12月13日(日) 11：00～15：00 ※雨天中止','絵本やおもちゃを親子で楽しめる無料のコーナーです！'],
  'B','unspecified','親子で楽しめるキッズコーナーがある公園カフェ',
  'B B B A B B A B',['子ども不可の記載なし・キッズコーナーあり','絵本やおもちゃで遊ぶ','年齢の指定はない','時間内に自由に立ち寄れる','屋外で雨天中止','キッズコーナーは無料（飲食は有料）','申込の記載がない','公園で焚き火とカフェを楽しめる'],
  '無料のキッズコーナーと焚き火を楽しめる','屋外のため雨天中止')

E('musashi-kokubunji-park-asobun-no-mori-december','国分寺市','asobun','あそブンの森「こどもトナカイあつまれ！」（都立武蔵国分寺公園）','https://musashinoparks.com/event/event-7440/',
  [W19('2026-12-20')],'11:00〜15:00（雨天中止）','都立武蔵国分寺公園 円形広場','無料','',
  'トナカイに変身して落ち葉をそりで運んだり、ジャンプして鈴を鳴らしたりし、最後に葉っぱのメダルを作る親子向けのキッズイベント。当日受付。',['外遊び','クリスマス'],'屋外',False,'当日受付。',
  ['こどもトナカイあつまれ！サンタさんのお手伝いをしよう！','2026年12月20日(日) 11：00～15：00 ※雨天中止','武蔵国分寺公園 円形広場 参加費 無料','自然の中で子どもたちが季節を感じて楽しく遊べるキッズイベントを開催します！','最後にお気に入りの葉っぱで”メダル”をつくります'],
  'A','child_program','子どもがトナカイになって落ち葉あそびをする',
  'A A B A B A A A',['子ども向けのキッズイベント','落ち葉を運び葉っぱのメダルを作る','年齢の指定はない','時間内に参加できる','屋外で雨天中止','無料','当日受付','自然の中で季節の遊びができる'],
  '無料・当日受付で自然遊びができる','屋外のため雨天中止')

E('shibuya-cast-pac-holiday-2026','渋谷区','pac','PAC-HOLIDAY 2026（渋谷キャスト）','https://shibuyacast.jp/event/detail/261210.html',
  [W12('2026-12-12','2026-12-13'),W19('2026-12-19','2026-12-20')],'12:00〜20:00（イルミネーション点灯は17:00〜23:00予定）','渋谷キャスト ガーデン','無料','https://shibuyacast.jp/_statics_cms/event/detail/261210/img1.jpg',
  'パックマンイエローに輝くクリスマスツリーや光のオブジェ、ごみを捨てると光と音で応える「PAC-MAN CLEANUP BOX」、ドット絵のフォトスポットが登場する（12/12〜12/25）。',['クリスマス','イルミネーション'],'屋外',False,'予約不要（定員なし）。',
  ['パックマンイエローに輝くクリスマスツリーや光のオブジェ、ごみを捨てると光と音で応える「PAC-MAN CLEANUP BOX」、ドット絵フォトスポットが登場。','2026/12/12 12:00 ～ 2026/12/25 20:00','イルミネーション点灯は17:00～23:00（予定）','渋谷キャスト ガーデン 料金 無料 定員 なし'],
  'B','unspecified','ごみを捨てると光るボックスやフォトスポットがある',
  'B A B A B A A B',['子ども不可の記載はない','ごみを入れると光と音で応える','年齢の指定はない','時間内にいつでも立ち寄れる','屋外','無料','予約不要','クリスマスの写真が撮れる'],
  '無料でパックマンのイルミとフォトスポットを楽しめる','屋外の展示')

E('puroland-wishmemell-15th-photosession','多摩市','mell','WISH ME MELL 15TH ANNIVERSARY 撮影会（サンリオピューロランド）','https://www.puroland.jp/parade-show/wishmemell15th_photosession/',
  [W26('2026-12-26','2026-12-27')],'公式ページのスケジュールで確認（約10分）','サンリオピューロランド 知恵の木ステージ','撮影会ページに料金の記載なし（入場の扱いは公式で要確認）','https://www.puroland.jp/wp-content/uploads/2026/12/parade-show_wishmemell15th_photosession_contents_001-960x539.jpg',
  'ウィッシュミーメルが期間限定で知恵の木ステージに登場する撮影会（12/26〜1/5）。12/26〜29はウサハナも出演。座り見・立ち見の鑑賞エリアがある。',['キャラクター','テーマパーク'],'屋内',False,'予約の記載はない。',
  ['ウィッシュミーメルが期間限定で知恵の木ステージに登場！','たくさん写真を撮って15周年をお祝いしよう♪','2026年12月26日(土)～2026年12月29日(火) ウィシュミーメル、ウサハナ','★立ち見席は、お子様には見えづらいエリアです。あらかじめご了承ください。'],
  'B','unspecified','キャラクターの撮影会',
  'B B B B A C B B',['子ども不可の記載はない','キャラクターの写真を撮る','年齢の指定はない','スケジュールの回に合わせる','屋内','料金の記載がない','予約の記載がない','キャラクターと記念写真が撮れる'],
  'ウィッシュミーメルの写真をたくさん撮れる','料金・時間は公式ページで要確認')


SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead69-20261211.json' for w in ('2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {
    'shinagawa-kabu-hinpyokai-20261220': '第13回 品川蕪品評会（12/20、聖蹟公園）。観覧無料だが、子ども向けの内容・対象の記載がない。',
}
GENERATED = '2026-12-11T11:30:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-11にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-11にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-11 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-11 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead69_addition_20261121'] = {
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
        'run_id': 'lead69-addition-20261211', 'run_type': 'manual_verified_lead69_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-11', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1250, 'candidate_active_week_records': 1250 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第190・191回）で、公式・主催者の本文を確認して追加。'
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

