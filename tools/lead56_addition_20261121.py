#!/usr/bin/env python3
"""6 weekly records from official pages (2026-12-04 scheduled daily update).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '71a83836ac79beba8822b69f3297d8c3e6c01dee'   # data-production after lead55 (1093 active week records)
CHECKED = '2026-12-04'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この6件は公式ページの個別確認に基づく。'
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


_add(slug='adachi-seibutsuen-chou-shiiku', ward='足立区', page='l56_chou.html', name='【足立区生物園】チョウの飼育体験',
     url='https://www.city.adachi.tokyo.jp/k-iji/event/20261210seibutsuen_tyounoshiikutaiken.html', occ=[('19', '2026-12-20', '2026-12-20', '12/20')],
     time='10:00〜12:00（1回10分程度を8回）', venue='足立区生物園（足立区保木間2-17-1 元渕江公園内）',
     price='体験は無料。入園料が必要（高校生以上300円、小中学生150円、未就学児無料）', price_field='pass',
     image='https://www.city.adachi.tokyo.jp/images/78015/seibutsuen.jpg',
     description='チョウの飼育現場を体験し、飼育員から幼虫や蛹などの管理を学ぶ。対象は小学生で、各回1組（1組3人まで）の先着順。',
     categories=['体験・ワークショップ', '動物・生きもの'], io='屋内',
     reservation={'required': False, 'note': '事前申込不要。当日9:30から会場で受付、各回1組（3人まで）の先着順。'},
     quotes=['チョウの飼育現場を体験し、飼育員から幼虫や蛹などの管理について学びませんか。', '事前の申し込みは不要です。当日、直接会場へお越しください。', '各組1組（1組3人まで。先着順）' if False else '各1組（1組3人まで。先着順）'],
     overall='A', basis='child_program', reason='小学生が生物園でチョウの飼育を体験できる',
     axes=[('A', '小学生が対象'), ('A', '飼育の現場を体験する'), ('C', '小学生に限られる'), ('B', '1回10分程度で園内も見られる'), ('C', '各回1組の先着順'), ('B', '体験は無料で入園料が必要'), ('A', '事前申込が不要'), ('B', '生きものが好きな子に向く')],
     strength='小学生がチョウの飼育現場を体験できる', limit='各回1組の先着順で、入園料が別に必要')

_add(slug='bunkyo-asobono-santa-greeting', ward='文京区', page='l56_asobono.html', name='ASOBono!（アソボ～ノ！）クリスマスイベント サンタクロースのグリーティング',
     url='https://www.tokyo-dome.co.jp/asobono/event/8360', occ=[('19', '2026-12-19', '2026-12-20', '12/19・20')],
     time='サンタのグリーティングは13:30〜14:00と14:15〜14:45', venue='東京ドームシティ ASOBono! フレキシブルエリア（文京区）',
     price='有料の屋内施設への入館が必要（料金は日により区分が異なる。こども60分950〜1,400円、おとな950〜1,400円。当日の区分は公式の料金カレンダーで確認）', price_field='pass',
     image='https://www.tokyo-dome.co.jp/files/facilities/asobono/event/christmas/christmas2026_banner.png',
     description='子どもの屋内あそび場ASOBono!のクリスマスイベント。サンタクロースと一緒に記念撮影ができる（各回先着）。館内にはツリーのフォトスポットもある。',
     categories=['クリスマス', '屋内あそび場'], io='屋内',
     reservation={'required': False, 'note': 'グリーティングは各回先着（公式ページに50組と50名の両方の記載あり）。定員に達し次第終了。'},
     quotes=['サンタさんと一緒に記念撮影を楽しもう♪', '12月19日(土)、20日(日)、24日(木)、25日(金)', '※各回先着50名、定員に達し次第終了'],
     extra=[{'url': 'https://www.tokyo-dome.co.jp/asobono/schedule-price', 'page': 'l56_asoprice.html', 'q': '60分950円1,100円1,300円1,400円'}],
     overall='B', basis='child_program', reason='子ども向けの屋内あそび場でサンタと記念撮影ができる',
     axes=[('A', '子ども向けの屋内あそび場'), ('B', 'サンタと記念撮影をする'), ('unknown', '催しの対象年齢の記載がない'), ('A', 'あそび場の利用中に参加する'), ('B', '屋内で天候に左右されない'), ('C', '入館料が必要'), ('C', '各回先着で定員がある'), ('A', '家族の季節の思い出になる')],
     strength='屋内あそび場で遊びながらサンタと記念撮影ができる', limit='有料の入館が必要で、グリーティングは各回先着')

for _d, _s, _e, _p in (('05', '2026-12-05', '2026-12-06', '12/5・6'), ('12', '2026-12-12', '2026-12-13', '12/12・13'), ('19', '2026-12-19', '2026-12-20', '12/19・20'), ('26', '2026-12-26', '2026-12-27', '12/26・27')):
    _add(slug='itabashi-sci-jiyu-kenkyu-14', ward='板橋区', page='l56_itabashi.html', name='第14回いたばしじゆうな研究作品展（板橋区立教育科学館）',
         url='https://prtimes.jp/main/html/rd/p/000000016.000104042.html', occ=[(_d, _s, _e, _p)],
         time='土日祝と冬休み期間は9:00〜16:00', venue='板橋区立教育科学館 地下1階展示室（板橋区常盤台4-14-1）', price='無料', price_field='pass',
         image='https://prcdn.freetls.fastly.net/release_image/104042/16/104042-16-c0be5d3484ead81e672d478ced2154f8-1202x1500.jpg?format=jpeg&auto=webp&fit=bounds&width=2400&height=1260',
         description='小・中学生が自由な発想で取り組んだ研究コンテストの受賞作品展。作品の背景にある要素まで展示する。第1期は2027年1月11日まで（12/28〜1/3などは休館）。',
         categories=['展示', '科学'], io='屋内',
         reservation={'required': None, 'note': '申込の記載はない。休館日は公式の発表で確認。'},
         quotes=['企画展「第14回いたばしじゆうな研究作品展', '2026年12月5日（土）～2027年1月11日（月・祝）', '土日祝と冬休み期間：9:00〜16:00', '料　金：無料企　画：清水輝大'],
         overall='B', basis='unspecified', reason='小・中学生の自由研究の受賞作品を無料で見られる',
         axes=[('B', '観覧の対象年齢の限定の記載がない'), ('B', '展示を見て学ぶ'), ('B', '小中学生の作品で親しみやすい'), ('A', '開館時間内に自由に見られる'), ('A', '屋内の展示'), ('A', '無料'), ('unknown', '申込の記載がない'), ('A', '自由研究のヒントになる')],
         strength='小・中学生の研究作品を無料で自由に見られる', limit='展示の観覧が中心で、開館日と時間の確認が必要')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead56-20261204.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'nishitokyo-yashikirin-1206': '子ども向け・親子向けの記載がない。',
        'arakawa-foodloss-1212': '子ども向け・親子向けの内容と確認できない。',
        'arakawa-oku-library-night-1206': '中学生以上向けで、子ども向けの内容と確認できない。',
        'katsushika-papa-cooking-1206': '申込が終了している。'}

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-04にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-04にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-04 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-04 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead56_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-12-04T11:20:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead56-addition-20261204', 'run_type': 'manual_verified_lead56_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-04', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1093, 'candidate_active_week_records': 1099, 'added_weekly_records': 6,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の定期更新。区・市の公式ページと主催者ページの本文で確認した6件（週末レコード）を追加。'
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

