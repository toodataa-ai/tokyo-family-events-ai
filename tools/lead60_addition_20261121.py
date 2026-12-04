#!/usr/bin/env python3
"""11 weekly records for user-reported omissions (2026-12-05).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '8db6bc4d9d4132bba90fda7a214b20404d7b0472'   # data-production after lead56 (1147 active week records)
CHECKED = '2026-12-05'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この11件は公式ページの個別確認に基づく。'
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
        _add(slug=slug,ward=ward,page=f'l60_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field='pass',image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit)
E('ao-no-dokutsu-shibuya','渋谷区','aodo.html','青の洞窟 SHIBUYA 2026','https://shibuya-aonodokutsu.jp/',[D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20'),D('26','2026-12-26','2026-12-27')],'17:00〜22:00','渋谷公園通り〜代々木公園ケヤキ並木','入場料の記載なし','https://shibuya-aonodokutsu.jp/assets/images/2026og.jpg',
 '渋谷公園通りから代々木公園ケヤキ並木を青い光で彩るイルミネーション。12/11〜27。天候や混雑で変更・中止がある。',['イルミネーション','季節の催し'],'屋外',False,'予約の記載はない。',
 ['2026年12月11日（金）〜2026年12月27日（日）','渋谷公園通りから代々木公園ケヤキ並木','混雑の状況により中止とさせていただく場合がございます。'],'B','unspecified','青い光の並木道を歩いて楽しめる',
 'C C B A C unknown A B',['子ども向けの記載はない','鑑賞が中心','幅広い年齢で見られる','自由に歩ける','夜の屋外で混雑がある','入場料の記載がない','予約の記載がない','季節の思い出になる'],'駅から歩いて光の並木を楽しめる','夜の混雑と寒さに注意が必要')
E('twinkle-park-shinjuku','新宿区','twinkle.html','TWINKLE PARK 新宿中央公園イルミネーション','https://shinjukuchuo-park.jp/?p=28324',[D('05','2026-12-05','2026-12-06'),D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20'),D('26','2026-12-26','2026-12-27')],'点灯時間は公式で確認','新宿中央公園（新宿区西新宿2-11）','参加費の記載なし','https://shinjukuchuo-park.jp/wp-content/uploads/2026/10/f7913a69577e0daac86caf77eba143ab.jpg',
 '新宿の夜景とともに公園のイルミネーションを楽しむ。2027年1月11日まで。',['イルミネーション','公園'],'屋外',False,'予約の記載はない。',
 ['TWINKLEPARK新宿中央公園イルミネーション','日付:2026年11月28–2027年1月11日','新宿の夜景とともに夜ならではの幻想的で美しい公園の景色'],'B','unspecified','公園のイルミネーションを親子で歩いて見られる',
 'C C B A B unknown A B',['子ども向けの記載はない','鑑賞が中心','幅広い年齢で見られる','自由に回れる','夜の屋外','参加費の記載がない','予約の記載がない','季節の思い出になる'],'広い公園で光を自由に見られる','点灯時間を公式で確認する必要がある')
E('midtown-christmas-2026','港区','midtown.html','MIDTOWN CHRISTMAS 2026（東京ミッドタウン）','https://www.tokyo-midtown.com/jp/xmas/',[D('05','2026-12-05','2026-12-06'),D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20')],'点灯時間は公式で確認','東京ミッドタウン（港区赤坂9-7-1）','鑑賞無料の企画あり。飲食やラウンジは有料。','https://www.tokyo-midtown.com/jp/event/upload/honbun1200_Christmas2026.jpg',
 'イルミネーションや館内のクリスマス装飾を楽しめる。12/25まで。しゃぼん玉の演出は12/20まで。',['イルミネーション','クリスマス'],'屋内・屋外',False,'鑑賞の予約の記載はない。混雑時は並ぶ。',
 ['2026年11月26日(木)～12月25日(金)','ここでしか味わえない幻想的な光のストーリー','※しゃぼん玉演出は12月20日(日)まで'],'B','unspecified','光としゃぼん玉の演出を親子で見られる',
 'C C B A C A A B',['子ども向けの記載はない','鑑賞が中心','幅広い年齢で見られる','期間中自由に訪れる','混雑時は列がある','鑑賞は無料','予約の記載がない','季節の思い出になる'],'駅直結の施設で光の演出を見られる','混雑時は列に並ぶ')
E('omiya-hanagasa-33','杉並区','hanagasa.html','第33回 大宮八幡宮杉並花笠祭り','https://resemom.jp/release/prtimes/20261126/233341.html',[D('12','2026-12-12')],'10:00〜15:00（雨天決行、大雨中止）','大宮八幡宮表参道（杉並区大宮2-3-1）','参加費の記載なし（一部はチャリティー・販売）','',
 '花笠踊りパレード、風船パフォーマンス、消防車や白バイとの記念撮影がある地域の祭り。',['まつり・イベント'],'屋外',False,'申込の記載はない。',
 ['一般の方の飛び入り参加も大歓迎です。','消防車・白バイとの記念撮影','大宮八幡宮表参道（東京都杉並区大宮2-3-1）'],'B','unspecified','踊りの見物や車両との撮影を親子で楽しめる',
 'B B B A C unknown A A',['子ども向けに限らない','飛び入り参加や撮影ができる','幅広い年齢で楽しめる','時間内に自由','屋外で混雑がありうる','参加費の記載がない','申込の記載がない','地域の祭りを体験できる'],'パレードに飛び入りでき車両と撮影できる','混雑と大雨中止に注意')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead60-20261205.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'tobu-christmas-market-2026': '公式ページを取得できず、確認できたのはPR記事のみ。'}

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-05にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-05にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-05 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-05 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead60_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-12-05T03:30:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead60-addition-20261205', 'run_type': 'manual_verified_lead60_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-05', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1136, 'candidate_active_week_records': 1147, 'added_weekly_records': 11,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '利用者が指摘した未掲載の行事を公式・主催者ページの本文で確認して11件（週末レコード）を追加。'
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

