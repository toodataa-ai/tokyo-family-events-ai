#!/usr/bin/env python3
"""Daily-update additions (round 167-168, 2026-12-07).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '0c8afe139ba368d6caf95533d0475d6d5c315497'   # data-production after cancelled-event-removal-20261206 (1186 active week records)
CHECKED = '2026-12-07'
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
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l63_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit)
W05=lambda a,b=None:D('05',a,b)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
W05=lambda a,b=None:D('05',a,b)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
M='https://www.city.minato.tokyo.jp/akasakadobokutan/reiwa8/'
E('minato-korekiyo-playpark','港区','playpark.html','プチプレーパーク（高橋是清翁記念公園）',M+'1226korekiyo.html',[W26('2026-12-26')],'13:30〜15:30（中止は赤坂地区公園情報サイトで案内）','高橋是清翁記念公園（赤坂7丁目3番39号）','無料','https://www.city.minato.tokyo.jp/images/183586/20261204144115.jpg',
 '木のぼり・ハンモック・ロープ遊びができ、赤坂図書館が絵本を持って遊びに来る公園の催し。',['公園','あそび'],'屋外',False,'事前予約は不要。当日会場へ行く。定員なし。',
 ['大人気の木のぼりやハンモック、ロープ遊びに加え、青山一丁目の駅前にある、港区立赤坂図書館が絵本を持って遊びに来てくれます！','12月26日（土曜日） 13時30分～15時30分','事前予約不要です。当日会場へお越しください。','定員 無し 費用 無料'],'A','child_program','木のぼりや絵本で子どもが遊べる無料の公園の催し',
 'A A A A B A A A',['子どもの遊びが中心の催し','木のぼりなど体を動かす遊び','対象はどなたでも','時間内に自由に参加','屋外で中止の案内は別サイト','費用は無料','事前予約は不要','絵本の読み聞かせの場もある'],'無料で予約なしの子どもの外遊び','屋外で中止の場合がある')
E('minato-korekiyo-kadomatsu','港区','kadomatsu.html','お正月の工作体験（高橋是清翁記念公園）',M+'1219korekiyo.html',[W19('2026-12-19')],'13:30〜15:30（中止は赤坂地区公園情報サイトで案内）','高橋是清翁記念公園（赤坂7丁目3番39号）','無料','https://www.city.minato.tokyo.jp/images/183584/20261204142728.jpg',
 '本物の竹を使ってお正月の門松を作る公園の工作体験。電話で事前申込（先着30名）。',['ワークショップ','公園'],'屋外',True,'電話申込（12/5 8:30〜12/18 17:15、先着30名、大人・子ども含む）。',
 ['本物の竹を使用したお正月の門松を作ります。','12月19日（土曜日） 13時30分～15時30分','先着30名（大人・子ども含む）','費用 無料','申込期間：12月5日（土曜日）8時30分～12月18日（金曜日）17時15分'],'B','unspecified','本物の竹で門松を作る無料の工作',
 'B A B B B A C B',['対象はどなたでも','自分で作る','幅広い年齢で参加しやすい','時間内に参加','屋外で中止の案内は別サイト','費用は無料','電話での事前申込が必要で先着30名','作品を持ち帰れる'],'無料で本物の竹の工作ができる','電話申込が必要で先着30名')
E('meguro-marc-snow-christmas','品川区','snowxmas.html','目黒MARC THE SNOW CHRISTMAS 2026（雪の広場・マーケット）','https://shinagawa-kanko.or.jp/event/megurochristmas2026-2/',[W19('2026-12-19','2026-12-20')],'11:00〜19:00','MEGURO MARC（品川区西五反田3-3-2）','入場無料','https://shinagawa-kanko.or.jp/wp-content/uploads/2026/12/meguro-snow-christmas.jpg',
 '夕陽公園に雪の広場が2日間限定で登場し、雪だるまづくり、クリスマスマーケット、キッチンカー、アートワークショップがある。',['クリスマス','あそび'],'屋外',False,'予約の記載はない。専用の駐車場はない。',
 ['会場には、今年も雪を使った「Play Snow Park」が登場。雪だるまづくりなど、都心にいながら雪にふれる特別な体験を楽しめます。','2026年12月19日（土）・20日（日） 11:00〜19:00','料金 入場無料','※専用の駐車場はございません。'],'B','unspecified','都心で雪遊びができる無料のクリスマスの催し',
 'B A B A B A A A',['雪遊びなど家族で楽しめる内容','雪だるまづくりなど体験できる','幅広い年齢で楽しめる','時間内に自由に参加','屋外で駐車場がない','入場無料','予約の記載がない','雪遊びとマーケットを一度に楽しめる'],'無料で雪遊びができる','専用の駐車場がない')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead63-20261207.json' for w in ('2026-12-19', '2026-12-26')}
HELD = {
    'sunshine-aquarium-winter-20261218': '催しの内容は確認できたが、入館料など参加費の記載が案内ページになく、子ども向けの催しと確認できない。',
    'ario-nishiarai-christmas-concert-20261219': '観覧無料のコンサートだが、子ども向けと確認できる記載がない（出演者に小学生の楽団を含むのみ）。',
}
GENERATED = '2026-12-07T12:00:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-07にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-07にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-07 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-07 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead63_addition_20261121'] = {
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
        'run_id': 'lead63-addition-20261207', 'run_type': 'manual_verified_lead63_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-07', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1186, 'candidate_active_week_records': 1186 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新で、新しい公式ページの本文を確認して追加。'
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

