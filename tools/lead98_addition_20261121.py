#!/usr/bin/env python3
"""2026-12-23 daily update: new events found on official park-association pages (weekly records added, no withdrawals).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '06a76dc61a1b4383e61bb90eab9229770ae1e34f'   # data-production after lead97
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
        _add(slug=slug,ward=ward,page=f'l98_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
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
# 2026-12-23 毎日更新: 第256・257回の差分から見つけた未掲載の行事（公式ページの個別確認）。
K26d = D('26', '2026-12-26'); K27d = D('26', '2026-12-27'); S109d = D('109', '2027-01-09'); S123d = D('123', '2027-01-23')
E('tokyodome-laqua-fuwafuwa-land-1226', '文京区', 'dome.html', '東京ドームシティ ラクーア 乗り物遊具・ふわふわランド', 'https://www.tokyo-dome.co.jp/laqua/event/9549', [K26d, K27d],
  '11:00〜18:00', 'ラクーア 芝生広場（東京ドームシティ）', '全遊具1回おひとり様500円（乗り物遊具広場は10分・ユニコーンは5分）', 'https://www.tokyo-dome.co.jp/files/event/laqua/doggie/norimono.jpg',
  'ラクーアの芝生広場に乗り物遊具広場とユニコーンのふわふわ遊具が出る。同時開催のスマートビンゴで景品がもらえる。12/23〜27開催。', ['遊具', 'ふわふわ'], '屋外', None,
  '予約・申込の記載はない。雨天時は中止や営業時間短縮の場合がある。',
  ['乗り物遊具・ふわふわランド', '好評の乗り物遊具広場にユニコーンふわふわが登場！', 'お子様の楽しい遊び場にあたらしい遊具が加わりました。', '開催日時23(水)～27日(日)11:00～18:00', '開催場所芝生広場', 'ご利用料金全遊具1回おひとり様500円（乗り物遊具広場は10分・ユニコーンは5分）'],
  'B', 'child_program', '子どもの遊び場として乗り物遊具とふわふわ遊具が出る',
  'A A unknown A B B unknown B', ['お子様の楽しい遊び場として遊具が出る', '乗り物遊具やふわふわ遊具で体を動かして遊べる', '対象年齢の記載がない', '11:00〜18:00の間に好きな時間に遊べる', '屋外の芝生広場で、雨天時は中止や短縮がある', '全遊具1回500円（乗り物遊具広場は10分、ユニコーンは5分）', '予約・申込の記載がない', 'ショッピング施設の広場で子どもが遊べる'],
  '子ども向けの遊具で、営業時間内に好きな時間に遊べる', '遊具は1回500円で時間制限があり、雨天時は中止や短縮になる')
E('setagaya-kamikitazawa-jidokan-densha-0109', '世田谷区', 'kamikitazawa.html', '上北沢児童館 1月「電車であそぼう」', 'https://www.city.setagaya.lg.jp/03083/37639.html', [S109d],
  '10:00〜11:45', '上北沢児童館 プレイルーム', '無料', 'https://www.city.setagaya.lg.jp/images/37639/dennsya.jpg',
  '電車のおもちゃと、幼児が乗れる車で遊べる乳幼児親子向けの児童館の遊びの時間。小学生はこの時間のプレイルームでは遊べない。', ['児童館', '遊び'], '屋内', False,
  '当日来場（公式ページ：当日来てください）。',
  ['日程2027年1月9日（土曜日）', '時間午前10時～11時45分', '場所・会場上北沢児童館プレイルーム', '対象乳幼児親子', '費用・料金無料', '申し込み方法当日来てください。', '電車のおもちゃと幼児が乗れる車で遊べます。', '小学生はこの時間、プレイルームでは遊べません。'],
  'A', 'child_program', '乳幼児親子向けの児童館の遊びの時間で、無料・当日参加',
  'A A A B A A A A', ['対象が乳幼児親子', '電車のおもちゃと乗れる車で遊べる', '乳幼児親子向けで、小学生はこの時間は遊べない', '10:00〜11:45の時間内', '児童館のプレイルームで屋内、当日来るだけ', '無料', '当日来てください（申込不要）', '乳幼児と親が一緒に遊べる'],
  '乳幼児親子向けで、無料・当日参加できる', '小学生はこの時間のプレイルームでは遊べない')
E('kokuritsu-gekijo-dentogeino-shigoto-0123', '千代田区', 'kokuritsu.html', '伝統芸能の「しごと」にふれる一日！（国立劇場 稽古場）', 'https://kodomo-smile.metro.tokyo.lg.jp/events/4356', [S123d],
  '【ワークショップ】13:00開始・15:00開始（各回約1時間）／【体験コーナー】12:30〜16:30', '国立劇場 稽古場（千代田区隼町）', 'ワークショップ各回500円・体験コーナーはワークショップ購入者は無料',
  'https://kodomo-smile.metro.tokyo.lg.jp/rails/active_storage/blobs/redirect/eyJfcmFpbHMiOnsiZGF0YSI6MjI4MzgsInB1ciI6ImJsb2JfaWQifX0=--15dec9f4f6bb677559cd97753b39c02ee71dd36c/02_%E4%BC%9D%E7%B5%B1%E8%8A%B8%E8%83%BD%E3%81%AE%E3%81%97%E3%81%94%E3%81%A8%E3%81%AB%E3%81%B5%E3%82%8C%E3%82%8B%E4%B8%80%E6%97%A5%EF%BC%81_%E3%82%B5%E3%83%A0%E3%83%8D%E3%82%A4%E3%83%AB.png',
  '小中学生向けに、国立劇場の稽古場で日本舞踊の鑑賞または太神楽（傘回しなど）の体験ができる。体験コーナーでは長唄三味線や囃子の演奏体験などができる。保護者1名の同伴が必要。', ['体験', '伝統芸能', 'ワークショップ'], '屋内', True,
  'Peatixで希望回を選んで事前購入（2026-10-22発売）。売り切れかどうかは確認していない。購入後の変更・キャンセルは不可。',
  ['小中学生向け！普段入れない国立劇場の稽古場で日本舞踊鑑賞・太神楽体験！', '開催日時2027年1月23日（土）', '1回目：13:00開始（12:30受付）', '2回目：15:00開始（14:30受付）', '対象・小学生・中学生・保護者1名の同伴必須（大人のみの申込不可）', '開催場所場所：国立劇場稽古場', 'ワークショップ：各回500円', '発売：2026年10月22日（木）14:00～', '販売：Peatix（希望回・ワークショップを選択）'],
  'B', 'child_program', '小学生・中学生向けの伝統芸能の鑑賞・体験（保護者同伴）',
  'A A A B B B B A', ['小学生・中学生向け（保護者1名の同伴必須）', '日本舞踊の鑑賞、太神楽の体験、三味線や囃子の演奏体験ができる', '小学生・中学生が対象', '回ごとの開始時刻が決まっている（体験コーナーは随時）', '保護者の同伴が必要で、階段を昇降できること、靴下の着用などの条件がある', 'ワークショップは各回500円', 'Peatixで事前購入が必要で、購入後の変更・キャンセルは不可', '普段入れない稽古場で伝統芸能にふれられる'],
  '小学生・中学生向けで、稽古場で伝統芸能を見て体験できる', '事前購入制（購入後の変更・キャンセル不可）で、保護者の同伴と階段の昇降が条件')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead98-20261223.json' for w in ('2026-12-26', '2027-01-09', '2027-01-23')}
HELD = {
    'edo-tokyo-museum-koto-shakuhachi-0102': '江戸東京博物館 筝と尺八の演奏（1/2・3）。子ども向けの記載がなく、家族向けと判断できない。',
    'adachi-kyodo-hakubutsukan-hatsugama-0109': '足立区郷土博物館 初釜（お茶会）と郷土芸能の鑑賞会（1/9）。対象は「どなたでも」で、子ども向けの記載がない。',
    'adachi-kyodo-hakubutsukan-kissho-ten': '足立区郷土博物館 ミニ展示「吉祥展」（〜1/17）。一般向けの展示で、子ども向けの記載がない。',
    'ario-kasai-shishimai-0101': 'アリオ葛西 新春 寿獅子舞（1/1）。子ども向けの記載がない。',
    'ario-kasai-hey-mommy-live-1226': 'アリオ葛西 Hey!Mommy! FREE LIVE（12/26）。物販特典のミニライブで、子ども向けの記載がない。',
    'ario-kitasuna-tsugaru-shamisen-0103': 'アリオ北砂 津軽三味線コンサート＆獅子舞演舞（1/3）。子ども向けの記載がない。',
    'itabashi-ran-ran-ran-ten-0105': '板橋区 らん・ラン・蘭展（1/5〜17、熱帯環境植物館）。取得した記事は第三者の地域サイトで、主催者の公式ページを確認できていない。',
    'kinshicho-aloha-festa-1226': '錦糸町 アロハフェスタ（12/26・27、墨田区）。ハワイアン雑貨・ステージ中心で、子ども向けの記載が「お子さまから大人まで」のワークショップのみ。',
    'edogawa-nawatobi-taikenkai-0121': '江戸川区 なわとび体験会（1/21）。木曜日の開催で、掲載の対象（土日祝）ではない。',
}
GENERATED = '2026-12-23T12:00:00+09:00'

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
        run['lead98_addition_20261223'] = {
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
        'run_id': 'lead98-addition-20261223', 'run_type': 'manual_verified_lead98_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-23', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日更新の第256・257回の取得の差分から、未掲載の行事3件（東京ドームシティ ふわふわランド12/26・27、上北沢児童館1/9、国立劇場 伝統芸能の体験1/23）を公式ページで確認して追加した。',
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
