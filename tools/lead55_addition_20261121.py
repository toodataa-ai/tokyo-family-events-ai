#!/usr/bin/env python3
"""14 weekly records from official pages (2026-12-03 scheduled daily update).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'c4b207a82e18ca2f9194f2494806407a258412d9'   # data-production after lead54 (1079 active week records)
CHECKED = '2026-12-03'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この14件は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED


def _page_text(path):
    """Like suginami page_text, but falls back to the whole document when a page has no early <h1>."""
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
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
                'reservation': reservation, 'quotes': quotes, 'overall': overall, 'basis': basis, 'child_activity': True,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['official_date_confirmed', 'child_activity_confirmed'], 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')


_FREE = '無料'

def _lib(slug, page, lib, file, week, date, period, time, venue, film, target, cap, q_target, basis='child_program'):
    g = 'A' if basis == 'child_program' else 'B'
    cap_note = f'定員{cap}名（先着順）。' if cap else ''
    _add(slug=slug, ward='足立区', page=page, name=f'{lib} 子ども映画会（{period}）',
         url=f'https://www.city.adachi.tokyo.jp/toshokan/chiikibunka/toshokan/{file}.html',
         occ=[(week, date, date, period)], time=time, venue=venue, price='無料', price_field='pass', image='',
         description=f'{lib}の子ども映画会。上映作品は{film}。対象は{target}。{cap_note}申込は不要で、当日直接会場へ行く。',
         categories=['映画・上映会', '図書館'], io='屋内',
         reservation={'required': False, 'note': f'申込不要、当日直接会場へ。{cap_note}'},
         quotes=[f'開催日時2026年{date[5:7].lstrip("0")}月{date[8:].lstrip("0")}日', q_target, '申込方法不要※当日、直接会場へお越しください'],
         overall=g, basis=basis, reason=f'{lib}で{target}が無料で見られる映画会',
         axes=[(g, f'対象は{target}'), ('C', '上映を見る催し'), (g, f'対象は{target}'), ('C', '開始時刻が決まっている'), ('B', '屋内の短時間の上映'), ('A', '費用無料'), ('A', '申込不要'), ('B', '短時間で気軽に参加できる')],
         strength=f'{lib}で申込不要・無料で見られる{film}の上映', limit=('定員は先着順で、開始時刻が決まっている' if cap else '開始時刻が決まった上映会である'))

_lib('adachi-chuo-lib-eiga', 'l55_chuo.html', '足立区立中央図書館', '121317chuuou', '12', '2026-12-13', '12/13', '14:00〜14:30', '中央図書館2階児童コーナー（足立区千住5丁目・学びピア21内）', '「冬のスポーツ大会」「小さなニブリング」「クリスマスイヴ」', '幼児から小学生', 12, '対象幼児から小学生募集人数各日12名程度(先着順)費用無料')
_lib('adachi-okimoto-lib-eiga', 'l55_oki.html', '興本図書館', '1213', '12', '2026-12-13', '12/13', '13:30〜14:00', '興本地域学習センター2階レクリエーションホール（足立区興野1丁目）', 'ふるさと再生日本の昔ばなし「十二支のはなし」ほか', '幼児から小学生', 0, '対象幼児から小学生費用無料')
_lib('adachi-takenotsuka-lib-eiga', 'l55_take.html', '竹の塚図書館', '1219take', '19', '2026-12-19', '12/19', '13:30〜14:30', '竹の塚地域学習センター3階レクリエーションホール（足立区竹の塚2丁目）', '「ムーミン谷とウィンターワンダーランド」', '幼児から小学生', 20, '対象幼児から小学生募集人数20名費用無料')
_lib('adachi-shinden-lib-eiga', 'l55_shinden.html', '新田コミュニティ図書館', '1219shinden', '19', '2026-12-19', '12/19', '13:30〜14:00', '新田地域学習センターレクリエーションホール（足立区新田2丁目）', '「スノーマンとスノードッグ」', 'どなたでも', 20, '対象どなたでも募集人数20名費用無料', basis='all_ages')
_lib('adachi-umeda-lib-eiga', 'l55_umeda.html', '梅田図書館', '1219umeda', '19', '2026-12-19', '12/19', '15:00〜15:30', '梅田図書館3階大会議室（足立区梅田7丁目）', '「スノーマン」', '幼児から小学生', 50, '対象幼児から小学生募集人数50名費用無料')

for _w, _d, _p in (('05', '2026-12-05', '12/5'), ('12', '2026-12-12', '12/12'), ('26', '2026-12-26', '12/26')):
    _add(slug='setagaya-sakuragaoka-sakuspo', ward='世田谷区', page='l55_sakusupo.html', name=f'桜丘児童館「さくスポ」卓球・バドミントン（{_p}）',
         url='https://www.city.setagaya.lg.jp/03066/37341.html', occ=[(_w, _d, _d, _p)],
         time='15:30〜17:25（25〜30分の4回制）', venue='桜丘区民センター（世田谷区立桜丘児童館）', price='無料', price_field='pass', image='',
         description='桜丘区民センターで卓球やバドミントンをして遊ぶ。対象は小学1年生から中高生世代。当日15時25分から受付を始める。',
         categories=['スポーツ・運動', '児童館'], io='屋内',
         reservation={'required': False, 'note': '事前申込なし。当日15時25分から受付。'},
         quotes=['桜丘区民センター体育室で卓球やバドミントンをして遊ぼう。', '対象小学1年生から中高生世代費用・料金無料', '当日の15時25分から受付開始。'],
         overall='A', basis='child_program', reason='小学生から中高生世代が無料で卓球やバドミントンを楽しめる児童館の時間',
         axes=[('A', '小学1年生から中高生世代が対象'), ('A', '卓球やバドミントンで体を動かす'), ('B', '小学生以上向けで幼児は対象外'), ('B', '4回の時間枠から参加する'), ('B', '児童館の屋内'), ('A', '費用無料'), ('A', '事前申込なし'), ('B', '放課後や週末に体を動かせる')],
         strength=f'{_p}に小学生以上が事前申込なし・無料で卓球とバドミントンをできる', limit='幼児は対象外で、夕方の時間枠ごとの参加')

_add(slug='setagaya-sakuragaoka-honobono', ward='世田谷区', page='l55_honobono.html', name='桜丘児童館「ほのぼのランド」',
     url='https://www.city.setagaya.lg.jp/03066/37337.html', occ=[('12', '2026-12-12', '2026-12-12', '12/12')],
     time='10:00〜11:30', venue='桜丘児童館創作ひろば（世田谷区）', price='無料', price_field='pass', image='',
     description='乳幼児親子向けの遊びの時間。すべり台などの大型遊具で遊べ、晴れている時はテラスでコンビカーなどでも遊べる。申込は不要。',
     categories=['親子遊び', '児童館'], io='屋内・屋外',
     reservation={'required': False, 'note': '申込はなく、直接会場へ。'},
     quotes=['すべり台などの大型遊具や晴れている時はテラスでコンビカーなどで遊べます。', '対象乳幼児親子費用・料金無料', 'ありません。直接会場にお越しください。'],
     overall='A', basis='child_program', reason='乳幼児親子が申込なし・無料で大型遊具を使える児童館の時間',
     axes=[('A', '乳幼児親子が対象'), ('A', '大型遊具で体を動かして遊ぶ'), ('A', '乳幼児向け'), ('B', '90分の開催時間'), ('A', '児童館で直接来場'), ('A', '費用無料'), ('A', '申込不要'), ('A', '乳幼児親子が気軽に遊べる')],
     strength='乳幼児親子が土曜の午前に大型遊具で無料で遊べる', limit='対象は乳幼児親子で午前の90分のみ')

_add(slug='setagaya-kitami-santa', ward='世田谷区', page='l55_santa.html', name='喜多見児童館「サンタが街にやってくる」',
     url='https://www.city.setagaya.lg.jp/03077/37295.html', occ=[('19', '2026-12-19', '2026-12-19', '12/19')],
     time='13:30〜14:00', venue='喜多見児童館 おでかけひろばクスクスなど（世田谷区）', price='無料', price_field='pass', image='',
     description='中高生が扮したサンタなどと交流してプレゼントをもらう催し。対象はおおむね1歳から未就学の幼児親子10組程度。12月3日から窓口、12月5日から電話・電子申請で先着受付。当日参加も可。',
     categories=['クリスマス', '児童館'], io='屋内',
     reservation={'required': False, 'note': '先着申込あり（12/3窓口、12/5から電話・電子申請、12/18まで）。当日参加も可。10組程度。'},
     quotes=['クリスマスのマスコットに扮した中高生のおにいさん、おねえさんと交流をしながらプレゼントをもらおう！', '対象おおむね1歳から未就学の幼児親子10組程度', '電子申請にて受付開始(当日参加も可)'],
     overall='A', basis='child_program', reason='幼児親子が無料でサンタ役の中高生と交流しプレゼントをもらえる',
     axes=[('A', 'おおむね1歳から未就学の幼児親子'), ('A', '交流してプレゼントをもらう'), ('A', '幼児向け'), ('C', '30分の定時開催'), ('B', '児童館内'), ('A', '費用無料'), ('B', '先着申込があり当日参加も可'), ('A', '季節の体験を親子でできる')],
     strength='1歳からの幼児親子が無料でサンタとの交流を体験できる', limit='10組程度の少人数で30分の開催')

_add(slug='arakawa-yuinomori-xmas', ward='荒川区', page='l55_yuinomori.html', name='ゆいの森あらかわ「クリスマス会＆クリスマス上映会」',
     url='https://www.city.arakawa.tokyo.jp/a018/event/christmas.html', occ=[('19', '2026-12-20', '2026-12-20', '12/20')],
     time='クリスマス会10:00〜10:30（0〜3歳）、11:15〜11:45（4歳以上の未就学児）、14:00〜14:30（小学生）／上映会15:30〜16:00', venue='ゆいの森あらかわ ゆいの森ホール（荒川区）',
     price='無料', price_field='pass', image='https://www.city.arakawa.tokyo.jp/images/47041/christmaskainoposter.jpg',
     description='クリスマスにちなんだ絵本の読み聞かせの会と、絵本を原作にした映画の上映会。クリスマス会は年齢別の3回で、入場する全員の事前申込が必要。上映会はどなたでも参加でき、申込不要の当日先着順。各回80名。',
     categories=['クリスマス', '図書館', '映画・上映会'], io='屋内',
     reservation={'required': True, 'note': 'クリスマス会は保護者を含め全員の申込が必要（12/1から受付、各回80名）。上映会は申込不要・当日先着順。'},
     quotes=['親子で絵本を楽しむクリスマス会にぜひご参加ください。', '保護者も含め、入場する方全員の申込が必要です。', 'クリスマス上映会どなたでも（申込不要当日先着順）'],
     overall='A', basis='child_program', reason='0歳から小学生まで年齢別の回がある無料の絵本クリスマス会と上映会',
     axes=[('A', '0歳から小学生の年齢別の回がある'), ('B', '読み聞かせと映画を楽しむ'), ('A', '年齢別に分かれている'), ('C', '定時の各30分'), ('B', '屋内のホール'), ('A', '費用無料'), ('C', 'クリスマス会は事前申込が必要'), ('A', '年齢に合う回を選べる')],
     strength='年齢別の回がある無料の絵本クリスマス会と申込不要の上映会', limit='クリスマス会は事前申込が必要で定員があり、各回30分')

_add(slug='kiyose-komatsu-novel-ws', ward='清瀬市', page='l55_kiyose.html', name='児童文学作家こまつあやこさん講演会＆ワークショップ「小説、書いてみようかな」',
     url='https://www.city.kiyose.lg.jp/bunkasportskankou/bunka/toshokan/1016811.html', occ=[('19', '2026-12-20', '2026-12-20', '12/20')],
     time='14:00〜16:00', venue='梅園地域市民センター まつぼっくる ルームA（清瀬市）', price='無料（費用不要）', price_field='pass',
     image='https://www.city.kiyose.lg.jp/_res/projects/default_project/_page_/001/016/811/novel_poster.jpg',
     description='児童文学作家のこまつあやこさんと一緒に、オリジナル小説のキャラクターをつくる。対象は小学4年生以上、定員25名の先着順で申込が必要。',
     categories=['体験・ワークショップ', '図書館'], io='屋内',
     reservation={'required': True, 'note': '南部図書館の窓口か電話（042-497-2315、水曜休館）で申込。25名先着順。'},
     quotes=['作家のこまつあやこさんと一緒に、オリジナル小説のキャラクターをつくりませんか。', '対象小学校4年生以上内容作家のこまつあやこさん', '募集人数25名（先着順）講師こまつあやこ氏'],
     overall='A', basis='child_program', reason='小学4年生以上が作家と一緒に小説のキャラクターを作れる無料の講座',
     axes=[('A', '小学4年生以上が対象'), ('A', '自分でキャラクターを作る'), ('C', '小学4年生以上に限られる'), ('C', '2時間の定時開催'), ('B', '屋内の会場'), ('A', '費用不要'), ('C', '先着の申込が必要'), ('B', '本や創作が好きな子に向く')],
     strength='児童文学作家と一緒に創作を体験できる無料の講座', limit='小学4年生未満は対象外で、先着25名の申込制')

for _day, _page, _img, _prog, _q, _t in (
    ('19', 'l55_hibiya19.html', '', '芝庭広場で芝生の遊び場（13:00〜15:30）、ヨガ（14:00〜15:00）、ほしぞら観望会（16:30〜18:30）が参加費無料で開かれる。午前の日比谷ネイチャープロギングは申込制。', ['・芝生の遊び場開催時間：13:00-15:30', '・ほしぞら観望会開催時間：16:30-18:30', '12月19日（土)のスケジュール'], '11:00〜18:30（催しごとに異なる）'),
    ('20', 'l55_hibiya20.html', 'https://www.tokyo-park.or.jp/park/hibiya/assets/12_20_hibiya_park_terrace_work_shop.png', '芝庭広場でボッチャ（12:30〜14:00、参加費無料）と音楽イベント（14:00〜15:00、観覧無料）が開かれる。', ['・ボッチャ開催時間：12:30-14:00', '・音楽イベント開催時間：14:00-15:00', '12月20日（日)のスケジュール'], '11:00〜16:00')):
    _add(slug='chiyoda-hibiya-park-terrace', ward='千代田区', page=_page, name=f'HIBIYA PARK TERRACE（日比谷公園・12/{_day}）',
         url=f'https://www.tokyo-park.or.jp/park/hibiya/news/2026/12_{_day}_hibiya_park_terrace.html', occ=[('19', f'2026-12-{_day}', f'2026-12-{_day}', f'12/{_day}')],
         time=_t, venue='日比谷公園 芝庭広場（千代田区）', price='ワークショップ等は参加費無料。マーケット・キッチンカーの購入は有料', price_field='pass', image=_img,
         description=f'日比谷公園の催し。クリスマスのマーケット（11:00〜16:00）とキッチンカーが出る。{_prog}',
         categories=['公園・自然', 'クリスマス', 'マルシェ'], io='屋外',
         reservation={'required': False, 'note': '芝庭広場の催しは当日集合。申込制の催しは公式ページで確認。'},
         quotes=_q + ['■TOKYOPARKMARCHE2026ChristmasEdition開催時間：11:00-16:00'], overall='B', basis='unspecified',
         reason='公園の芝生で無料の催しとクリスマスマーケットを楽しめる',
         axes=[('B', '対象年齢の限定の記載がない'), ('B', '参加できる催しがある'), ('unknown', '年齢の目安の記載がない'), ('A', '時間内に立ち寄れる'), ('C', '屋外で冬の天候に左右される'), ('B', '無料の催しと有料の購入がある'), ('A', '芝庭広場の催しは当日集合'), ('B', '公園で季節の雰囲気を楽しめる')],
         strength=f'12/{_day}の芝庭広場で無料の催しとマーケットに立ち寄れる', limit='子ども向けの対象年齢の記載はなく、屋外開催')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead55-20261203.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'jindai-newyear-20270102': '2027年1月の週の掲載枠がまだない（掲載範囲の週に入ってから登録）。',
        'siba-park-guide-tour-1213': '子ども向け・親子向けの記載がない。',
        'ota-minna-tsudoi-1205': '子ども向け・親子向けの内容と確認できない。',
        'sumida-hakubisui-stamprally': '子ども向けの記載がない周遊企画。',
        'sunshine-welcome-dome': '有料の本編上映の前だけ見られる映像で、子ども向けの記載がない。',
        'itabashi-takashimadaira-caravan-1212': '情報サイトでしか確認できず、取得もできなかった（接続失敗）。',
        'shinagawa-megurogawa-illumi': '公式ページを取得できなかった（接続失敗）。',
        'nakano-kanko-event-3976': '公式ページを取得できなかった（接続失敗）。'}


def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-03にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-03にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-03 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-03 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead55_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-12-03T11:40:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead55-addition-20261203', 'run_type': 'manual_verified_lead55_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-03', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1079, 'candidate_active_week_records': 1093, 'added_weekly_records': 14,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の定期更新。区・市の公式ページと主催者ページの本文で確認した14件（週末レコード）を追加。'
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

